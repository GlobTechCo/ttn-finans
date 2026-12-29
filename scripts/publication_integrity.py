"""Maintain article metadata without rewriting article prose or social cards."""
import json
import re
from datetime import datetime
from html import escape
from zoneinfo import ZoneInfo
from audit_article_lengths import extract_article_text
from article_tickers import expected_tickers
from publication_history import RELEASES

NY = ZoneInfo("America/New_York")
SCHEMA = re.compile(r'(<script[^>]*type="application/ld\+json"[^>]*>)(.*?)(</script>)', re.S)
DATE_META = re.compile(r'<meta\b[^>]*property="article:(published|modified)_time"[^>]*>')


def eastern(value):
    if len(value) == 10:
        return value
    dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if dt.tzinfo is None:
        raise ValueError(f'Publication timestamp lacks offset: {value}')
    return dt.astimezone(NY).isoformat()


def normalize(root, articles):
    changed = False
    for article in articles:
        page = root / (article['id'] + '.html')
        original = page.read_text()
        paragraphs, doc = extract_article_text(original.encode(), article['id'])
        direct = doc.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," article-body ")]/p[not(contains(concat(" ",normalize-space(@class)," ")," editorial-note "))]')
        if direct:
            paragraphs = [p.text_content().split("Related context:", 1)[0] for p in direct]
        words = sum(len(p.split()) for p in paragraphs)
        assert words > 0, page
        stamp = article['date']
        release = RELEASES.get(article['id'])
        if release and stamp == release[0]:
            stamp = release[1]

        def modified(value):
            instant = eastern(value)
            if release and stamp == release[1]:
                # An initial, pre-release edit becomes public at first deployment.
                if instant == stamp[:10] or (len(instant) > 10 and
                        datetime.fromisoformat(instant) < datetime.fromisoformat(stamp)):
                    return stamp
            return instant

        for block in SCHEMA.finditer(original):
            obj = json.loads(block[2])
            if not isinstance(obj, dict) or obj.get('@type') not in ('Article', 'NewsArticle'):
                continue
            precise = obj['datePublished']
            if len(stamp) == 10 and len(precise) > 10:
                assert precise.startswith(stamp), page
                stamp = precise
        stamp = eastern(stamp)
        if article['date'] != stamp:
            article['date'] = stamp
            changed = True
        controls = expected_tickers(article, doc)
        if article.get('tickers', []) != controls:
            article['tickers'] = controls
            changed = True

        def schema(match):
            record = json.loads(match[2])
            if not isinstance(record, dict) or record.get('@type') not in ('Article','NewsArticle'):
                return match[0]
            revised = dict(record, datePublished=stamp, wordCount=words)
            if record.get('dateModified'):
                revised['dateModified'] = modified(record['dateModified'])
            if revised == record:
                return match[0]
            data = json.dumps(revised, ensure_ascii=False).replace('<', r'\u003c')
            return match[1] + data + match[3]

        def date_tag(match):
            return re.sub(r'content="([^"]+)"', lambda v: 'content="' + (
                stamp if match[1] == 'published' else modified(v[1])) + '"', match[0])

        text = DATE_META.sub(date_tag, SCHEMA.sub(schema, original))
        if len(stamp) > 10:
            label = datetime.fromisoformat(stamp).astimezone(NY).strftime('%b %-d, %Y · %-I:%M %p %Z')
            text = re.sub(r'<time datetime="[^"]+">[^<]*</time>',
                          lambda m: f'<time datetime="{stamp}">{label}</time>', text, count=1)
        # Imports occasionally included a second byline in the body.
        if 'data-editorial-byline' in text:
            text = re.sub(r'<div class="article-meta">[^<]*<time datetime="[^"]+">[^<]+</time></div>', '', text)
        def updated(m):
            instant = eastern(m[1])
            if len(instant) == 10:
                return m[0]
            local = datetime.fromisoformat(instant).astimezone(NY)
            return '<time datetime="' + instant + '">' + local.strftime('%b %-d, %Y · %-I:%M %p %Z') + '</time>'
        text = re.sub(r'<time datetime="([^"]+)">[^<]*</time>', updated, text)
        hero = doc.xpath('//img[@class="article-hero-image"]')
        if hero and article.get('imageSrcset') and not hero[0].get('srcset'):
            srcset = re.sub(r' \d+w$', ' '+hero[0].get('width')+'w', article['imageSrcset'])
            text = text.replace('class="article-hero-image"', 'class="article-hero-image" srcset="'+escape(srcset)+'"', 1)
            article['imageSrcset'] = srcset
            changed = True
        if text != original:
            page.write_text(text)
    return changed

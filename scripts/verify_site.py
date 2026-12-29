#!/usr/bin/env python3
"""Check published HTML, complete static discovery and generated card integrity."""
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlparse, unquote, urljoin
from datetime import datetime, timezone
import hashlib,json,re,xml.etree.ElementTree as ET
from lxml import html
ROOT=Path(__file__).resolve().parents[1]
BASE='https://globtechco.github.io/ttn-finans/'

def same_timestamp(left, right):
    """Compare ISO-8601 timestamps by instant, not by timezone spelling."""
    def parse(value):
        value = str(value).strip()
        if value.endswith('Z'):
            value = value[:-1] + '+00:00'
        return datetime.fromisoformat(value)
    a, b = parse(left), parse(right)
    # Some discovery manifests intentionally store calendar dates without a clock time.
    if len(str(left).strip()) == 10 or len(str(right).strip()) == 10:
        return a.date() == b.date()
    if a.tzinfo is None or b.tzinfo is None:
        return a == b
    return a.astimezone(timezone.utc) == b.astimezone(timezone.utc)

def verify_article_coverage(docs, ids):
    """Check published HTML independently of the generated catalog and cards."""
    missing = []
    for name, doc in docs.items():
        if name.removesuffix('.html') in ids:
            continue
        for raw in doc.xpath('//script[@type="application/ld+json"]/text()'):
            schema = json.loads(raw)
            if isinstance(schema, dict) and schema.get('@type') in ('Article', 'NewsArticle', 'BlogPosting'):
                missing.append(name)
                break
    if missing:
        raise ValueError("Published article HTML missing from articles.js: " + ", ".join(sorted(missing)))


def verify():
    articles=json.loads((ROOT/'articles.js').read_text().split('=',1)[1].strip().removesuffix(';'))
    ids={a['id'] for a in articles};assert len(ids)==len(articles)
    cards=json.loads((ROOT/'article-cards.js').read_text().split('const TTN_ARTICLES = ',1)[1].strip().removesuffix(';'))
    assert {a['id'] for a in cards}==ids
    cards_by_id={a['id']:a for a in cards}
    assert not any('body' in a or 'sources' in a for a in cards)
    assert (ROOT/'article-cards.js').stat().st_size < (ROOT/'articles.js').stat().st_size * .3
    docs={p.name:html.fromstring(p.read_text()) for p in ROOT.glob('*.html')}
    verify_article_coverage(docs, ids)
    inbound=defaultdict(set);broken=[];schema_count=0
    for name,doc in docs.items():
        if name.startswith('google') and not doc.xpath('//head'):continue
        if name.startswith('google') and not doc.xpath('//title'):continue
        # Shared navigation must remain keyboard-accessible on every public page.
        assert len(doc.xpath('//main[@id="main-content"][@tabindex="-1"]')) == 1, (name, 'main landmark')
        assert doc.xpath('//body/*[1][self::a][@class="skip-link"][@href="#main-content"]'), (name, 'skip link')
        menu = doc.xpath('//header//button[@class="nav-toggle"][@type="button"][@aria-controls="nav-links"][@aria-expanded="false"]')
        assert len(menu) == 1, (name, 'menu relationship')
        navigation = doc.xpath('//header//nav[@id="nav-links"][@aria-label="Main navigation"]')
        assert len(navigation) == 1 and navigation[0].xpath('.//a[contains(@href,"contact.html")]'), (name, 'contact navigation')
        assert len(navigation[0].xpath('.//a[contains(@href,"crypto.html")]')) == 1, (name, 'Crypto navigation')
        assert not any('nav-toggle' in (script.text or '') for script in doc.xpath('//script[not(@src)]')), (name, 'duplicate menu handler')
        all_ids = doc.xpath('//@id')
        assert len(all_ids) == len(set(all_ids)), (name, 'duplicate IDs')
        # All ordinary pages must load opt-in GA4, expose the consent dialog,
        # and let readers change their preference directly in the footer.
        if not name.startswith('google190079b83d1d8ba0'):
            sources = [src.split('?', 1)[0].rsplit('/', 1)[-1] for src in doc.xpath('//script/@src')]
            assert 'analytics.js' in sources, (name, 'missing GA4 loader')
            assert 'consent.js' in sources, (name, 'missing consent dialog loader')
            assert doc.xpath('//*[@data-cookie-preferences]'), (name, 'missing cookie preferences control')
        robots=' '.join(doc.xpath('//meta[@name="robots"]/@content'))
        if 'noindex' not in robots:
            assert len(doc.xpath('//h1'))==1,(name,'H1')
            title=doc.findtext('.//title');assert title and len(title)<=65,(name,'title',title)
            descriptions=doc.xpath('//meta[@name="description"]/@content');assert len(descriptions)==1 and 70<=len(descriptions[0])<=160,(name,'description',descriptions)
            canonical=doc.xpath('//link[@rel="canonical"]/@href');assert canonical==[BASE if name=='index.html' else BASE+name],(name,canonical)
        for value in doc.xpath('//script[@type="application/ld+json"]/text()'):json.loads(value);schema_count+=1
        for image in doc.xpath('//img'):assert image.get('alt') is not None,(name,'image alt')
        for element in doc.xpath('//*[@href or @src]'):
            attr='href' if element.get('href') is not None else 'src';value=element.get(attr);u=urlparse(value)
            if element.tag == 'a' and attr == 'href' and u.path:
                resolved = urlparse(urljoin(BASE + name, value))
                assert (resolved.netloc, unquote(resolved.path)) != ('globtechco.github.io', '/ttn-finans/index.html'), (name, 'Use canonical homepage link instead of index.html', value)
            if u.scheme in {'mailto','tel','data','javascript'}:continue
            if u.netloc and not value.startswith(BASE):continue
            if u.netloc:path=unquote(u.path.removeprefix('/ttn-finans/'))
            elif u.path.startswith('/ttn-finans/'):path=unquote(u.path.removeprefix('/ttn-finans/'))
            else:path=unquote(u.path.lstrip('/'))
            if not path:path=name if not u.netloc else 'index.html'
            target=ROOT/path
            if path.endswith('/'):target=target/'index.html'
            if not target.exists():broken.append((name,value))
            if element.tag=='a' and path!=name and path.removesuffix('.html') in ids:inbound[path].add(name)
        for image in doc.xpath('//img[@srcset]'):
            for item in image.get('srcset').split(','):
                source=item.strip().split()[0]
                if not urlparse(source).scheme:assert (ROOT/unquote(urlparse(source).path)).is_file(),(name,'srcset',source)
    assert not broken,broken
    for a in articles:
        doc=docs[a['id']+'.html']
        # The homepage owns the news search; article headers must never inherit it.
        assert not doc.xpath('//header//*[contains(concat(" ",normalize-space(@class)," ")," search-box ")]'), (a['id'], 'homepage-only search leaked into article header')
        # Audit every published article for unapproved social-share rows.
        forbidden_share_blocks = doc.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," editorial-share ")]')
        forbidden_share_links = doc.xpath(
            '//a[contains(@href,"linkedin.com/shareArticle") or '
            'contains(@href,"linkedin.com/sharing/share-offsite") or '
            'contains(@href,"x.com/intent/tweet") or '
            'contains(@href,"twitter.com/intent/tweet")]'
        )
        assert not forbidden_share_blocks and not forbidden_share_links, (a['id'], 'unauthorized social-share UI')
        share_styles = [href.split('?', 1)[0].rsplit('/', 1)[-1] for href in doc.xpath("//link[@rel='stylesheet']/@href")]
        share_scripts = [src.split('?', 1)[0].rsplit('/', 1)[-1] for src in doc.xpath('//script/@src')]
        # Every standalone article must use the shared editorial page template.
        if a['date'][:10] >= '2026-11-12':
            required_styles = {'style.css', 'editorial-theme.css', 'footer.css', 'editorial-meta.css', 'article-share.css', 'editorial-related.css'}
            assert required_styles.issubset(set(share_styles)), (a['id'], 'missing shared article styles', sorted(required_styles-set(share_styles)))
            required_scripts = {'editorial-theme.js', 'editorial-meta.js', 'article-share.js', 'analytics.js', 'consent.js'}
            assert required_scripts.issubset(set(share_scripts)), (a['id'], 'missing shared article scripts', sorted(required_scripts-set(share_scripts)))
            article_path = ROOT/(a['id']+'.html')
            article_source = article_path.read_text()
            if a['id'] in {'bitcoin-etfs-lose-1-44-billion-five-day-outflow-streak-november-2026', 'ethereum-ethlabs-drops-quick-slots-quantum-security-2027', 'anthropic-supported-regions-policy-effective-november-12-2026', 'nvidia-board-reportedly-preparing-remove-ceo-huang-november-12-2026'}:
                assert len(re.findall(r'<!doctype\s+html', article_source, re.I)) == 1, (a['id'], 'document must have exactly one HTML doctype')
            assert len(doc.xpath('//main[contains(concat(" ",normalize-space(@class)," ")," static-page ")]')) == 1, (a['id'], 'article must use the shared static-page layout')
            assert not doc.xpath('//main[contains(@class,"article-container")] | //article[contains(@class,"article-shell")] | //header[contains(@class,"article-header")]'), (a['id'], 'legacy unsupported article layout')
            assert len(doc.xpath('//main[contains(@class,"static-page")]/h1')) == 1, (a['id'], 'article headline must be in the shared page flow')
            assert len(doc.xpath('//main[contains(@class,"static-page")]/section[contains(@class,"editorial-body")]')) == 1, (a['id'], 'missing editorial body in shared page flow')
            if a['id'] in {'global-stocks-ai-selloff-9-trillion-november-21-2026','trump-data-center-tax-threat-ai-infrastructure-november-21-2026','bitcoin-two-year-low-55830-ai-market-selloff-november-21-2026','sec-fake-crypto-platforms-37-million-fraud-november-2026','sk-hynix-mars-cxl-memory-pooling-ai-inference-2026','swiss-inflation-snb-second-round-effects-december-policy-2026'}:
                assert len(doc.xpath('//main[contains(@class,"static-page")]/p[contains(concat(" ",normalize-space(@class)," ")," article-dek ")]')) == 1, (a['id'], 'duplicate or missing top deck')
                assert len(doc.xpath('//main//p[contains(concat(" ",normalize-space(@class)," ")," editorial-meta ")]')) == 1, (a['id'], 'duplicate or missing publication metadata')
                assert len(doc.xpath('//main//figure[contains(concat(" ",normalize-space(@class)," ")," ttn-editorial-figure ")]')) == 1, (a['id'], 'duplicate or missing hero cover')
                assert len(doc.xpath('//main//div[contains(concat(" ",normalize-space(@class)," ")," article-body ")]')) == 1, (a['id'], 'duplicate or missing article copy')
                assert len(doc.xpath('//main//section[contains(concat(" ",normalize-space(@class)," ")," editorial-body ")]/aside[contains(concat(" ",normalize-space(@class)," ")," editorial-sources ")]')) == 1, (a['id'], 'sources must follow article copy inside editorial body')
                assert len(doc.xpath('//body/footer[contains(concat(" ",normalize-space(@class)," ")," ttn-footer ")]')) == 1 and not doc.xpath('//main//footer[contains(concat(" ",normalize-space(@class)," ")," ttn-footer ")]'), (a['id'], 'duplicate or misplaced site footer')
                assert not doc.xpath('//time[contains(., "EET")]'), (a['id'], 'publication time must use New York')
                article_copy = doc.xpath('//main//div[contains(concat(" ",normalize-space(@class)," ")," article-body ")]')[0]
                body_links = article_copy.xpath('.//a[not(ancestor::div[contains(concat(" ",normalize-space(@class)," ")," article-tickers ")])]/@href')
                assert len(body_links) >= 2 and all(link.endswith('.html') and (ROOT/link).is_file() for link in body_links), (a['id'], 'article context links must point to internal TTN articles')
                deck = doc.xpath('//main/p[contains(concat(" ",normalize-space(@class)," ")," article-dek ")]')[0].text_content().split()
                assert 15 <= len(deck) <= 18, (a['id'], 'deck must contain 15-18 words', len(deck))
                assert len(doc.xpath('//head/title')) == 1 and len(doc.xpath('//head/title/text()')[0]) <= 65, (a['id'], 'SEO title length')
        if a['id'] in {'ai-cyberattacks-global-banks-financial-security-costs-2026','bitcoin-below-42000-quantum-security-fears-crypto-crash-december-2026','nvidia-delays-quarterly-filing-material-weaknesses-financial-controls-2026'}:
            article_copy = doc.xpath('//main//div[contains(concat(" ",normalize-space(@class)," ")," article-body ")]')
            assert len(article_copy) == 1, (a['id'], 'one article-body wrapper required for contextual link audit')
            body_links = article_copy[0].xpath('.//a[not(ancestor::div[contains(concat(" ",normalize-space(@class)," ")," article-tickers ")])]/@href')
            assert len(body_links) >= 2 and all(link.endswith('.html') and (ROOT/link).is_file() for link in body_links), (a['id'], 'at least two contextual internal TTN article links required')

        assert 'article-share.css' in share_styles, (a['id'], 'missing share stylesheet')
        assert 'article-share.js' in share_scripts, (a['id'], 'missing share script')
        from article_tickers import expected_tickers, INSTRUMENTS, TAG_XPATH
        site_footers=doc.xpath('//footer')
        assert len(site_footers)==1 and not doc.xpath('//main//footer'),(a['id'],'duplicate or misplaced site footer')
        ticker_labels=expected_tickers(a,doc)
        assert a.get("tickers", []) == ticker_labels, (a["id"], "catalog tickers differ from article")
        if a["section"] == "Crypto":
            assert not ticker_labels, a["id"]
        ticker_tags=doc.xpath(TAG_XPATH)
        ticker_blocks=doc.xpath('//main//div[contains(concat(" ",normalize-space(@class)," ")," article-tickers ")]')
        expected_symbols=sorted(INSTRUMENTS[label][0] for label in ticker_labels)
        assert sorted(t.get('data-tv') for t in ticker_tags)==expected_symbols,(a['id'],'missing or incorrect article tickers')
        if ticker_labels:
            assert len(ticker_blocks)==1,(a['id'],'ticker block')
            assert doc.xpath('//script[starts-with(@src,"chart.js") ]'),(a['id'],'missing chart controller')
            assert all(t.get('data-label') for t in ticker_tags),(a['id'],'ticker chart labels')
            editorial=doc.xpath('//main/section[contains(concat(" ",normalize-space(@class)," ")," editorial-body ")]')
            copy=doc.xpath('//main//div[contains(concat(" ",normalize-space(@class)," ")," article-body ")]')
            sources=doc.xpath('//main/section[contains(concat(" ",normalize-space(@class)," ")," editorial-body ")]/aside[contains(concat(" ",normalize-space(@class)," ")," editorial-sources ")]')
            assert len(editorial)==1 and len(copy)<=1,(a['id'],'article text structure')
            article_markup=(ROOT/(a['id']+'.html')).read_text()
            ticker_pos=article_markup.find('class="article-tickers"')
            body_pos=article_markup.find('class="article-body"')
            editorial_pos=article_markup.find('class="editorial-body"')
            source_positions=[p for p in (article_markup.find('class="editorial-sources"'),article_markup.find('class="article-sources"'),article_markup.find('<h2>Sources</h2>')) if p>=0]
            source_pos=min(source_positions) if source_positions else -1
            assert ticker_pos>=0 and (body_pos<ticker_pos if body_pos>=0 else editorial_pos<ticker_pos),(a['id'],'tickers must follow article text')
            if source_pos>=0:
                assert ticker_pos<source_pos,(a['id'],'tickers must precede sources')
            article_bodies=doc.xpath('//main//div[contains(concat(" ",normalize-space(@class)," ")," article-body ")]')
            required_position_ids={
                'entain-australia-austrac-185-million-aml-settlement-2026',
                'sap-10000-job-cuts-ai-restructuring-2026',
                'fidelity-chainlink-spot-etf-filing-2026',
            }
            # The three latest importer pages must place the ticker row directly
            # after the final article paragraph. Legacy pages use several older
            # templates and are covered by their existing order/structure checks.
            if a['id'] in required_position_ids:
                assert len(article_bodies)==1,(a['id'],'new importer article requires one .article-body wrapper')
                final_paragraphs=article_bodies[0].xpath('./p[last()]')
                assert len(final_paragraphs)==1 and final_paragraphs[0].getnext() is ticker_blocks[0],(a['id'],'TradingView tickers must immediately follow the final article paragraph')
        else:
            assert not ticker_blocks,(a['id'],'unexpected empty ticker block')
        if a['id'] in {
            'sec-fake-crypto-platforms-37-million-fraud-november-2026',
            'sk-hynix-mars-cxl-memory-pooling-ai-inference-2026',
            'swiss-inflation-snb-second-round-effects-december-policy-2026',
        }:
            body_nodes = doc.xpath('//main//div[contains(concat(" ",normalize-space(@class)," ")," article-body ")]')
            related_nodes = doc.xpath('//main//div[contains(concat(" ",normalize-space(@class)," ")," related-reading ")]')
            assert len(body_nodes) == 1, (a['id'], 'one article-body wrapper')
            if ticker_labels:
                assert len(ticker_blocks) == 1 and body_nodes[0].getnext() is ticker_blocks[0], (a['id'], 'tickers must immediately follow article text')
                if related_nodes:
                    assert ticker_blocks[0].getnext() is related_nodes[0], (a['id'], 'related reading must follow tickers')
            else:
                assert not ticker_blocks, (a['id'], 'no irrelevant ticker block')
        if a['date'][:10] >= '2026-11-26':
            deck_nodes = doc.xpath('//main/p[contains(concat(" ",normalize-space(@class)," ")," article-dek ")]')
            meta_nodes = doc.xpath('//main/p[contains(concat(" ",normalize-space(@class)," ")," editorial-meta ")]')
            assert len(deck_nodes) == 1 and len(meta_nodes) == 1, (a['id'], 'one deck and one publication metadata row are required')
            assert deck_nodes[0].getnext() is meta_nodes[0], (a['id'], 'publication date/time must appear directly below the deck')
            assert len(meta_nodes[0].xpath('.//time[@datetime]')) == 1, (a['id'], 'publication time missing or duplicated')
            displayed_time = meta_nodes[0].xpath('string(.//time)')
            assert any(zone in displayed_time for zone in ('EST', 'EDT')), (a['id'], 'publication time must use New York timezone')
            assert not doc.xpath('//main/p[contains(concat(" ",normalize-space(@class)," ")," article-kicker ")]//time'), (a['id'], 'date must not appear beside the category kicker')
        assert doc.xpath('//h1')[0].text_content()==a['title']
        schema=json.loads(doc.xpath('//script[@type="application/ld+json"]/text()')[0])
        from publication_integrity import eastern
        assert len(a["date"]) > 10, (a["id"], "missing publication time")
        byline = doc.xpath('//time[@datetime][1]/@datetime')
        assert byline and byline[0] == a["date"], (a["id"], "incorrect publication byline")
        assert schema.get("wordCount", 0) > 0, (a["id"], "missing wordCount")
        for stamp in [a["date"], schema["datePublished"], schema.get("dateModified", a["date"])]:
            assert eastern(stamp) == stamp, (a["id"], "expected New York timestamp", stamp)
        assert not doc.xpath("""//script[contains(., 'getElementById("year").textContent') and not(preceding::*[@id='year'])]"""), (a["id"], "premature footer year script")
        assert schema['articleSection']==a['section'],(a['id'],'article section')
        assert same_timestamp(schema['datePublished'], a['date']) and same_timestamp(a['date'], cards_by_id[a['id']]['date']),(a['id'],'publication date')
        published=doc.xpath('//meta[@property="article:published_time"]/@content')
        if published:assert len(published)==1 and same_timestamp(published[0], a['date']),(a['id'],'publication metadata')
        blocks=doc.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," editorial-related ")]')
        assert len(blocks)==1,(a['id'],'related blocks')
        links=blocks[0].xpath('.//a/@href')
        assert len(links)==3 and len(set(links))==3,(a['id'],links)
        assert all(i.endswith('.html') and (ROOT/i).is_file() and i!=a['id']+'.html' for i in links)
        assert a['section'] in {'Market Analysis','Tech & AI','Crypto'},a['id']
        if a['section']=='Crypto':assert a.get('format') in {'news','explainer','analysis'},a['id']
        assert inbound[a['id']+'.html'],(a['id'],'orphan')
        assert 'articles.js' not in (ROOT/(a['id']+'.html')).read_text()
    # Card previews must resolve without JavaScript, query-string workarounds, or missing assets.
    manifest=json.loads((ROOT/'scripts/social-card-manifest.json').read_text())['pages']
    manifest_by_page={record['page']: record for record in manifest}
    assert set(manifest_by_page).issubset(docs), ('unknown social card pages')
    assert len(manifest_by_page) >= 150, ('social card coverage unexpectedly reduced')
    from PIL import Image
    for name,record in manifest_by_page.items():
        # Reject malformed or mismatched social images before publishing.
        card_path=ROOT/record['image']
        with Image.open(card_path) as image:
            image.verify()
        with Image.open(card_path) as image:
            actual_width,actual_height=image.size
            actual_type=Image.MIME.get(image.format)
        assert (actual_width,actual_height)==(record['width'],record['height']),(name,'incorrect social image dimensions')
        assert actual_type==record['type'],(name,'incorrect social image MIME type')
        assert actual_width>=300 and actual_height>=157,(name,'social image too small for a large card')
        assert '?' not in record['image'] and '#' not in record['image'],(name,'non-immutable social image URL')
        doc=docs[name]
        canonical=BASE if name=='index.html' else BASE+name
        assert record['shareUrl']==canonical,(name,'canonical share URL')
        image_url=BASE+record['image']
        assert (ROOT/record['image']).is_file(),(name,'missing social image')
        assert (ROOT/record['image']).stat().st_size==record['bytes'],(name,'social image size')
        for attribute,value in [('property','og:image'),('property','og:image:secure_url'),('name','twitter:image')]:
            assert doc.xpath(f'//meta[@{attribute}="{value}"]/@content')==[image_url],(name,value)
        assert doc.xpath('//meta[@name="twitter:card"]/@content')==['summary_large_image'],(name,'twitter card')
        for prop,expected in [('og:image:width',str(record['width'])),('og:image:height',str(record['height'])),('og:image:type',record['type'])]:
            assert doc.xpath(f'//meta[@property="{prop}"]/@content')==[expected],(name,prop)
        assert doc.xpath('//meta[@property="og:url"]/@content')==[canonical],(name,'og:url')
    directory_links=set()
    for name in ['analysis.html','tech-ai.html','crypto.html']:
        directory=docs[name].xpath('//*[contains(concat(" ",normalize-space(@class)," ")," editorial-topics ")]')
        assert len(directory)==1
        directory_links.update(directory[0].xpath('.//a/@href'))
        section={'analysis.html':'Market Analysis','tech-ai.html':'Tech & AI','crypto.html':'Crypto'}[name]
        assert set(directory[0].xpath('.//a/@href')) == {a['id']+'.html' for a in articles if a['section']==section}, (name,'section exclusivity')
    assert directory_links=={i+'.html' for i in ids}
    card_version=hashlib.sha256((ROOT/'article-cards.js').read_bytes()).hexdigest()[:12]
    for name in ['index.html','analysis.html','tech-ai.html','crypto.html']:
        assert docs[name].xpath('//script[starts-with(@src,"article-cards.js")]/@src')==['article-cards.js?v='+card_version],(name,'stale card catalog')
        bundle='home-editorial.js' if name=='index.html' else 'archive-editorial.js'
        version=hashlib.sha256((ROOT/bundle).read_bytes()).hexdigest()[:12]
        sources=docs[name].xpath('//script/@src')
        assert sources.count(bundle+'?v='+version)==1,(name,'stale editorial bundle')
        assert not any(s.split('?')[0] in {'editorial-meta.js','archive-pagination.js','articles-ui.js','tech-ai-home.js','articles-archive.js','tech-ai.js','crypto.js'} for s in sources),(name,'duplicate editorial component')
    assert docs['index.html'].xpath('//noscript')
    assert 'This page could not be found' in docs['404.html'].text_content()
    assert not docs['404.html'].xpath('//base')
    assert docs['404.html'].xpath('//a[@class="skip-link"]/@href')==['#main-content']
    assert all(urlparse(url).scheme == 'https' for url in docs['404.html'].xpath('//link[@rel="stylesheet"]/@href'))
    assert docs['404.html'].xpath('//meta[@name="robots"]/@content')==['noindex,follow']
    ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'};urls=ET.parse(ROOT/'sitemap.xml').findall('s:url',ns)
    from refresh_sitemap import FIELD_ORDER
    for entry in urls:
        fields=[node.tag.removeprefix('{'+ns['s']+'}') for node in entry if node.tag.startswith('{'+ns['s']+'}')]
        assert all(field in FIELD_ORDER for field in fields), ('Unknown sitemap field', fields)
        assert fields==sorted(fields,key=FIELD_ORDER.get) and len(fields)==len(set(fields)), ('Invalid sitemap XSD field order', entry.find('s:loc',ns).text, fields)
    sitemap_locations=[u.find('s:loc',ns).text for u in urls]
    assert (ROOT/'sitemap-pages.txt').read_text(encoding='utf-8').splitlines()==sitemap_locations, 'Plain-text sitemap must match XML'
    assert len(sitemap_locations)==len(set(sitemap_locations)), 'Duplicate sitemap URLs'
    expected_locations=set()
    for name,doc in docs.items():
        canonical=doc.xpath('//link[@rel="canonical"]/@href')
        if not canonical or any('noindex' in value.lower() for value in doc.xpath('//meta[@name="robots"]/@content')):
            continue
        expected=BASE if name=='index.html' else BASE+name
        if canonical==[expected]:expected_locations.add(expected)
    assert set(sitemap_locations)==expected_locations, ('Incomplete sitemap', sorted(expected_locations-set(sitemap_locations)), 'Unexpected URLs', sorted(set(sitemap_locations)-expected_locations))
    assert all(u.find('s:lastmod',ns) is not None and u.find('s:lastmod',ns).text for u in urls)
    sitemap_lastmods = {
        u.find('s:loc', ns).text: u.find('s:lastmod', ns).text
        for u in urls
    }
    for name, doc in docs.items():
        canonical = doc.xpath('//link[@rel="canonical"]/@href')
        if len(canonical) != 1 or any('noindex' in value.lower() for value in doc.xpath('//meta[@name="robots"]/@content')):
            continue
        modified = doc.xpath('//meta[@property="article:modified_time"]/@content')
        if modified:
            assert len(modified) == 1, (name, 'duplicate article:modified_time')
            assert canonical[0] in sitemap_lastmods, (name, 'canonical page missing from sitemap')
            assert same_timestamp(sitemap_lastmods[canonical[0]], modified[0]), (name, 'sitemap lastmod must match verified article modification time')
    assert not any(u.find('s:loc',ns).text.endswith('404.html') for u in urls)
    assert (ROOT/'_config.yml').read_text().count('  - scripts')==1
    assert len(list((ROOT/'scripts').glob('*.json')))==2
    from audit_article_lengths import audit as audit_lengths
    short = [r for r in audit_lengths(ROOT) if r['status'] == 'FAIL']
    assert not short, [(r['id'], r['words'], r['minimum']) for r in short]
    print(f'PASS: {len(docs)} pages; {len(articles)} articles; {schema_count} JSON-LD blocks; no broken local references or orphan articles; complete topic directories, concise metadata, dated sitemap and approved editorial lengths.')
if __name__=='__main__':verify()

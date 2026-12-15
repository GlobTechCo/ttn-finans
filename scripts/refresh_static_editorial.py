#!/usr/bin/env python3
"""Refresh progressive-enhancement fallbacks and contextual links.
The generated topic archives are refreshed after editorial taxonomy corrections.

Run after editing articles.js. No external requests; requires Python 3.10+.
The runtime archive components and this script use the same section ID set.
"""
from pathlib import Path
import datetime, hashlib, html, json, re
from zoneinfo import ZoneInfo
from html.parser import HTMLParser
from editorial_topics import GROUPS, ANCHORS, RELATED

ROOT = Path(__file__).resolve().parents[1]
class Links(HTMLParser):
    def __init__(self):super().__init__();self.links=[]
    def handle_starttag(self,tag,attrs):
        if tag=='a':self.links.append(dict(attrs).get('href',''))
def legacy_archive_entries(catalog):
    """Keep published November pages accessible without rewriting their article bodies."""
    pages = (
        'bitcoin-reclaims-60000-weekend-rebound-november-21-2026.html',
        'eu-budget-2028-2034-cuts-digital-tax-november-2026.html',
        'eu-indonesia-trade-agreement-european-exporters-2026.html',
        'sec-fake-crypto-platforms-37-million-fraud-november-2026.html',
        'sk-hynix-mars-cxl-memory-pooling-ai-inference-2026.html',
        'swiss-inflation-snb-second-round-effects-december-policy-2026.html',
        'crypto-bitcoin-seven-week-losing-streak.html',
        'market-analysis-morgan-stanley-bullish-stocks.html',
        'tech-ai-nvidia-reinstates-jensen-huang.html',
        'crowdstrike-zscaler-43-9-billion-cybersecurity-deal-2026.html',
        'ecb-tokenized-securities-eurosystem-collateral-2027.html',
        'global-banks-trading-revenue-record-301-billion-2026.html',
    )
    for filename in pages:
        page = ROOT / filename
        if page.stem in catalog or not page.is_file():
            continue
        source = page.read_text(encoding='utf-8')
        if 'noindex' in source.lower():
            continue
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', source, re.S):
            data = json.loads(block)
            if isinstance(data, dict) and data.get('@type') in ('Article', 'NewsArticle'):
                yield dict(id=page.stem, title=data['headline'], section=data['articleSection'],
                           date=data['datePublished'])
                break

def escape(value):return html.escape(str(value),quote=True)
def replace_container(text,identity,content):
    # Cards contain nested divs, so find the matching closing div by depth.
    start=re.search(r'<div\b[^>]*\bid="'+re.escape(identity)+r'"[^>]*>',text)
    if not start:raise ValueError('Missing '+identity)
    depth=1
    for tag in re.finditer(r'</?div\b[^>]*>',text[start.end():],re.I):
        depth += -1 if tag.group().startswith('</') else 1
        if depth==0:
            end=start.end()+tag.start()
            return text[:start.end()]+content+text[end:]
    raise ValueError('Unclosed '+identity)
def marked(text,key,content):
    block=f'<!-- {key}:start -->\n{content}\n<!-- {key}:end -->'
    pattern=r'<!-- '+key+r':start -->.*?<!-- '+key+r':end -->'
    return re.sub(pattern,lambda m:block,text,flags=re.S) if re.search(pattern,text,re.S) else None


def recover_approved_dec14_package():
    """One-time recovery of the owner-uploaded Markdown ZIP; existing importer validates it."""
    import io, tempfile, zipfile, subprocess, sys, importlib
    from PIL import Image
    archive = ROOT / "TTN-Finance-2026-12-14.zip"
    if not archive.is_file():
        return
    catalog_path = ROOT / "articles.js"
    old = json.loads(catalog_path.read_text().split("=",1)[1].strip().removesuffix(";"))
    ids = {a["id"] for a in old}
    expected = {"canada-inflation-bank-of-canada", "clickhouse-goldman-sachs-funding", "bitmine-ethereum-treasury"}
    if expected <= ids:
        return
    assert not expected & ids, "Partial recovery requires review"
    assert archive.stat().st_size < 30_000_000
    base = "https://globtechco.github.io/ttn-finans/"
    related = {
        "canada-inflation-bank-of-canada": ["bank-of-canada-rate-hike-october-28-2026","cpi-inflation-explained","us-november-cpi-gasoline-core-december-2026"],
        "clickhouse-goldman-sachs-funding": ["alibaba-ai-cloud-revenue-jumps-53-infrastructure-spending-cash-flow-november-20-2026","microsoft-365-outage-shared-cloud-infrastructure-2026","europe-sovereign-cloud-push-us-tech-dominance-2026"],
        "bitmine-ethereum-treasury": ["ether-etf-outflows-bitmine-6-million-eth-liquidations-november-10","babylon-kraken-staking-value-locked-2026","matsuya-ginza-usdc-jpyc-checkout-pilot-2026"]
    }
    seo = {"canada-inflation-bank-of-canada":"Canada Inflation Falls to 2.4% in November",
           "clickhouse-goldman-sachs-funding":"ClickHouse Raises $500M at $25 Billion Valuation",
           "bitmine-ethereum-treasury":"Bitmine Holds 6.109 Million ETH, Nears 5% of Supply"}
    alts = {"canada-inflation-bank-of-canada":"Editorial illustration of the Bank of Canada headquarters sign",
            "clickhouse-goldman-sachs-funding":"Editorial illustration of ClickHouse office branding",
            "bitmine-ethereum-treasury":"Editorial illustration of Bitmine and Ethereum branding on a laptop"}
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(archive) as source:
        assert sum(i.file_size for i in source.infolist()) < 100_000_000
        articles = json.loads(source.read("articles.json"))
        assert {a["slug"] for a in articles} == expected and len(articles)==3
        target = Path(tmp) / "approved-recovery.zip"
        manifest = []
        with zipfile.ZipFile(target,"w",zipfile.ZIP_DEFLATED) as z:
            for a in articles:
                slug=a["slug"]; title=a["title"]; deck=a["deck"]; section=a["section"]; date=a["preparedAt"]
                assert 15 <= len(deck.split()) <= 18
                assert datetime.datetime.fromisoformat(date).utcoffset() == datetime.timedelta(hours=-5)
                blocks=[p.strip() for p in a["body"].split("\n\n") if p.strip()]
                words=sum(len(p.split()) for p in blocks if not p.startswith("## "))
                assert 700 <= words <= 900, (slug,words)
                body="".join("<h2>"+escape(p[3:])+"</h2>" if p.startswith("## ") else "<p>"+escape(p)+"</p>" for p in blocks)
                cover="assets/editorial/"+slug+"-cover.webp"
                sm="assets/responsive/"+slug+"-cover-480.webp"
                md="assets/responsive/"+slug+"-cover-960.webp"
                raw=source.read(a["image"])
                im=Image.open(io.BytesIO(raw)); im.load()
                assert im.format=="WEBP" and abs(im.width/im.height-16/9)<0.06, (slug,im.size)
                if im.size != (2576,1438):
                    from PIL import ImageOps
                    im=ImageOps.fit(im,(2576,1438),method=Image.Resampling.LANCZOS)
                    normalized=io.BytesIO()
                    im.save(normalized,format="WEBP",quality=92)
                    raw=normalized.getvalue()
                z.writestr(cover,raw)
                for width,path in [(480,sm),(960,md)]:
                    out=io.BytesIO()
                    im.resize((width,round(im.height*width/im.width)),Image.Resampling.LANCZOS).save(out,format="WEBP",quality=85)
                    z.writestr(path,out.getvalue())
                sources=[{"label":u.split("/")[2],"url":u} for u in a["sources"]]
                if slug=="bitmine-ethereum-treasury":
                    sources.append({"label":"SEC Form 8-K, Exhibit 99.1","url":"https://www.sec.gov/Archives/edgar/data/1829311/000149315226056596/ex99-1.htm"})
                refs=related[slug]; assert all(x in ids for x in refs)
                schema={"@context":"https://schema.org","@type":"NewsArticle","headline":title,"description":deck,"datePublished":date,"dateModified":date,"articleSection":section,"wordCount":words,"image":[base+cover],"author":{"@type":"Organization","name":"TTN Finance"},"publisher":{"@type":"Organization","name":"TTN Finance","url":base},"mainEntityOfPage":{"@type":"WebPage","@id":base+slug+".html"}}
                category={"Market Analysis":"analysis.html","Tech & AI":"tech-ai.html","Crypto":"crypto.html"}[section]
                meta='<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+escape(seo[slug])+' | TTN Finance</title><meta name="description" content="'+escape(deck)+'"><link rel="canonical" href="'+base+slug+'.html">'
                for key,value in {"og:type":"article","og:site_name":"TTN Finance","og:title":title,"og:description":deck,"og:url":base+slug+".html","og:image":base+cover,"article:published_time":date,"article:modified_time":date,"article:section":section}.items():
                    meta+='<meta property="'+key+'" content="'+escape(value)+'">'
                for key,value in {"twitter:card":"summary_large_image","twitter:title":title,"twitter:description":deck,"twitter:image":base+cover}.items():
                    meta+='<meta name="'+key+'" content="'+escape(value)+'">'
                meta+='<script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False)+'</script>'
                srcset=sm+" 480w, "+md+" 960w, "+cover+" 2576w"
                page='<!DOCTYPE html><html lang="en"><head>'+meta+'</head><body><main class="container article-page static-page" id="main-content" tabindex="-1"><p class="article-kicker"><a href="'+category+'">'+escape(section)+'</a></p><h1>'+escape(title)+'</h1><p class="article-dek">'+escape(deck)+'</p><figure class="ttn-editorial-figure"><img class="article-hero-image" src="'+cover+'" width="2576" height="1438" alt="'+escape(alts[slug])+'" srcset="'+srcset+'" sizes="(max-width: 900px) calc(100vw - 36px), 820px"></figure><section class="editorial-body"><div class="article-body">'+body+'</div></section></main></body></html>'
                z.writestr(slug+".html",page)
                manifest.append({"slug":slug,"title":title,"dek":deck,"section":section,"format":"news","date":date,"cover":cover,"imageAlt":alts[slug],"seoTitle":seo[slug],"sources":sources,"related":refs,"tickers":[]})
            z.writestr("publication-manifest.json",json.dumps(manifest,ensure_ascii=False))
        subprocess.run([sys.executable,str(ROOT/"scripts/import_publication_zip.py"),str(target)],check=True,cwd=ROOT)
        # The legacy importer has a replacement allowlist; preserve all unrelated catalog records exactly.
        imported=json.loads(catalog_path.read_text().split("=",1)[1].strip().removesuffix(";"))
        new=[a for a in imported if a["id"] in expected]
        assert len(new)==3
        catalog_path.write_text("const TTN_ARTICLES = "+json.dumps(old+new,ensure_ascii=False,separators=(",",":"))+";\n")
    import editorial_topics
    importlib.reload(editorial_topics)
    globals().update(GROUPS=editorial_topics.GROUPS,ANCHORS=editorial_topics.ANCHORS,RELATED=editorial_topics.RELATED)
    print("Recovered three owner-approved December 14 articles through the existing importer.")

def refresh():
    recover_approved_dec14_package()
    # Keep the canonical article catalogue, generated cards and static category
    # archives aligned with the approved Nov. 30 decks (15-18 words each).
    catalog_path = ROOT / 'articles.js'
    catalog_text = catalog_path.read_text(encoding='utf-8')
    separator = catalog_text.index('=')
    catalog_prefix = catalog_text[:separator + 1]
    articles = json.loads(catalog_text[separator + 1:].strip().removesuffix(';'))
    approved_decks = {
        'iraq-weighs-opec-suspension-oil-quota-dispute-2026':
            'Iraq’s quota dispute with OPEC has escalated, putting the group’s production coordination and 2027 supply talks at risk.',
        'gigabyte-traces-nvidia-ai-servers-china-malaysian-shipment-2026':
            'Gigabyte says Nvidia AI servers found in China originated from a Malaysian shipment, raising fresh export-control questions.',
        'kucoin-delists-monero-privacy-coins-trading-venue-2026':
            'KuCoin’s Monero delisting removes another major trading venue as privacy-focused cryptocurrencies face mounting exchange restrictions.',
    }
    catalogue_changed = False
    for article in articles:
        approved_deck = approved_decks.get(article.get('id'))
        if approved_deck and article.get('dek') != approved_deck:
            article['dek'] = approved_deck
            catalogue_changed = True
    if catalogue_changed:
        catalog_path.write_text(
            catalog_prefix + ' ' + json.dumps(articles, ensure_ascii=False, separators=(',', ':')) + ';\n',
            encoding='utf-8'
        )
    byid={a['id']:a for a in articles}
    # Keep corrected cover URLs versioned in every generated archive and homepage card.
    cover_cache_versions = {
        'oil-surges-tanker-attacks-strait-of-hormuz-supply-fears-december-2026': '20261201-tanker-coverfix',
        'cosmos-hub-restarts-emergency-security-halt-disclosure-2026': '20261201-atom-coverfix',
    }
    for article in articles:
        version = cover_cache_versions.get(article.get('id'))
        if not version:
            continue
        for key in ('image', 'imageSmall', 'imageMedium'):
            value = article.get(key)
            if value and '?v=' not in value:
                article[key] = value + '?v=' + version
        srcset = article.get('imageSrcset')
        if srcset:
            article['imageSrcset'] = re.sub(
                r'((?:\.webp|\.png|\.jpg))(\s+\d+w)',
                lambda match: match.group(1) + '?v=' + version + match.group(2),
                srcset
            )
    # Sync approved recent editorial leads to standalone article pages.
    # The article database is canonical; cards and HTML must agree.
    for article in articles:
        if not ('2026-10-31' <= article.get('date','')[:10] <= '2026-11-02'):
            continue
        target=ROOT/(article['id']+'.html')
        if not target.is_file():
            continue
        lead=next((part for part in article.get('body',[]) if part.startswith('<p>')),None)
        if not lead:
            continue
        text=target.read_text()
        match=re.search(r'(<(?:div|section)\b[^>]*class="editorial-body"[^>]*>\s*)(<p>[\s\S]*?</p>)',text)
        if not match:
            # Some older editorials open with an h2; do not block unrelated publication.
            continue
        text=text[:match.start(2)]+lead+text[match.end(2):]
        target.write_text(text)
    sections = {'Market Analysis': 'analysis.html', 'Tech & AI': 'tech-ai.html', 'Crypto': 'crypto.html'}
    assert all(a.get('section') in sections for a in articles), 'Every article needs a canonical section'
    def dates(article):
        value=datetime.datetime.fromisoformat(article['date'])
        if value.tzinfo is None:value=value.replace(tzinfo=datetime.timezone.utc)
        return value.astimezone(datetime.timezone.utc)
    # The November 23 approved cover masters are 2576px wide; keep their srcset descriptors accurate.
    full_width_cover_slugs = {
        'market-analysis-morgan-stanley-bullish-stocks',
        'tech-ai-nvidia-reinstates-jensen-huang',
        'crypto-bitcoin-seven-week-losing-streak',
    }
    for article in articles:
        if article.get('id') in full_width_cover_slugs and article.get('imageSrcset'):
            article['imageSrcset'] = article['imageSrcset'].replace('1672w', '2576w')
    latest=sorted(articles,key=dates,reverse=True)
    card_keys={'id','section','format','title','dek','imageAlt','author','date','tickers','image','imageSmall','imageMedium','imageSrcset'}
    cards=[{k:v for k,v in a.items() if k in card_keys} for a in articles]
    # Force browsers to refresh the two December 1 covers whose image bytes were
    # corrected in place after their Oil and Cosmos assignments were reversed.
    cover_cache_versions = {
        'oil-surges-tanker-attacks-strait-of-hormuz-supply-fears-december-2026': '20261201-tanker-coverfix',
        'cosmos-hub-restarts-emergency-security-halt-disclosure-2026': '20261201-atom-coverfix',
    }
    for card in cards:
        version = cover_cache_versions.get(card.get('id'))
        if not version:
            continue
        for key in ('image', 'imageSmall', 'imageMedium'):
            value = card.get(key)
            if value and '?v=' not in value:
                card[key] = value + '?v=' + version
        srcset = card.get('imageSrcset')
        if srcset:
            card['imageSrcset'] = re.sub(
                r'((?:\.webp|\.png|\.jpg))(\s+\d+w)',
                lambda match: match.group(1) + '?v=' + version + match.group(2),
                srcset
            )
    (ROOT/'article-cards.js').write_text('/* Generated by scripts/refresh_static_editorial.py; full text lives on article pages. */\nconst TTN_ARTICLES = '+json.dumps(cards,ensure_ascii=False,separators=(',',':'))+';\n')
    card_version=hashlib.sha256((ROOT/'article-cards.js').read_bytes()).hexdigest()[:12]
    groups={k:[i for i in ids if i in byid] for k,ids in GROUPS.items()}
    assigned=[i for ids in groups.values() for i in ids]
    assert len(set(assigned))==len(assigned),'Duplicate topic assignment'
    # New material still appears in the full static archive before topic review.
    unassigned=[a['id'] for a in articles if a['id'] not in assigned]
    if unassigned:groups['More reporting']=unassigned
    topics={i:k for k,ids in groups.items() for i in ids}
    for a in articles:
        page=ROOT/(a['id']+'.html');text=page.read_text()
        # Imported approved ZIPs can include a Related reading block with only
        # two links. Complete it to three distinct valid site articles rather
        # than skipping the page and failing the entire publication batch.
        selected=[]
        existing_related=re.search(r'<(?:aside|section|div)\b[^>]*class="[^"]*editorial-related[^"]*"[^>]*>.*?</(?:aside|section|div)>',text,re.S|re.I)
        if existing_related:
            links=Links();links.feed(existing_related.group())
            selected=[href.removesuffix('.html') for href in links.links if href.endswith('.html') and href.removesuffix('.html') in byid and href.removesuffix('.html')!=a['id']]
            selected=list(dict.fromkeys(selected))
            if len(selected)==3:continue
            text=text[:existing_related.start()]+text[existing_related.end():]
        # Preserve older, explicit editorial reading recommendations.
        for paragraph in re.findall(r'<p\b[^>]*>\s*Related reading:.*?</p>',text,re.S|re.I):
            links=Links();links.feed(paragraph)
            selected.extend(href.removesuffix('.html') for href in links.links if href.endswith('.html') and href.removesuffix('.html') in byid)
            text=text.replace(paragraph,'')
        candidates=RELATED.get(a['id'],[])+ANCHORS.get(topics[a['id']],[])+groups[topics[a['id']]]
        for candidate in candidates:
            if candidate!=a['id'] and candidate in byid and candidate not in selected:selected.append(candidate)
        selected=[i for i in dict.fromkeys(selected) if i!=a['id']]
        # New topics may have fewer than three articles: backfill from the wider archive.
        for other in latest:
            if len(selected)>=3:break
            if other['id']!=a['id'] and other['id'] not in selected:selected.append(other['id'])
        selected=selected[:3]
        assert len(selected)==3,(a['id'],selected)
        links=''.join(f'<li><a href="{escape(i)}.html">{escape(byid[i]["title"])}</a></li>' for i in selected)
        block='<aside class="editorial-related" aria-labelledby="related-reading-title"><h2 id="related-reading-title">Related reading</h2><ul>'+links+'</ul></aside>'
        text=text.replace('</main>',block+'\n</main>',1)
        if 'editorial-related.css' not in text:text=text.replace('</head>','<link rel="stylesheet" href="editorial-related.css?v=audit-20261018">\n</head>')
        page.write_text(text)

    def card(a,section):
        image=escape(a.get('imageSmall') or a['image']);srcset=a.get('imageSrcset')
        responsive=f' srcset="{escape(srcset)}" sizes="(max-width:700px) calc(100vw - 40px), 400px"' if srcset else ''
        # Preserve the actual publication hour in the static category archives.
        parsed=datetime.datetime.fromisoformat(a['date'].replace('Z','+00:00'))
        if parsed.tzinfo is not None:
            local=parsed.astimezone(ZoneInfo('America/New_York'))
            label=local.strftime('%b %-d, %Y · %-I:%M %p %Z')
        else:
            label=parsed.strftime('%b %-d, %Y')
        return f'<article class="editorial-archive-card"><a class="editorial-archive-media" href="{a["id"]}.html"><img src="{image}"{responsive} alt="{escape(a.get("imageAlt") or a["title"])}" width="640" height="360" loading="lazy" decoding="async"></a><div class="editorial-archive-content"><span class="ttn-original-badge">{escape(section)}</span><h3><a href="{a["id"]}.html">{escape(a["title"])}</a></h3><p class="editorial-dek">{escape(a["dek"])}</p><div class="editorial-meta"><span class="editorial-author">{escape(a.get("author") or "TTN Research Desk")}</span><time datetime="{escape(a["date"])}">{label}</time></div></div></article>'
    legacy_entries = list(legacy_archive_entries(byid))
    for filename,identity,section in [('analysis.html','analysis-archive','Market Analysis'),('tech-ai.html','tech-ai-archive','Tech & AI'),('crypto.html','crypto-archive','Crypto')]:
        page=ROOT/filename;text=page.read_text();items=[a for a in latest if a['section']==section];ids={a['id'] for a in items}
        featured=[a for a in items if a.get('format') in {'news','analysis'}] if section=='Crypto' else items
        text=replace_container(text,identity,''.join(card(a,section) for a in featured[:12]))
        if section=='Crypto':
            text=replace_container(text,'crypto-explainers',''.join(card(a,'Crypto explainer') for a in [a for a in items if a.get('format')=='explainer'][:4]))
        directory='<section class="editorial-topics" aria-labelledby="browse-topics-title"><h2 id="browse-topics-title">Browse by topic</h2><p>Reporting and explainers from the full archive.</p>'
        archive_groups = dict(groups)
        archive_groups.setdefault('More reporting', [])
        for topic,groupids in archive_groups.items():
            entries=sorted((byid[i] for i in groupids if i in ids),key=dates,reverse=True)
            if topic == 'More reporting':
                entries.extend(a for a in legacy_entries if a['section'] == section)
                entries.sort(key=dates, reverse=True)
            if entries:
                directory+=f'<details><summary>{escape(topic)} <span>({len(entries)})</span></summary><ul>'+''.join(f'<li><a href="{a["id"]}.html">{escape(a["title"])}</a></li>' for a in entries)+'</ul></details>'
        directory+='</section>'
        replacement=marked(text,'editorial-topics',directory)
        if replacement is None:text=text.replace('</main>','<!-- editorial-topics:start -->\n'+directory+'\n<!-- editorial-topics:end -->\n</main>')
        else:text=replacement
        if 'editorial-related.css' not in text:text=text.replace('</head>','<link rel="stylesheet" href="editorial-related.css?v=audit-20261018">\n</head>')
        # The archives neither initialize nor display the external news feed.
        text=re.sub(r'<script\b[^>]*src="(?:news|config)\.js[^\"]*"[^>]*></script>\s*','',text)
        page.write_text(text)
    page=ROOT/'index.html';text=page.read_text()
    # Match top-story.js: the lead story has its own prominent slot and must not
    # be duplicated in one of the three homepage editorial grids.
    now=datetime.datetime.now(datetime.timezone.utc)
    featured=next((a for a in latest if a.get('id') and a.get('title') and a.get('image') and a.get('format') in {'news','analysis'} and dates(a)<=now),None)
    featured_id=featured['id'] if featured else None
    for identity,section in [('ttn-articles','Market Analysis'),('tech-ai-home','Tech & AI'),('crypto-home','Crypto')]:
        items=[a for a in latest if a['section']==section and a['id']!=featured_id and (section!='Crypto' or a.get('format') in {'news','analysis'})][:4]
        text=replace_container(text,identity,''.join(card(a,section) for a in items))
    fallback='<noscript><section class="editorial-nojs" aria-labelledby="nojs-latest"><h2 id="nojs-latest">Latest original reporting</h2><p>Live quotes and the external news feed require JavaScript. TTN articles and topic archives remain available below.</p><ul>'+''.join(f'<li><a href="{a["id"]}.html">{escape(a["title"])}</a></li>' for a in latest[:12])+'</ul></section></noscript>'
    replacement=marked(text,'editorial-nojs',fallback)
    if replacement is None:
        text=text.replace('<main class="container home-layout">','<main class="container home-layout">\n<h1 class="home-heading">Financial news, market analysis and technology</h1>\n<!-- editorial-nojs:start -->\n'+fallback+'\n<!-- editorial-nojs:end -->')
        text=text.replace('</head>','<noscript><style>.home-top-row,.home-news-row{display:none}</style></noscript>\n<link rel="stylesheet" href="editorial-related.css?v=audit-20261018">\n</head>')
    else:text=replacement
    page.write_text(text)
    # Keep the authored components separate, but serve them in dependency order
    # through one deterministic bundle per surface. News/quotes stay independent.
    bundle_inputs = {
        'home-editorial.js': ['editorial-meta.js', 'archive-pagination.js', 'articles-ui.js', 'tech-ai-home.js', 'crypto.js'],
        'archive-editorial.js': ['editorial-meta.js', 'archive-pagination.js', 'articles-archive.js', 'tech-ai.js', 'crypto.js'],
    }
    bundle_versions = {}
    for bundle, components in bundle_inputs.items():
        content = '/* Generated by scripts/refresh_static_editorial.py; edit the source components. */\n'
        content += '\n;\n'.join((ROOT/component).read_text().rstrip() for component in components) + '\n'
        (ROOT/bundle).write_text(content)
        bundle_versions[bundle] = hashlib.sha256(content.encode()).hexdigest()[:12]
    for filename in ['index.html', 'analysis.html', 'tech-ai.html', 'crypto.html']:
        page = ROOT/filename
        text = page.read_text()
        bundle = 'home-editorial.js' if filename == 'index.html' else 'archive-editorial.js'
        components = set(bundle_inputs[bundle]) | {bundle}
        inserted = False
        def bundled_script(match):
            nonlocal inserted
            src = re.search(r'src="([^\"]+)"', match.group()).group(1).split('?', 1)[0]
            if src not in components:
                return match.group()
            if inserted:
                return ''
            inserted = True
            return '<script src="' + bundle + '?v=' + bundle_versions[bundle] + '"></script>'
        text = re.sub(r'<script\b[^>]*src="[^\"]+"[^>]*></script>', bundled_script, text)
        assert inserted, (filename, 'missing editorial scripts')
        page.write_text(text)
    # Cards do not need to download the text of every article. Standalone
    # article pages already contain their complete content and ticker tags.
    for page in ROOT.glob('*.html'):
        text=page.read_text();old=text
        if page.name in {'index.html','analysis.html','tech-ai.html','crypto.html'}:
            text=re.sub(r'(?:articles|article-cards)\.js(?:\?[^"\s>]*)?','article-cards.js?v='+card_version,text)
        else:
            text=re.sub(r'<script\b[^>]*src="articles\.js[^\"]*"[^>]*></script>\s*','',text)
            if page.stem in byid:
                text=re.sub(r'<script\b[^>]*src="config\.js[^\"]*"[^>]*></script>\s*','',text)
        if text!=old:page.write_text(text)
    from article_tickers import refresh_article_tickers
    refresh_article_tickers(ROOT)
    from ad_placements import refresh_ad_placements
    refresh_ad_placements(ROOT)
    # Ensure full, accessible GA4 opt-in on every historical and new article.
    from repair_analytics_consent import repair as repair_analytics_consent
    repair_analytics_consent(ROOT)
    from refresh_sitemap import refresh_sitemap
    refresh_sitemap(ROOT)
    print(f'Refreshed {len(articles)} article links, three full topic archives and homepage fallbacks.')
if __name__=='__main__':refresh()

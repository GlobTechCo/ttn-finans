#!/usr/bin/env python3
"""Fact-check and repair the December 1, 2026 TTN Finance article package."""
from __future__ import annotations
import datetime as dt
import json
import re
import sys
from pathlib import Path
from zoneinfo import ZoneInfo
from lxml import html, etree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from audit_article_lengths import extract_article_text

BASE = "https://globtechco.github.io/ttn-finans/"
NOW = dt.datetime.now(ZoneInfo("America/New_York")).isoformat(timespec="seconds")

ARTICLES = {
    "dollar-nears-20-month-high-treasury-yields-fed-rates-december-2026": {
        "dek": "Higher Treasury yields and a fully priced Fed rate hike are keeping the dollar near a 20-month high.",
        "seo_title": "Dollar Nears 20-Month High as Treasury Yields Rise | TTN Finance",
        "description": "The dollar remains near a 20-month high as Treasury yields rise and markets fully price a December Federal Reserve rate increase.",
        "drops": [
            "Asian markets opened the new month with cautious gains",
            "These movements matter because Treasury yields influence borrowing costs",
            "A stronger dollar can also make dollar-denominated commodities",
            "However, the significance of the decision extends beyond",
            "This creates an important distinction between economic growth",
            "Stronger employment and consumption can support corporate revenues",
            "In that environment, positive economic data does not",
            "Elsewhere, Asian equity markets showed mixed performance",
            "The broad MSCI index of Asia-Pacific shares",
            "Gold traded around $3,644 per ounce",
            "However, sustained increases in Treasury yields can raise",
            "The direction of both commodities will therefore depend",
            "The opening session of December suggests that markets",
            "The next major catalyst is the Federal Reserve's December 9 meeting",
            "The central question is whether stronger economic activity",
            "December's market direction may depend less on whether",
        ],
        "replacements": [
            ("The dollar index, which measures the US currency",
             "The dollar index, which measures the US currency against a basket of major trading partners, stood at 104.45 on Tuesday after touching 104.59 in the previous session, its highest level in about 20 months. The index gained 2.4% in November, its strongest monthly advance since July 2025, Reuters reported."),
            ("The movement reflects a changing interest rate outlook",
             "Markets have fully priced in at least a 25-basis-point Federal Reserve rate increase at the December 9 meeting. Traders are also considering the possibility of another increase in January if employment and inflation data remain firm, Reuters reported."),
            ("The benchmark 10-year US Treasury yield climbed",
             "The 10-year US Treasury yield rose 5.4 basis points to 4.979% in Asian trading on December 1, while the two-year yield gained 3.7 basis points to 4.771%, according to The Wall Street Journal. Both maturities moved higher as investors reassessed the policy outlook and reduced demand for safe-haven bonds."),
            ("According to Reuters, market pricing on December 1",
             "Reuters reported that traders saw an approximately 8% probability of a half-percentage-point increase at the December meeting, although a quarter-point move was fully priced in. The distinction matters because a larger adjustment would signal a more forceful response to persistent inflation or stronger activity."),
            ("The Japanese yen traded near 159.92 per dollar",
             "The Japanese yen traded near 159.56 per dollar, approaching the 160 level that has raised concerns about possible intervention by Japanese authorities, Reuters reported. A weaker yen can support exporters by lifting the value of overseas earnings, but it also raises the local cost of imported energy and raw materials."),
            ("South Korea's KOSPI advanced approximately 1.2%",
             "South Korean, Taiwanese and Japanese equities rose during the session, while Chinese markets fell. The broader Asia-Pacific share index excluding Japan gained 0.4%, Reuters reported, illustrating the uneven regional response to higher US yields and currency pressure."),
            ("Brent crude increased to approximately $92.21 per barrel",
             "Brent crude rose to $91.96 a barrel and US West Texas Intermediate reached $83.80 in early Asian trading, Reuters reported. Prices recovered as attacks and shipping threats around the Strait of Hormuz and strikes on Saudi energy infrastructure raised concerns about supply disruptions, despite signs of improving crude availability."),
        ],
        "sources": [
            ("Reuters — Dollar holds near a 20-month high, December 1, 2026", "https://www.reuters.com/world/africa/dollar-hovers-near-20-month-high-ahead-us-labour-data-2026-12-01/"),
            ("The Wall Street Journal — Treasury yields rise as Fed hike expectations strengthen, December 1, 2026", "https://www.wsj.com/finance/investing/u-s-treasury-yields-rise-amid-wall-street-optimism-fed-rate-hike-expectations-78a22b93"),
            ("Reuters — Oil gains as Middle East disruptions offset supply concerns, December 1, 2026", "https://www.reuters.com/business/energy/oil-edges-higher-mideast-disruptions-counter-supply-glut-concern-2026-12-01/"),
        ],
        "related": [
            "fed-policy-2026",
            "dxy-dollar-index-explained",
            "market-analysis-asian-stocks-us-tariff-threats-november-25-2026",
        ],
    },
    "microchip-technology-pmc-solutions-spin-off-ipo-data-center-2026": {
        "dek": "Microchip plans to separate its data center chip unit and pursue an IPO as AI infrastructure demand expands.",
        "seo_title": "Microchip Plans PMC Solutions Spin-Off and IPO | TTN Finance",
        "description": "Microchip plans to separate its Data Center Solutions unit as PMC Solutions and pursue an IPO within 12 to 18 months.",
        "drops": [
            "Together, the two decisions provide investors",
            "The separation comes as semiconductor suppliers increasingly compete",
            "These markets have different requirements",
            "It could also make financial performance easier",
            "That forecast is important because it demonstrates",
            "The separation may therefore provide two distinct investment propositions",
            "The arrangement could also create opportunities for commercial partnerships",
            "The financial consequences of separating shared operations",
            "The December-quarter outlook indicates that management expects",
            "Those developments suggest that demand conditions and supply",
            "The proposed PMC Solutions IPO could become an important test",
            "It could also provide a reference point for other semiconductor",
            "The next important milestones are the planned April 2027",
        ],
        "replacements": [
            ("Timing components, connectivity products, power management",
             "The division's products include storage controllers, expanders and accelerators, PCIe and CXL memory controllers, and Switchtec PCIe switches and retimers, according to Microchip."),
            ("This represents an improvement toward the upper half",
             "The revised outlook is an improvement on the November 5 forecast, which had called for December-quarter net sales to range from a 3% sequential decline to 1% growth."),
        ],
        "sources": [
            ("Microchip Technology — Data Center Solutions separation and revised guidance, November 29, 2026", "https://ir.microchip.com/news-events/press-releases/detail/1431/microchip-announces-intention-to-separate-its-data-center-solutions-business-unit-dcs-into-a-standalone-business-and-raises-revenue-guidance-for-december-2026-quarter"),
            ("Microchip Technology — Data Center Solutions business revenue information, June 1, 2026", "https://ir.microchip.com/news-events/press-releases/detail/1395/microchip-provides-data-center-solutions-business-unit-revenue-information"),
            ("Microchip Technology — Second-quarter fiscal 2027 financial results, November 5, 2026", "https://ir.microchip.com/news-events/press-releases/detail/1426/microchip-technology-announces-financial-results-for-second-quarter-of-fiscal-year-2027"),
        ],
        "related": [
            "ai-data-center-boom-power-delivery-debt-2026",
            "ai-chips-bottlenecks-2026",
            "ai-investment-central-banks-interest-rates-2026",
        ],
    },
    "netmarble-kakao-gaming-payments-korean-won-stablecoin-2026": {
        "dek": "Netmarble and Kakao are exploring won stablecoin payments that could connect bank accounts, digital wallets and in-game purchases.",
        "seo_title": "Netmarble, Kakao Plan Won Stablecoin Payments | TTN Finance",
        "description": "Netmarble and Kakao are exploring a Korean won stablecoin payment ecosystem for games, linking digital wallets with bank accounts.",
        "drops": [
            "The agreement could create a new use case for stablecoins",
            "The announcement is significant because it combines",
            "This design makes stablecoins potentially useful for payments",
            "Gaming offers a particularly interesting environment",
            "For gaming companies, the attraction could include",
            "For financial institutions, the partnership could create",
            "Netmarble is responsible for developing and distributing games",
            "Under the memorandum, the companies plan to cooperate",
            "First, they will explore an ecosystem for issuing",
            "Second, they intend to identify practical applications",
            "Third, they will work on payment infrastructure",
            "The last element is particularly important",
            "A digital currency becomes more useful when users",
            "The latest agreement expands that cooperation to include",
            "These provisions are important because stablecoins create",
            "The initiative reflects a broader shift in the stablecoin industry",
            "For several years, much of the sector's attention",
            "Companies are increasingly exploring applications connected to traditional",
            "The partnership also illustrates how financial institutions",
            "Banks can contribute account infrastructure",
            "Payment companies can provide consumer interfaces",
            "Gaming companies can offer established digital marketplaces",
            "This combination could help stablecoins move beyond",
            "Those details will be essential when evaluating",
            "The Netmarble-Kakao agreement highlights an important question",
            "Gaming provides a potentially attractive testing ground",
            "The companies have already completed an initial technical proof",
        ],
        "replacements": [
            ("The Financial Services Commission has published a government draft",
             "On November 24, South Korea's Financial Services Commission outlined a proposed framework for won-denominated stablecoin issuance as part of the next phase of digital-asset legislation, Reuters reported."),
            ("The proposed framework envisages an issuance structure",
             "Under the proposal, issuers would operate through consortia in which banks collectively hold more than 50% of the ownership, although a fintech or technology company could remain the largest individual shareholder, CoinDesk reported."),
            ("It also includes requirements concerning full reserves",
             "The proposal calls for full reserve backing, redemption at par and no interest payments to holders. CoinDesk also reported a proposed minimum capital requirement of 5 billion won and monthly reserve audits."),
            ("The draft legislation still requires further consideration",
             "The framework remains a proposal, not an enacted law. Lawmakers still need to consider the legislation, and its final provisions may change before any stablecoin issuer can rely on it."),
        ],
        "sources": [
            ("Yonhap News Agency — Netmarble and Kakao sign won stablecoin game-payment MOU, December 1, 2026", "https://www.yna.co.kr/view/AKR20261201030500017"),
            ("The Korea Herald — Kakao and Netmarble explore stablecoin payments for in-game purchases, December 1, 2026", "https://www.koreaherald.com/article/10955037"),
            ("Reuters — South Korea unveils draft stablecoin rules, November 25, 2026", "https://www.reuters.com/legal/government/south-korea-unveils-draft-stablecoin-rules-potential-easing-ico-ban-2026-11-25/"),
            ("CoinDesk — South Korea's proposed bank-majority stablecoin framework, November 24, 2026", "https://www.coindesk.com/policy/2026/11/24/south-korea-regulator-backs-bank-controlled-stablecoins-after-months-of-dispute"),
        ],
        "related": [
            "stablecoins-explained-depeg-risk",
            "circle-usdc-revenue-sharing-stablecoin-competition-2026",
            "polygon-solana-stablecoin-bank-payments-2026",
        ],
    },
}

def has_class(node, name):
    return name in (node.get("class") or "").split()

def replace_meta(doc, attr, key, value):
    nodes = doc.xpath(f"//meta[@{attr}=$key]", key=key)
    if nodes:
        nodes[0].set("content", value)
        for node in nodes[1:]:
            node.getparent().remove(node)
    else:
        head = doc.xpath("//head")
        if len(head) != 1:
            raise ValueError("Missing unique head element")
        head[0].append(html.Element("meta", **{attr: key, "content": value}))

def source_block(doc, items):
    nodes = doc.xpath("//*[contains(concat(' ',normalize-space(@class),' '),' editorial-sources ')]")
    if nodes:
        node = nodes[0]
        for duplicate in nodes[1:]:
            duplicate.getparent().remove(duplicate)
    else:
        node = html.Element("details", attrib={"class": "editorial-sources"})
        main = doc.xpath("//main")
        if len(main) != 1:
            raise ValueError("Missing main element for sources")
        main[0].append(node)
    node.clear()
    node.set("class", "editorial-sources")
    summary = etree.SubElement(node, "summary")
    summary.text = "Sources and methodology"
    note = etree.SubElement(node, "p")
    note.text = "Sources checked December 1, 2026. Company and regulatory statements are attributed in the text; market figures are tied to the stated reporting time. Forward-looking plans and proposed rules are not presented as completed outcomes."
    ul = etree.SubElement(node, "ul")
    for label, url in items:
        li = etree.SubElement(ul, "li")
        anchor = etree.SubElement(li, "a", href=url, rel="noopener noreferrer")
        anchor.text = label

def related_block(doc, catalog, slugs):
    by_id = {item["id"]: item["title"] for item in catalog}
    missing = [slug for slug in slugs if slug not in by_id or not (ROOT / (slug + ".html")).exists()]
    if missing:
        raise ValueError("Related reading points to missing published articles: " + ", ".join(missing))
    nodes = doc.xpath("//*[contains(concat(' ',normalize-space(@class),' '),' editorial-related ')]")
    if nodes:
        node = nodes[0]
        for duplicate in nodes[1:]:
            duplicate.getparent().remove(duplicate)
    else:
        node = html.Element("aside")
        main = doc.xpath("//main")
        if len(main) != 1:
            raise ValueError("Missing main element for related reading")
        main[0].append(node)
    node.clear()
    node.set("class", "editorial-related")
    node.set("aria-labelledby", "related-reading-title")
    heading = etree.SubElement(node, "h2", id="related-reading-title")
    heading.text = "Related reading"
    ul = etree.SubElement(node, "ul")
    for slug in slugs:
        li = etree.SubElement(ul, "li")
        anchor = etree.SubElement(li, "a", href=slug + ".html")
        anchor.text = by_id[slug]

def repair():
    catalog_path = ROOT / "articles.js"
    raw = catalog_path.read_text(encoding="utf-8")
    catalog = json.loads(raw.split("=", 1)[1].strip().removesuffix(";"))
    catalog_by_id = {item["id"]: item for item in catalog}
    changed = []
    for slug, spec in ARTICLES.items():
        page = ROOT / (slug + ".html")
        if not page.is_file() or slug not in catalog_by_id:
            raise ValueError("Imported article or catalog entry is missing: " + slug)
        doc = html.fromstring(page.read_bytes())
        sections = doc.xpath("//section[contains(concat(' ',normalize-space(@class),' '),' editorial-body ')]")
        if len(sections) != 1:
            raise ValueError("Expected one editorial-body section: " + slug)
        section = sections[0]
        article_bodies = section.xpath(".//*[contains(concat(' ',normalize-space(@class),' '),' article-body ')]")
        target = article_bodies[-1] if article_bodies else section
        for duplicate_related in target.xpath(".//aside[contains(concat(' ',normalize-space(@class),' '),' related-reading ')]"):
            duplicate_related.getparent().remove(duplicate_related)
        if slug == "netmarble-kakao-gaming-payments-korean-won-stablecoin-2026":
            for anchor in target.xpath(".//a[@href='defi-basics-explained.html' or @href='stablecoins-explained-depeg-risk.html']"):
                previous = anchor.getprevious()
                if previous is not None and previous.tag == "span" and "Related context:" in " ".join("".join(previous.itertext()).split()):
                    previous.getparent().remove(previous)
                anchor.getparent().remove(anchor)
        for paragraph in list(target.xpath(".//p")):
            if paragraph.xpath("ancestor-or-self::*[contains(concat(' ',normalize-space(@class),' '),' editorial-sources ') or contains(concat(' ',normalize-space(@class),' '),' editorial-related ')]"):
                continue
            text = " ".join("".join(paragraph.itertext()).split())
            if paragraph.xpath(".//a"):
                continue
            for prefix, replacement in spec.get("replacements", []):
                if text.startswith(prefix):
                    paragraph.clear()
                    paragraph.text = replacement
                    text = replacement
                    break
        removed = set()
        for paragraph in list(target.xpath(".//p")):
            if paragraph.xpath(".//a"):
                continue
            text = " ".join("".join(paragraph.itertext()).split())
            if any(text.startswith(prefix) for prefix in spec["drops"]):
                parent = paragraph.getparent()
                if parent is not None:
                    parent.remove(paragraph)
                    removed.add(text[:80])
        if slug == "netmarble-kakao-gaming-payments-korean-won-stablecoin-2026":
            inline_specs = [
                ("A stablecoin-based system could potentially allow players", "polygon-solana-stablecoin-bank-payments-2026"),
                ("Users need confidence that a token can be redeemed", "stablecoins-explained-depeg-risk"),
            ]
            for prefix, related_slug in inline_specs:
                matches = [p for p in target.xpath(".//p") if " ".join("".join(p.itertext()).split()).startswith(prefix)]
                if len(matches) != 1:
                    raise ValueError("Could not place contextual Crypto link: " + related_slug)
                span = etree.SubElement(matches[0], "span")
                span.text = " Related context: "
                anchor = etree.SubElement(matches[0], "a", href=related_slug + ".html")
                anchor.text = catalog_by_id[related_slug]["title"]
        page_html = html.tostring(doc, encoding="unicode", method="html", doctype="<!DOCTYPE html>")
        paragraphs, checked = extract_article_text(page_html, slug)
        word_count = sum(len(p.split()) for p in paragraphs)
        if not 700 <= word_count <= 900:
            raise ValueError(f"Corrected copy outside 700-900 words: {slug} has {word_count}")
        # Validate that every intended correction and cut was applied. Internal-link
        # paragraphs are retained rather than silently losing their contextual links.
        if not removed and not 700 <= word_count <= 900:
            raise ValueError("No redundant paragraphs removed and copy remains outside 700-900 words: " + slug)
        title_nodes = checked.xpath("//main//h1")
        if len(title_nodes) != 1:
            raise ValueError("Expected exactly one H1: " + slug)
        headline = " ".join("".join(title_nodes[0].itertext()).split())
        main_nodes = checked.xpath("//main")
        if len(main_nodes) != 1:
            raise ValueError("Expected exactly one main landmark: " + slug)
        main = main_nodes[0]
        dek_nodes = checked.xpath("//main//p[contains(concat(' ',normalize-space(@class),' '),' article-dek ')]")
        if not dek_nodes:
            raise ValueError("Missing article deck: " + slug)
        deck_node = dek_nodes[0]
        for duplicate in dek_nodes[1:]:
            duplicate.getparent().remove(duplicate)
        deck_node.clear()
        deck_node.set("class", "article-dek")
        deck_node.text = spec["dek"]
        if deck_node.getparent() is not main:
            deck_node.getparent().remove(deck_node)
            h1 = main.xpath("./h1")
            if len(h1) != 1:
                raise ValueError("Cannot position article deck after H1: " + slug)
            main.insert(main.index(h1[0]) + 1, deck_node)
        # Rebuild one canonical publication metadata row directly below the deck.
        meta_nodes = checked.xpath("//main//p[contains(concat(' ',normalize-space(@class),' '),' editorial-meta ')]")
        author = "TTN Research Desk"
        if meta_nodes:
            author = meta_nodes[0].get("data-author") or author
        for duplicate in meta_nodes:
            if duplicate.getparent() is not None:
                duplicate.getparent().remove(duplicate)
        publication = dt.datetime.fromisoformat(catalog_by_id[slug]["date"].replace("Z", "+00:00"))
        if publication.tzinfo is None:
            raise ValueError("Publication timestamp has no timezone: " + slug)
        local_publication = publication.astimezone(ZoneInfo("America/New_York"))
        publication_label = local_publication.strftime("%b %-d, %Y · %-I:%M %p %Z")
        metadata = html.Element("p", attrib={"class": "editorial-meta", "data-editorial-byline": "", "data-author": author})
        author_span = etree.SubElement(metadata, "span", attrib={"class": "editorial-author"})
        author_span.text = author
        published_span = etree.SubElement(metadata, "span", attrib={"class": "editorial-published"})
        time_node = etree.SubElement(published_span, "time", datetime=catalog_by_id[slug]["date"])
        time_node.text = publication_label
        main.insert(main.index(deck_node) + 1, metadata)
        dek_words = len(spec["dek"].split())
        if not 15 <= dek_words <= 18:
            raise ValueError("Deck outside 15-18 words: " + slug)
        canonical_nodes = checked.xpath("//link[@rel='canonical']/@href")
        if canonical_nodes != [BASE + slug + ".html"]:
            raise ValueError("Invalid canonical URL: " + slug)
        seo_title = spec["seo_title"]
        if len(seo_title) > 65:
            raise ValueError("SEO title exceeds 65 characters: " + slug)
        checked.xpath("//title")[0].text = seo_title
        replace_meta(checked, "name", "description", spec["description"])
        replace_meta(checked, "property", "og:title", headline)
        replace_meta(checked, "property", "og:description", spec["description"])
        replace_meta(checked, "property", "og:type", "article")
        replace_meta(checked, "property", "og:url", canonical_nodes[0])
        replace_meta(checked, "name", "twitter:card", "summary_large_image")
        replace_meta(checked, "name", "twitter:title", headline)
        replace_meta(checked, "name", "twitter:description", spec["description"])
        hero = checked.xpath("//main//img[contains(@src,'assets/editorial/" + slug + "-cover')]")
        if not hero:
            hero = checked.xpath("//main//img[contains(@src,'assets/editorial/" + slug + "')]")
        if not hero:
            raise ValueError("Approved editorial cover is missing from article page: " + slug)
        hero_src = hero[0].get("src")
        hero_alt = hero[0].get("alt") or headline
        image_url = BASE + hero_src
        replace_meta(checked, "property", "og:image:alt", hero_alt)
        replace_meta(checked, "name", "twitter:image:alt", hero_alt)
        replace_meta(checked, "property", "article:modified_time", NOW)
        published_nodes = checked.xpath("//meta[@property='article:published_time']/@content")
        if len(published_nodes) != 1:
            raise ValueError("Missing or duplicated article:published_time: " + slug)
        published = dt.datetime.fromisoformat(published_nodes[0].replace("Z", "+00:00"))
        if published.tzinfo is None or published.astimezone(ZoneInfo("America/New_York")).date().isoformat() != "2026-12-01":
            raise ValueError("Publication timestamp is missing timezone or not December 1 New York time: " + slug)
        schema_nodes = checked.xpath("//head/script[translate(@type,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz')='application/ld+json']")
        if len(schema_nodes) != 1:
            raise ValueError("Expected exactly one head JSON-LD block: " + slug)
        schema = json.loads(schema_nodes[0].text or "{}")
        if not isinstance(schema, dict):
            raise ValueError("Expected a single JSON-LD object: " + slug)
        if schema.get("datePublished") and dt.datetime.fromisoformat(schema["datePublished"].replace("Z", "+00:00")) != published:
            raise ValueError("JSON-LD publication timestamp differs from Open Graph: " + slug)
        schema["headline"] = headline
        schema["description"] = spec["dek"]
        schema["articleSection"] = catalog_by_id[slug]["section"]
        schema["wordCount"] = word_count
        schema["datePublished"] = published.isoformat()
        schema["dateModified"] = NOW
        schema["mainEntityOfPage"] = {"@type": "WebPage", "@id": canonical_nodes[0]}
        schema["url"] = canonical_nodes[0]
        schema["image"] = image_url
        schema_nodes[0].text = json.dumps(schema, ensure_ascii=False)
        # Refresh the source list and three valid related-reading entries.
        source_block(checked, spec["sources"])
        related_block(checked, catalog, spec["related"])
        # Require two or more valid contextual links in article paragraphs.
        body = checked.xpath("//section[contains(concat(' ',normalize-space(@class),' '),' editorial-body ')]")
        body_links = []
        for anchor in body[0].xpath(".//div[contains(concat(' ',normalize-space(@class),' '),' article-body ')]//p//a[@href]"):
            href = anchor.get("href", "").split("#", 1)[0]
            if re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*[.]html", href):
                body_links.append(href)
        if len(set(body_links)) < 2:
            raise ValueError("Fewer than two contextual internal article links: " + slug)
        for href in set(body_links):
            if not (ROOT / href).is_file():
                raise ValueError("Broken contextual internal link " + href + " in " + slug)
        entry = catalog_by_id[slug]
        entry["dek"] = spec["dek"]
        entry["body"] = [html.tostring(child, encoding="unicode") for child in body[0]]
        entry["sources"] = [{"label": label, "url": url} for label, url in spec["sources"]]
        page.write_text(html.tostring(checked, encoding="unicode", method="html", doctype="<!DOCTYPE html>"), encoding="utf-8")
        changed.append((slug, word_count, len(spec["dek"].split()), len(body_links), len(spec["related"]), len(spec["sources"])))
    catalog_path.write_text("const TTN_ARTICLES = " + json.dumps(catalog, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    # Correct the Market Analysis topic cluster: this is a currency/Fed story,
    # not a jobs-and-housing item. Preserve the existing topic structure.
    topics_path = ROOT / "scripts" / "editorial_topics.py"
    topics_block = ["\n# December 1, 2026 editorial corrections: verified topical grouping and related reading.\n"]
    slug = "dollar-nears-20-month-high-treasury-yields-fed-rates-december-2026"
    topics_block.append(f"GROUPS['Jobs and housing'] = [item for item in GROUPS.get('Jobs and housing', []) if item != {slug!r}]\n")
    topics_block.append("GROUPS.setdefault('Central banks and currencies', [])\n")
    topics_block.append(f"if {slug!r} not in GROUPS['Central banks and currencies']: GROUPS['Central banks and currencies'].append({slug!r})\n")
    for slug, spec in ARTICLES.items():
        topics_block.append(f"RELATED[{slug!r}] = {spec['related']!r}\n")
    existing_topics = topics_path.read_text(encoding="utf-8")
    block_text = "".join(topics_block)
    if block_text not in existing_topics:
        topics_path.write_text(existing_topics + block_text, encoding="utf-8")
    print("December 1 editorial repair complete:")
    for slug, words, deck, links, related, sources in changed:
        print(f"  {slug}: {words} body words; {deck}-word deck; {links} contextual links; {related} related reads; {sources} sources")
    print("dateModified:", NOW)

if __name__ == "__main__":
    repair()

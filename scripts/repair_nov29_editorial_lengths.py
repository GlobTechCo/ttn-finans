#!/usr/bin/env python3
"""Editorial correction for the Nov. 29, 2026 OPEC+ and Hyundai imports.

The uploaded archive remains untouched. This post-import step replaces only the
two overlength article bodies with reviewed 700-900-word copy, preserves source
asides and page templates, and refreshes Article JSON-LD word counts.
"""
import json
import re
from pathlib import Path
from lxml import html, etree

ROOT = Path(__file__).resolve().parents[1]
REPAIR_DATE = "2026-11-29"

ARTICLES = {
    "opec-plus-oil-output-2027-iran-war-supply-policy": [
        ("OPEC+ entered its November 29 meeting facing a problem that extends beyond the usual question of whether to increase or reduce production. The group must balance disrupted exports, geopolitical uncertainty, disagreements over national production capacity and the possibility of a substantial global oil surplus in 2027.", None),
        ("According to Reuters, members had reached an agreement in principle to maintain existing production targets during the first quarter of 2027. People familiar with the discussions cited uncertainty surrounding the US-Iran war and its effects on production and exports. The virtual meetings were scheduled to begin at 1300 GMT on Sunday; the expected agreement had not yet been formally announced when Reuters published its report.", None),
        ("The distinction between an agreement in principle and an adopted decision matters. Markets respond not only to official targets but also to implementation, actual output and the volume of oil reaching buyers. For investors, the central question is whether OPEC+ can continue influencing supply when members face different economic and political incentives.", None),
        ("The conflict involving Iran has changed the environment in which producers make decisions. Earlier in the year, geopolitical disruption pushed oil prices above $100 a barrel. Prices later eased as Gulf exports increased and expectations of a possible supply surplus returned. Higher export volumes, however, do not eliminate risks to shipping routes, energy infrastructure and regional security.", None),
        ("A deterioration in regional security could reduce available exports even if producers maintain their official targets. Conversely, improved conditions could release additional supply into a market already anticipating weaker prices. OPEC+ therefore has to assess production capacity without knowing how much crude can reliably reach customers under different geopolitical scenarios.", None),
        ("The difference between nominal capacity and export availability is important. A country may be able to produce more oil in theory while logistical or infrastructure constraints prevent those barrels from reaching international markets. This makes headline production targets an incomplete guide to the supply actually available to refiners.", None),
        ("The group's second challenge is internal. OPEC+ had planned to establish new 2027 production targets using assessments of each member's capacity. Reuters reported that Iraq and Kazakhstan challenged assessments they considered too low. Because capacity estimates help determine permitted output, disputes can complicate negotiations over quotas.", None),
        ("Members seeking to expand production may resist limits they believe underestimate their potential. The United Arab Emirates left OPEC and OPEC+ earlier this year after seeking more flexibility to increase output. Angola had already left OPEC in 2024, while Iraq has warned it could consider leaving if its allocation is not raised.", None),
        ("These developments do not mean OPEC+ has lost its influence. The group still coordinates a substantial share of global production. But agreement becomes harder when national priorities diverge: some members want to maximize output and export revenue, while others prefer restraint to support prices.", None),
        ("The global supply outlook adds pressure. Reuters reported that Rystad Energy expects a surplus of approximately 5 million barrels per day in 2027, equivalent to roughly 5% of worldwide demand, even if Gulf supplies recover only partially. That is a forecast, not an established outcome; it depends on production, consumption, inventories and the availability of disrupted supply.", None),
        ("If demand grows more slowly than expected while producers outside OPEC+ expand output, maintaining current targets could contribute to downward price pressure. The United States is important in this context. Reuters noted that American producers continue gaining market share, increasing competition for traditional exporters.", None),
        ("A larger surplus would have uneven effects across the energy industry. Producers with higher operating costs could face weaker margins, while companies with low-cost reserves may prove more resilient. Oil-importing economies could benefit from lower import bills, although exchange rates, taxes and retail pricing affect how much relief reaches consumers.", None),
        ("Investors should distinguish among three indicators: official OPEC+ targets, actual physical exports and expectations for future demand. A decision to maintain targets would provide continuity rather than introduce a fresh increase or reduction in supply. Its immediate market impact may be limited if traders have already anticipated the outcome.", [
            ("OPEC+ targets", "opec-plus-december-oil-output-targets-unchanged-november-2026.html")
        ]),
        ("The more important signal may come after the meeting. Investors will watch compliance with existing arrangements, progress on disputed capacity assessments and whether members can agree on a broader framework for 2027. A formal announcement should also be assessed against subsequent production and export data.", None),
        ("The meeting highlights a structural challenge for the oil market, not simply a quarterly adjustment. OPEC+ retains considerable influence, but its ability to use that influence depends on cooperation among members with increasingly different economic priorities. Geopolitical disruption makes coordination harder, while expectations of additional supply in 2027 constrain the group's room to support prices through restraint.", None),
        ("For investors, the question is no longer only whether OPEC+ cuts or increases output. It is whether the organization can maintain credible coordination while competing producers expand their presence. The answer will help determine how much influence the group retains over oil prices during 2027.", [
            ("oil prices", "oil-near-100-inflation-2026.html")
        ]),
        ("TTN Finance analysis. Forecasts are attributed to their respective sources and are not TTN forecasts. This article is not investment advice.", None),
    ],
    "hyundai-ai-factory-20000-gpu-south-korea-funding": [
        ("South Korea has approved approximately 2.2 trillion won in financing for Hyundai Motor Group's planned artificial-intelligence computing infrastructure, giving the industrial group a substantial foundation for developing autonomous-driving and robotics technologies.", None),
        ("The financing forms part of a wider 4.3 trillion won package approved for five advanced-industry projects under the National Growth Fund. The Financial Services Commission disclosed the approvals on November 29, following a management committee meeting on November 26.", None),
        ("Hyundai's project, known as HMG AI Factory, is expected to acquire approximately 20,000 graphics processing units and lease computing capacity to Hyundai Motor, Kia and other group companies. The facility is planned for the Saemangeum industrial development area in North Jeolla Province and is the first major project under Hyundai's broader 9 trillion won investment plan for the region.", None),
        ("The approved financing totals approximately 2.2041 trillion won: 440.8 billion won in equity investment and 1.7633 trillion won in loans. Hyundai affiliates and the Advanced Strategic Industry Fund will provide the equity, while the loan package combines 1 trillion won from the policy-backed fund with 763.3 billion won from private financial institutions.", None),
        ("The structure combines corporate equity, policy-backed capital and private lending, spreading the commitment across participants while directing funding toward infrastructure considered important to South Korea's industrial competitiveness.", None),
        ("HMG AI Factory is expected to acquire computing hardware and lease GPU resources to affiliated companies. The operation must ultimately generate enough revenue from computing services to justify its investment and running costs; the financing approval itself does not establish that it will do so.", None),
        ("Automakers need computing to develop and test AI used in vehicles, factories and robots. Autonomous-driving systems process camera, radar, lidar and other sensor data. Developers train models on real-world driving records and simulations, including difficult weather and unexpected obstacles.", None),
        ("Robotics adds another source of demand. Industrial machines need to interpret surroundings, identify objects, plan movements and interact with physical environments. Hyundai's investment reflects the expansion of physical AI: systems that act in the real world through vehicles, machines and robots.", None),
        ("Hyundai could gain an advantage by connecting computing infrastructure with its existing automotive and manufacturing operations. Its vehicles, production facilities and engineering teams can provide environments for developing and testing systems. That differs from software companies that depend on external industrial partners to validate models in physical settings.", None),
        ("Computing capacity alone does not create commercially successful autonomous vehicles or robots. The investment must translate into faster development, better vehicle performance, more efficient production or new revenue. Technical progress does not guarantee regulatory approval or adoption.", None),
        ("The project reflects a broader change in AI infrastructure. Cloud providers and technology companies have invested heavily in GPUs and data centres as demand for model training and deployment has grown. Hyundai's planned 20,000-GPU deployment shows that large industrial companies also want more direct access to computing resources.", [
            ("AI infrastructure", "ai-data-center-boom-power-delivery-debt-2026.html")
        ]),
        ("Its initial model is focused on supplying computing to group companies, not building a broad external cloud business. Dedicated capacity could reduce reliance on outside providers and give Hyundai more control over availability.", None),
        ("The reporting reviewed for this article did not identify the project's final hardware supplier. It would therefore be premature to describe the investment as a confirmed procurement contract for Nvidia, AMD or another chipmaker. For GPU manufacturers, it represents potential demand, but the impact depends on procurement timing, specifications and supplier selection.", None),
        ("Other approved projects included 530 billion won for Doosan's high-performance copper-clad laminate production, 1.1 trillion won in loans for Korean Air's future aviation mobility platform, 400 billion won for HD Hydrogen's fuel-cell facilities and 95 billion won for game developer NX3 Games.", None),
        ("Those approvals show that the fund is supporting several parts of an industrial ecosystem. AI computing relies on semiconductors, advanced electronic materials, power infrastructure and commercial applications. The Financial Services Commission's reported figures put the fund's cumulative approvals at 28.3 trillion won, approaching its 30 trillion won annual target.", None),
        ("The financing is an important milestone, but it is not evidence that the facility is already operational. Hyundai must still procure GPUs, establish the site and build systems to manage computing capacity. Power availability, cooling, construction schedules and utilization will affect the economics.", None),
        ("GPU depreciation is another risk. Equipment is expensive and can lose competitiveness as new processors arrive. A facility with low utilization could struggle to earn an attractive return.", None),
        ("For investors, useful indicators will include procurement announcements, construction progress, computing utilization and evidence that AI investment improves Hyundai's industrial operations. The commercial case will depend on whether the infrastructure supports measurable gains rather than simply adding capacity.", [
            ("AI investment", "samsung-ai-data-center-infrastructure-expansion-november-2026.html")
        ]),
        ("Hyundai's AI factory is part of a wider shift in automaker competition, with software, automation, computing and robotics becoming more important alongside conventional vehicle production. The Saemangeum project gives the group a way to connect those activities through dedicated computing resources.", None),
        ("The financing decision illustrates how industrial policy can influence where capital flows in the technology sector. Hyundai has secured a major funding commitment, but its long-term value will depend on execution, utilization and the commercial performance of the AI applications it supports.", None),
        ("TTN Finance analysis. The financing approval is not evidence that the facility is already operational. This article is not investment advice.", None),
    ],
}

HEADINGS = {
    "opec-plus-oil-output-2027-iran-war-supply-policy": {
        0: "A Supply Decision Shaped by Geopolitical Risk",
        6: "Capacity Disputes Test OPEC+ Cohesion",
        9: "A Potential Surplus Limits the Group's Options",
        13: "What Oil-Market Investors Should Watch",
    },
    "hyundai-ai-factory-20000-gpu-south-korea-funding": {
        0: "How the 2.2 Trillion Won Financing Works",
        6: "Why Automakers Need Dedicated AI Compute",
        10: "A Strategic Infrastructure Investment, Not a Cloud Pivot",
        15: "Execution Will Determine the Commercial Return",
    },
}

def append_linked_paragraph(parent, text, links):
    paragraph = html.Element("p")
    if not links:
        paragraph.text = text
    else:
        # Wrap only exact existing phrases; do not add unrelated or duplicate copy.
        cursor = 0
        for phrase, href in sorted(links, key=lambda item: text.find(item[0])):
            position = text.find(phrase, cursor)
            if position < 0:
                raise ValueError(f"Link phrase not found: {phrase}")
            if position > cursor:
                if len(paragraph):
                    paragraph[-1].tail = (paragraph[-1].tail or "") + text[cursor:position]
                else:
                    paragraph.text = (paragraph.text or "") + text[cursor:position]
            anchor = html.Element("a", href=href)
            anchor.text = phrase
            paragraph.append(anchor)
            cursor = position + len(phrase)
        tail = text[cursor:]
        if len(paragraph):
            paragraph[-1].tail = (paragraph[-1].tail or "") + tail
        else:
            paragraph.text = tail
    parent.append(paragraph)

def repair(slug, rows):
    path = ROOT / (slug + ".html")
    if not path.is_file():
        raise FileNotFoundError(path)
    doc = html.parse(str(path))
    sections = doc.xpath("//section[contains(concat(' ',normalize-space(@class),' '),' editorial-body ')]")
    if len(sections) != 1:
        raise ValueError(f"Expected one editorial-body section for {slug}, found {len(sections)}")
    section = sections[0]
    sources = list(section.xpath(".//aside[contains(concat(' ',normalize-space(@class),' '),' editorial-sources ')]"))
    # Preserve the original, validated source list byte-for-byte at the DOM level.
    for aside in sources:
        aside.getparent().remove(aside)
    wrappers = section.xpath(".//div[contains(concat(' ',normalize-space(@class),' '),' article-body ')]")
    target = wrappers[0] if len(wrappers) == 1 else section
    for child in list(target):
        target.remove(child)
    target.text = None

    for index, (text, links) in enumerate(rows):
        heading = HEADINGS[slug].get(index)
        if heading:
            h2 = html.Element("h2")
            h2.text = heading
            target.append(h2)
        append_linked_paragraph(target, text, links)

    for aside in sources:
        section.append(aside)

    # Count using the same paragraph-based convention as audit_article_lengths.py.
    paragraphs = section.xpath(".//p")
    count = 0
    for p in paragraphs:
        if p.xpath("ancestor-or-self::aside[contains(concat(' ',normalize-space(@class),' '),' editorial-sources ')]"):
            continue
        value = " ".join(" ".join(p.itertext()).split())
        low = value.lower()
        if not value or low == "sources" or low.startswith("related ttn coverage:"):
            continue
        if "Related context:" in value:
            value = value.split("Related context:", 1)[0].strip()
        if value:
            count += len(value.split())
    if not 700 <= count <= 900:
        raise ValueError(f"Corrected body is outside 700-900 words: {slug} = {count}")

    for node in doc.xpath("//script[translate(@type,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz')='application/ld+json']"):
        raw = node.text or ""
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            continue
        changed = False
        items = data if isinstance(data, list) else [data]
        for item in items:
            if isinstance(item, dict) and item.get("@type") in ("Article", "NewsArticle"):
                item["wordCount"] = count
                item["dateModified"] = REPAIR_DATE
                changed = True
        if changed:
            node.text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    for meta in doc.xpath("//meta[@property='article:modified_time']"):
        meta.set("content", REPAIR_DATE)

    # Confirm two valid contextual TTN links remain in the article body.
    internal = {
        href for href in section.xpath(".//p//a/@href")
        if re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*[.]html", href or "")
        and (ROOT / href).is_file()
    }
    if len(internal) < 2:
        raise ValueError(f"Fewer than two verified internal article links: {slug} ({sorted(internal)})")

    path.write_text(html.tostring(doc, encoding="unicode", method="html", doctype="<!DOCTYPE html>"), encoding="utf-8")
    print(f"REPAIRED {slug}: {count} body words; internal links={len(internal)}")

def repair_crypto_publication_time():
    slug = "bitcoin-ethereum-etf-outflows-november-2026"
    published = "2026-11-29T10:27:14-05:00"
    display = "Nov 29, 2026 · 10:27 AM EST"
    path = ROOT / (slug + ".html")
    if not path.is_file():
        raise FileNotFoundError(path)
    doc = html.parse(str(path))
    for node in doc.xpath("//p[contains(concat(' ',normalize-space(@class),' '),' editorial-meta ')]//time"):
        node.set("datetime", published)
        node.text = display
    for meta in doc.xpath("//meta[@property='article:published_time' or @property='article:modified_time']"):
        meta.set("content", published)
    for node in doc.xpath("//script[translate(@type,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz')='application/ld+json']"):
        try:
            data = json.loads(node.text or "{}")
        except json.JSONDecodeError:
            continue
        items = data if isinstance(data, list) else [data]
        changed = False
        for item in items:
            if isinstance(item, dict) and item.get("@type") in ("Article", "NewsArticle"):
                item["datePublished"] = published
                item["dateModified"] = published
                changed = True
        if changed:
            node.text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    path.write_text(html.tostring(doc, encoding="unicode", method="html", doctype="<!DOCTYPE html>"), encoding="utf-8")

    catalog_path = ROOT / "articles.js"
    catalog_text = catalog_path.read_text(encoding="utf-8")
    prefix = "const TTN_ARTICLES = "
    if not catalog_text.startswith(prefix):
        raise ValueError("Unexpected articles.js format")
    catalog = json.loads(catalog_text[len(prefix):].strip().removesuffix(";"))
    matches = [article for article in catalog if article.get("id") == slug]
    if len(matches) != 1:
        raise ValueError(f"Expected one catalog entry for {slug}, found {len(matches)}")
    matches[0]["date"] = published
    catalog_path.write_text(
        prefix + json.dumps(catalog, ensure_ascii=False, separators=(",", ":")) + ";\\n",
        encoding="utf-8"
    )
    print(f"REPAIRED {slug}: New York publication time {published}")

def main():
    for slug, rows in ARTICLES.items():
        repair(slug, rows)
    repair_crypto_publication_time()

if __name__ == "__main__":
    main()

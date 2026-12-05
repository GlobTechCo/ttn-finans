#!/usr/bin/env python3
"""Targeted, source-checked editorial repair for the December 5, 2026 import."""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json
from lxml import html
from audit_article_lengths import extract_article_text

ROOT = Path(__file__).resolve().parents[1]
DEKS = {
    "ai-cyberattacks-global-banks-financial-security-costs-2026":
        "AI-powered fraud is forcing banks to rethink security spending, operational resilience and the economics of digital finance.",
    "nvidia-delays-quarterly-filing-material-weaknesses-financial-controls-2026":
        "An SEC filing exposes governance weaknesses at Nvidia, raising questions about oversight, disclosure and export compliance.",
    "bitcoin-below-42000-quantum-security-fears-crypto-crash-december-2026":
        "Bitcoin's sharpest security-driven sell-off in years exposes vulnerabilities in investor confidence, institutional positioning and blockchain governance.",
}
REMOVE = {
  "ai-cyberattacks-global-banks-financial-security-costs-2026": [
    "The issue is becoming particularly important in Europe, where regulators are increasingly concerned ",
    "A December 5 report by Le Monde described how advances in artificial intelligence are changing the b",
    "One example illustrates the potential financial consequences.",
    "For financial institutions, the challenge is particularly difficult because payments and other trans",
    "AI-assisted fraud therefore creates a difficult commercial trade-off: banks must strengthen verifica",
    "This creates a complicated risk-management environment.",
    "A vulnerability in a smaller supplier can potentially provide an entry point into a much larger fina",
    "The problem is particularly relevant as banks increasingly outsource technology infrastructure and d",
    "Outsourcing can improve efficiency, but it also creates dependencies that must be monitored and mana",
    "Such incidents demonstrate that cybersecurity failures can affect financial resources directly rathe",
    "Banks are likely to face growing pressure to increase spending on technology protection, operational",
    "These expenditures are significant, but their economic value cannot be assessed exclusively through ",
    "The challenge for management is determining how much protection is sufficient and which investments ",
    "The result is a growing technology expenditure category that could become structurally important for",
    "However, recent warnings about advances in artificial intelligence and mathematical research have en",
    "Banks cannot simply replace their entire technology infrastructure overnight.",
    "It also creates risks for financial institutions with outdated systems, complicated technology struc",
    "Cybersecurity is therefore becoming an increasingly important component of banking economics."
  ],
  "nvidia-delays-quarterly-filing-material-weaknesses-financial-controls-2026": [
    "Nvidia's position at the centre of the artificial intelligence boom has made it one of the most infl",
    "However, a regulatory filing submitted on December 4 has introduced a different concern for investor",
    "Nvidia identified weaknesses involving senior management oversight and the communication of informat",
    "A company cannot produce fully dependable disclosures if relevant information about management relat",
    "This is a significant development because investors and other stakeholders use these assessments whe",
    "The company must demonstrate that the problems have been understood, that responsibility has been es",
    "It is also reviewing disclosures following recent congressional hearings.",
    "Export restrictions have become an increasingly important factor in the semiconductor industry's com",
    "Any uncertainty concerning export compliance can therefore create additional administrative costs, p",
    "The company is an important supplier to cloud operators, AI developers and technology businesses inv",
    "However, rapid growth does not eliminate the need for reliable financial reporting and effective man",
    "In fact, the larger a company becomes, the more important internal controls are to maintaining confi",
    "A company can dominate its industry technologically while still facing weaknesses in governance and ",
    "The immediate milestone is Nvidia's expected December 9 filing deadline.",
    "The independent board investigation and the review of Taiwan shipments will also remain important.",
    "A timely filing would resolve the immediate reporting delay, but it would not automatically resolve ",
    "Nvidia's long-term investment case continues to depend on AI demand, product execution and its compe",
    "However, this episode demonstrates that investors must evaluate more than revenue growth and semicon"
  ],
  "bitcoin-below-42000-quantum-security-fears-crypto-crash-december-2026": [
    "The market reaction has highlighted a problem that extends beyond short-term trading volatility. Cry",
    "These figures reflect different reporting snapshots of an exceptionally volatile trading session. To",
    "When investors use borrowed capital or derivatives to increase their exposure, relatively small pric",
    "The broader cryptocurrency market also experienced substantial losses, with investors reassessing th",
    "In particular, Shor's algorithm provides a theoretical method for breaking certain public-key crypto",
    "If the underlying mathematical protections were eventually compromised, attackers could potentially ",
    "The broader transition towards post-quantum cryptography is intended to address this problem by repl",
    "Traditional financial institutions can introduce security changes through central management structu",
    "If a future cryptographic upgrade requires users to transfer assets into new forms of protected stor",
    "The network's decentralised structure is one of its defining characteristics, but it also makes larg",
    "Coinbase chief executive Brian Armstrong has been reported as accelerating the company's post-quantu",
    "For these organisations, cryptocurrency custody involves more than storing digital assets. It requir",
    "The transition could become an important market for technology providers capable of helping exchange",
    "Previous market downturns have frequently been associated with leverage, liquidity problems, regulat",
    "Investors should pay attention to post-quantum development proposals, wallet migration strategies, e"
  ]
}
ARTICLE2_LEAD_OLD = "Nvidia's position at the centre of the artificial intelligence boom"
ARTICLE2_LEAD_NEW = (
    "Nvidia's delayed quarterly filing has exposed a governance problem at the centre of the AI boom: "
    "the company says weaknesses in internal controls mean earlier assessments of its financial-reporting "
    "safeguards should no longer be relied upon."
)
ARTICLE2_REDUNDANT_INTRO = "However, a regulatory filing submitted on December 4"
ARTICLE3_AP_OLD = "Associated Press separately reported that Bitcoin fell below $50,000"
ARTICLE3_AP_NEW = (
    "The Associated Press reported a separate afternoon snapshot of $48,260, down 8.1%, "
    "illustrating how rapidly prices moved during the session."
)

def norm(node):
    return " ".join(" ".join(node.itertext()).split())

def one_paragraph(body, prefix, slug):
    matches = [p for p in body.xpath(".//p") if norm(p).startswith(prefix)]
    if len(matches) != 1:
        raise RuntimeError(f"{slug}: expected one paragraph beginning {prefix!r}; found {len(matches)}")
    return matches[0]

def set_paragraph_text(node, value):
    node.text = value
    for child in list(node):
        node.remove(child)

def set_meta(doc, xpath, value, attribute="content"):
    nodes = doc.xpath(xpath)
    if not nodes:
        raise RuntimeError(f"Missing required metadata node: {xpath}")
    nodes[0].set(attribute, value)
    for extra in nodes[1:]:
        extra.getparent().remove(extra)

def main():
    modified = datetime.now(ZoneInfo("America/New_York")).isoformat(timespec="seconds")
    catalog_path = ROOT / "articles.js"
    catalog_source = catalog_path.read_text(encoding="utf-8")
    separator = catalog_source.index("=")
    catalog_prefix = catalog_source[:separator + 1]
    catalog = json.loads(catalog_source[separator + 1:].strip().removesuffix(";"))
    by_id = {item["id"]: item for item in catalog}

    for slug, deck in DEKS.items():
        if slug not in by_id:
            raise RuntimeError(f"Missing article in articles.js: {slug}")
        if not 15 <= len(deck.split()) <= 18:
            raise RuntimeError(f"{slug}: deck is outside 15-18 words")
        path = ROOT / f"{slug}.html"
        if not path.is_file():
            raise RuntimeError(f"Missing imported article page: {path.name}")
        doc = html.fromstring(path.read_bytes())
        sections = doc.xpath("//*[contains(concat(' ',normalize-space(@class),' '),' editorial-body ')]")
        if len(sections) != 1:
            raise RuntimeError(f"{slug}: expected one editorial-body section")
        body_nodes = sections[0].xpath(".//*[contains(concat(' ',normalize-space(@class),' '),' article-body ')]")
        if len(body_nodes) != 1:
            raise RuntimeError(f"{slug}: expected one article-body wrapper")
        body = body_nodes[0]

        if slug == "nvidia-delays-quarterly-filing-material-weaknesses-financial-controls-2026":
            lead = one_paragraph(body, ARTICLE2_LEAD_OLD, slug)
            set_paragraph_text(lead, ARTICLE2_LEAD_NEW)
            redundant = one_paragraph(body, ARTICLE2_REDUNDANT_INTRO, slug)
            redundant.getparent().remove(redundant)

        if slug == "bitcoin-below-42000-quantum-security-fears-crypto-crash-december-2026":
            ap_paragraph = one_paragraph(body, ARTICLE3_AP_OLD, slug)
            set_paragraph_text(ap_paragraph, ARTICLE3_AP_NEW)

        for prefix in REMOVE[slug]:
            paragraph = one_paragraph(body, prefix, slug)
            paragraph.getparent().remove(paragraph)

        dek_nodes = doc.xpath("//p[contains(concat(' ',normalize-space(@class),' '),' article-dek ')]")
        if len(dek_nodes) != 1:
            raise RuntimeError(f"{slug}: expected exactly one article deck")
        set_paragraph_text(dek_nodes[0], deck)

        rendered = html.tostring(doc, encoding="utf-8", method="html", doctype="<!DOCTYPE html>")
        paragraphs, checked_doc = extract_article_text(rendered, slug)
        words = sum(len(p.split()) for p in paragraphs)
        if not 700 <= words <= 900:
            raise RuntimeError(f"{slug}: repaired article is {words} words, outside 700-900")

        set_meta(checked_doc, '//meta[@name="description"]', deck)
        set_meta(checked_doc, '//meta[@property="og:description"]', deck)
        set_meta(checked_doc, '//meta[@name="twitter:description"]', deck)
        modified_nodes = checked_doc.xpath('//meta[@property="article:modified_time"]')
        if not modified_nodes:
            head = checked_doc.xpath("//head")
            if len(head) != 1:
                raise RuntimeError(f"{slug}: missing document head")
            node = html.Element("meta", **{"property": "article:modified_time", "content": modified})
            head[0].append(node)
        else:
            for node in modified_nodes:
                node.set("content", modified)

        schema_found = False
        for node in checked_doc.xpath('//script[@type="application/ld+json"]'):
            try:
                schema = json.loads(node.text or "{}")
            except (TypeError, ValueError):
                continue
            values = schema if isinstance(schema, list) else [schema]
            for item in values:
                if isinstance(item, dict) and item.get("@type") in {"NewsArticle", "Article"}:
                    item["wordCount"] = words
                    item["dateModified"] = modified
                    item["description"] = deck
                    schema_found = True
            if schema_found:
                node.text = json.dumps(schema, ensure_ascii=False)
        if not schema_found:
            raise RuntimeError(f"{slug}: missing valid NewsArticle JSON-LD")

        # Keep the canonical article catalogue, archive cards and search data in sync.
        by_id[slug]["dek"] = deck
        by_id[slug]["body"] = [
            html.tostring(child, encoding="unicode", method="html")
            for child in body if isinstance(child.tag, str)
        ]
        by_id[slug]["wordCount"] = words
        path.write_bytes(html.tostring(checked_doc, encoding="utf-8", method="html", doctype="<!DOCTYPE html>"))
        print(f"PASS {slug}: {words} words; deck {len(deck.split())} words; dateModified {modified}")

    catalog_path.write_text(
        catalog_prefix + " " + json.dumps(catalog, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8",
    )
    print("PASS: three December 5 articles repaired; approved covers, titles and slugs preserved.")

if __name__ == "__main__":
    main()

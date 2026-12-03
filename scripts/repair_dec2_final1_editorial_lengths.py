#!/usr/bin/env python3
"""Reviewed editorial trim for the December 2 FINAL (1) publication import."""
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from lxml import html

ROOT = Path(__file__).resolve().parents[1]
MODIFIED = datetime.now(ZoneInfo("America/New_York")).isoformat(timespec="seconds")

TRIMS = {
    "us-dollar-21-month-high-fed-rate-expectations-december-2026": {
        "dek": "Higher Treasury yields and resilient US data are keeping the dollar near a 21-month high.",
        "drop": [
            "That distinction matters for equity investors.",
            "Investors are now weighing whether stronger data will keep interest rates higher for longer",
            "The yen remains particularly exposed because the gap between Japanese and US interest rates",
        ],
    },
    "amazon-ergo-ai-model-trainium3sr-aws-chip-strategy": {
        "dek": "Amazon is pairing open-weight AI models with custom chips to strengthen AWS economics and compete for enterprise workloads.",
        "drop": [
            "The headline speed figure should be treated carefully.",
            "Amazon also cited an internal software-engineering benchmark",
            "The same caution applies to comparisons with Nvidia-based systems",
        ],
    },
    "xrp-ledger-lending-protocol-delay-security-review-december-2026": {
        "dek": "XRP Ledger developers delayed native lending after a final security review identified issues requiring resolution before launch.",
        "drop": [
            "The protocol's design therefore combines on-chain infrastructure with off-chain financial relationships.",
            "Formal verification uses mathematical methods to test whether software satisfies specified properties.",
            "For a lending protocol, the consequences of a defect can be serious.",
            "Several projects have been exploring credit and liquidity products connected to XRPL.",
            "The delay could affect those plans by pushing back the availability of a standardized native lending framework.",
        ],
    },
}

def body_words(section):
    total = 0
    for p in section.xpath(".//p"):
        if p.xpath("ancestor::aside[contains(concat(' ',normalize-space(@class),' '),' editorial-sources ')]"):
            continue
        value = " ".join(" ".join(p.itertext()).split())
        if value and value.lower() != "sources" and not value.lower().startswith("related ttn coverage:"):
            if "Related context:" in value:
                value = value.split("Related context:", 1)[0].strip()
            total += len(value.split())
    return total

def update_schema(doc, slug, words):
    found = False
    for node in doc.xpath("//script[translate(@type,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz')='application/ld+json']"):
        try:
            data = json.loads(node.text or "{}")
        except (TypeError, ValueError):
            continue
        for item in (data if isinstance(data, list) else [data]):
            if isinstance(item, dict) and item.get("@type") in ("Article", "NewsArticle"):
                item["wordCount"] = words
                item["dateModified"] = MODIFIED
                found = True
        if found:
            node.text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    if not found:
        raise ValueError(f"Missing Article/NewsArticle JSON-LD: {slug}")
    for node in doc.xpath("//meta[@property='article:modified_time']"):
        node.set("content", MODIFIED)

def repair(slug, spec):
    path = ROOT / f"{slug}.html"
    if not path.is_file():
        raise FileNotFoundError(path)
    doc = html.parse(str(path))
    sections = doc.xpath("//*[contains(concat(' ',normalize-space(@class),' '),' editorial-body ')]")
    if len(sections) != 1:
        raise ValueError(f"Expected one editorial-body in {slug}; found {len(sections)}")
    section = sections[0]
    for prefix in spec["drop"]:
        matches = [p for p in section.xpath(".//p") if " ".join(" ".join(p.itertext()).split()).startswith(prefix)]
        if len(matches) == 1:
            matches[0].getparent().remove(matches[0])
        elif len(matches) > 1:
            raise ValueError(f"Ambiguous paragraph trim in {slug}: {prefix}")
        # If no match, permit an idempotent rerun only if the page is already within range.
    for node in doc.xpath("//p[contains(concat(' ',normalize-space(@class),' '),' article-dek ')]"):
        node.text = spec["dek"]
        for child in list(node):
            node.remove(child)
    words = body_words(section)
    if not 700 <= words <= 900:
        raise ValueError(f"Trimmed article outside 700-900 words: {slug} = {words}")
    update_schema(doc, slug, words)
    path.write_text(html.tostring(doc, encoding="unicode", method="html", doctype="<!DOCTYPE html>"), encoding="utf-8")
    print(f"REPAIRED {slug}: {words} words; deck={len(spec['dek'].split())} words")

def main():
    for slug, spec in TRIMS.items():
        repair(slug, spec)

if __name__ == "__main__":
    main()

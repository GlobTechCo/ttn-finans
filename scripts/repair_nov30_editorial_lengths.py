#!/usr/bin/env python3
"""Apply narrow, reviewed word-count trims to the Nov. 30 import.

Only two redundant sentence groups are removed. The supplied ZIP and source
article files remain untouched; the live HTML body and its wordCount metadata
are brought within the site's existing 700-900 word rule.
"""
import json
import re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from lxml import html

ROOT = Path(__file__).resolve().parents[1]
MODIFIED = datetime.now(ZoneInfo("America/New_York")).isoformat(timespec="seconds")

TRIMS = {
    "gigabyte-traces-nvidia-ai-servers-china-malaysian-shipment-2026": (
        "The commercial risk is not limited to legal penalties. "
        "A supplier associated with a high-profile diversion case may face greater scrutiny from banks, insurers, "
        "institutional customers and cloud operators, even before regulators reach a conclusion. "
    ),
    "kucoin-delists-monero-privacy-coins-trading-venue-2026": (
        "For the broader crypto market, the episode highlights a growing divide between transparent assets that fit "
        "more easily into regulated exchange infrastructure and privacy-focused networks whose design complicates monitoring. "
        "That does not settle the debate over whether financial privacy should be treated as a legitimate user protection "
        "or a compliance risk. "
    ),
}

def replace_in_text_nodes(node, needle):
    for element in node.iter():
        if element.text and needle in element.text:
            element.text = element.text.replace(needle, "", 1)
            return True
        if element.tail and needle in element.tail:
            element.tail = element.tail.replace(needle, "", 1)
            return True
    return False

def count_body_words(section):
    count = 0
    for paragraph in section.xpath(".//p"):
        if paragraph.xpath(
            "ancestor-or-self::aside[contains(concat(' ',normalize-space(@class),' '),' editorial-sources ')]"
        ):
            continue
        value = " ".join(" ".join(paragraph.itertext()).split())
        low = value.lower()
        if not value or low == "sources" or low.startswith("related ttn coverage:"):
            continue
        if "Related context:" in value:
            value = value.split("Related context:", 1)[0].strip()
        if value:
            count += len(value.split())
    return count

def update_schema(doc, slug, word_count):
    found = False
    for node in doc.xpath(
        "//script[translate(@type,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz')='application/ld+json']"
    ):
        try:
            data = json.loads(node.text or "{}")
        except (TypeError, ValueError):
            continue
        items = data if isinstance(data, list) else [data]
        changed = False
        for item in items:
            if isinstance(item, dict) and item.get("@type") in ("Article", "NewsArticle"):
                item["wordCount"] = word_count
                item["dateModified"] = MODIFIED
                changed = True
                found = True
        if changed:
            node.text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    if not found:
        raise ValueError(f"Missing valid Article/NewsArticle JSON-LD: {slug}")
    for meta in doc.xpath("//meta[@property='article:modified_time']"):
        meta.set("content", MODIFIED)

def repair(slug, trim):
    path = ROOT / f"{slug}.html"
    if not path.is_file():
        raise FileNotFoundError(path)
    doc = html.parse(str(path))
    sections = doc.xpath(
        "//*[contains(concat(' ',normalize-space(@class),' '),' editorial-body ')]"
    )
    if len(sections) != 1:
        raise ValueError(f"Expected one editorial-body section for {slug}, found {len(sections)}")
    section = sections[0]

    matched = []
    for paragraph in section.xpath(".//p"):
        text = " ".join(" ".join(paragraph.itertext()).split())
        if text.startswith(trim.split(". ", 1)[0] + "."):
            matched.append(paragraph)

    if len(matched) == 1:
        if not replace_in_text_nodes(matched[0], trim):
            raise ValueError(f"Could not apply exact reviewed trim in {slug}")
    elif len(matched) > 1:
        raise ValueError(f"Ambiguous paragraph match in {slug}")
    else:
        # Idempotent reruns are allowed only if the prior correction is present.
        current = count_body_words(section)
        if current > 900:
            raise ValueError(f"Expected paragraph to trim was not found in {slug}; body remains {current} words")

    word_count = count_body_words(section)
    if not 700 <= word_count <= 900:
        raise ValueError(f"Corrected body outside 700-900 words: {slug} = {word_count}")

    # The trim is deliberately confined to prose text; keep all anchors and check
    # that at least two contextual links to existing TTN articles remain.
    internal = {
        href for href in section.xpath(".//p//a/@href")
        if re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*[.]html", href or "")
        and (ROOT / href).is_file()
    }
    if len(internal) < 2:
        raise ValueError(f"Fewer than two verified contextual TTN links in {slug}: {sorted(internal)}")

    update_schema(doc, slug, word_count)
    path.write_text(
        html.tostring(doc, encoding="unicode", method="html", doctype="<!DOCTYPE html>"),
        encoding="utf-8",
    )
    print(f"REPAIRED {slug}: {word_count} words; {len(internal)} verified internal links; dateModified={MODIFIED}")

def main():
    for slug, trim in TRIMS.items():
        repair(slug, trim)

if __name__ == "__main__":
    main()

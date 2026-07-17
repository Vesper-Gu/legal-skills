#!/usr/bin/env python3
"""Verify Markdown excerpt paragraphs as continuous text in page-delimited evidence."""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

PAGE_RE = re.compile(r"^=== PDF_PAGE (\d+) ===$", re.MULTILINE)
META_RE = re.compile(r"<!--\s*(.*?)\s*-->", re.DOTALL)
SOURCE_PAGE_RE = re.compile(r"(?:^|;)\s*pdf_page\s*=\s*(\d+)")
TRAILING_LOCATOR_RE = re.compile(r"\s*P\d+(?:[-–—]\d+)?\s*$", re.IGNORECASE)


def normalize(value: str) -> str:
    value = html.unescape(value)
    value = value.replace("\u00ad", "").replace("\u200b", "")
    value = re.sub(r"(?<=\w)-\s*\n\s*(?=\w)", "", value)
    value = re.sub(r"\s+", "", value)
    return value


def clean_markdown(value: str) -> str:
    value = re.sub(r"`{1,3}", "", value)
    value = re.sub(r"\*\*|__|(?<!\*)\*(?!\*)|(?<!_)_(?!_)", "", value)
    value = re.sub(r"^\s{0,3}#{1,6}\s*", "", value)
    value = re.sub(r"^\s*>\s?", "", value)
    value = re.sub(r"^\s*[-+*]\s+", "", value)
    value = TRAILING_LOCATOR_RE.sub("", value)
    return value.strip()


def split_pages(text: str) -> dict[int, str]:
    matches = list(PAGE_RE.finditer(text))
    if not matches:
        raise ValueError("Source text has no '=== PDF_PAGE n ===' delimiters")
    pages: dict[int, str] = {}
    for index, match in enumerate(matches):
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        pages[int(match.group(1))] = text[start:end]
    return pages


def excerpt_blocks(markdown: str) -> list[dict[str, object]]:
    matches = list(META_RE.finditer(markdown))
    blocks: list[dict[str, object]] = []
    for index, match in enumerate(matches):
        meta = match.group(1)
        page_match = SOURCE_PAGE_RE.search(meta)
        if not page_match:
            continue
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(markdown)
        body = markdown[start:end].strip()
        paragraphs = [part.strip() for part in re.split(r"\n\s*\n", body) if part.strip()]
        blocks.append(
            {
                "metadata": meta,
                "page": int(page_match.group(1)),
                "paragraphs": paragraphs,
            }
        )
    return blocks


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("source_text", type=Path)
    parser.add_argument("excerpt_md", type=Path)
    parser.add_argument("--json", dest="json_path", type=Path)
    parser.add_argument(
        "--min-chars",
        type=int,
        default=2,
        help="Ignore cleaned structural paragraphs shorter than this length",
    )
    args = parser.parse_args()

    pages = split_pages(args.source_text.read_text(encoding="utf-8"))
    blocks = excerpt_blocks(args.excerpt_md.read_text(encoding="utf-8"))
    if not blocks:
        print("No excerpt blocks with pdf_page metadata found", file=sys.stderr)
        return 2

    results = []
    failed = 0
    checked = 0
    for block_number, block in enumerate(blocks, start=1):
        page = int(block["page"])
        source = pages.get(page)
        for paragraph_number, raw in enumerate(block["paragraphs"], start=1):
            cleaned = clean_markdown(str(raw))
            candidate = normalize(cleaned)
            if len(candidate) < args.min_chars or cleaned.startswith("【") and cleaned.endswith("】"):
                continue
            checked += 1
            matched = source is not None and candidate in normalize(source)
            if not matched:
                failed += 1
            results.append(
                {
                    "block": block_number,
                    "paragraph": paragraph_number,
                    "pdf_page": page,
                    "matched": matched,
                    "text_preview": cleaned[:120],
                }
            )

    report = {"checked": checked, "passed": checked - failed, "failed": failed, "results": results}
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.json_path:
        args.json_path.parent.mkdir(parents=True, exist_ok=True)
        args.json_path.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 1 if failed else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, UnicodeError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(2)

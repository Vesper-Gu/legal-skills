#!/usr/bin/env python3
"""Extract a PDF page by page with stable page delimiters using pdftotext."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def page_count(pdf: Path) -> int:
    pdfinfo = shutil.which("pdfinfo")
    if not pdfinfo:
        raise RuntimeError("pdfinfo is required but was not found on PATH")
    result = subprocess.run(
        [pdfinfo, str(pdf)], check=True, capture_output=True, text=True
    )
    for line in result.stdout.splitlines():
        if line.startswith("Pages:"):
            return int(line.split(":", 1)[1].strip())
    raise RuntimeError("Could not determine PDF page count")


def extract_page(pdf: Path, page: int, layout: bool) -> str:
    pdftotext = shutil.which("pdftotext")
    if not pdftotext:
        raise RuntimeError("pdftotext is required but was not found on PATH")
    command = [pdftotext, "-f", str(page), "-l", str(page)]
    if layout:
        command.append("-layout")
    command.extend([str(pdf), "-"])
    result = subprocess.run(command, check=True, capture_output=True)
    return result.stdout.decode("utf-8", errors="replace").replace("\x0c", "")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("pdf", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--first", type=int, default=1)
    parser.add_argument("--last", type=int)
    parser.add_argument("--layout", action="store_true")
    args = parser.parse_args()

    pdf = args.pdf.expanduser().resolve()
    if not pdf.is_file():
        parser.error(f"PDF not found: {pdf}")

    total = page_count(pdf)
    first = args.first
    last = args.last or total
    if first < 1 or last < first or last > total:
        parser.error(f"Invalid page range {first}-{last}; PDF has {total} pages")

    chunks = []
    for page in range(first, last + 1):
        chunks.append(f"\n=== PDF_PAGE {page} ===\n")
        chunks.append(extract_page(pdf, page, args.layout).rstrip() + "\n")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("".join(chunks).lstrip(), encoding="utf-8")
    print(f"Extracted PDF pages {first}-{last} of {total} to {args.output}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as exc:
        detail = exc.stderr
        if isinstance(detail, bytes):
            detail = detail.decode("utf-8", errors="replace")
        print(detail or exc, file=sys.stderr)
        raise SystemExit(1)
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1)

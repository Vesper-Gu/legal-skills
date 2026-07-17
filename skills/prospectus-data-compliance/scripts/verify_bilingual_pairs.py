#!/usr/bin/env python3
"""Validate Chinese-English prospectus excerpt pairing manifests."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


CHAPTERS = {"RISK_FACTORS", "BUSINESS", "REGULATIONS"}
SOURCE_STATUSES = {"PRESENT", "ABSENT", "UNRESOLVED"}
EXCERPT_STATUSES = {"INCLUDED", "EXCLUDED", "MISSING", "NOT_APPLICABLE"}
META_RE = re.compile(r"<!--\s*(.*?)\s*-->", re.DOTALL)
ID_RE = re.compile(r"(?:^|;)\s*id\s*=\s*([^;]+)")


def resolve_path(manifest_path: Path, value: str) -> Path:
    path = Path(value).expanduser()
    return path if path.is_absolute() else (manifest_path.parent / path).resolve()


def require_text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def require_pages(value: Any) -> bool:
    return isinstance(value, list) and bool(value) and all(
        isinstance(item, (int, str)) and str(item).strip() for item in value
    )


def markdown_ids(path: Path) -> set[str]:
    text = path.read_text(encoding="utf-8")
    ids: list[str] = []
    for comment in META_RE.findall(text):
        match = ID_RE.search(comment)
        if match:
            ids.append(match.group(1).strip())
    if len(ids) != len(set(ids)):
        raise ValueError(f"duplicate metadata id in {path}")
    return set(ids)


def validate_side(
    pair_id: str,
    language: str,
    side: Any,
    manifest_path: Path,
    check_files: bool,
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    reviews: list[str] = []
    label = f"{pair_id}.{language}"
    if not isinstance(side, dict):
        return [f"{label}: side must be an object"], reviews

    source_status = side.get("source_status")
    excerpt_status = side.get("excerpt_status")
    if source_status not in SOURCE_STATUSES:
        errors.append(f"{label}: invalid source_status {source_status!r}")
    if excerpt_status not in EXCERPT_STATUSES:
        errors.append(f"{label}: invalid excerpt_status {excerpt_status!r}")

    if source_status == "PRESENT":
        for field in ("source_file", "heading"):
            if not require_text(side.get(field)):
                errors.append(f"{label}: PRESENT source requires {field}")
        for field in ("pdf_pages", "printed_pages"):
            if not require_pages(side.get(field)):
                errors.append(f"{label}: PRESENT source requires non-empty {field}")
        source_file = side.get("source_file")
        if check_files and require_text(source_file):
            resolved = resolve_path(manifest_path, source_file)
            if not resolved.is_file():
                errors.append(f"{label}: source file not found: {resolved}")
        if excerpt_status in {"MISSING", "NOT_APPLICABLE"}:
            errors.append(
                f"{label}: source is PRESENT but excerpt_status is {excerpt_status}"
            )
        if excerpt_status == "INCLUDED":
            excerpt_ids = side.get("excerpt_ids")
            if not isinstance(excerpt_ids, list) or not excerpt_ids or not all(
                require_text(value) for value in excerpt_ids
            ):
                errors.append(f"{label}: INCLUDED excerpt requires non-empty excerpt_ids")
            for field in ("source_chapter", "destination_chapter"):
                if side.get(field) not in CHAPTERS:
                    errors.append(f"{label}: INCLUDED excerpt requires valid {field}")

    if source_status == "ABSENT":
        if excerpt_status != "NOT_APPLICABLE":
            errors.append(f"{label}: ABSENT source must be NOT_APPLICABLE")
        if not require_text(side.get("absence_check")):
            reviews.append(f"{label}: ABSENT source lacks visual/search absence_check")

    if source_status == "UNRESOLVED":
        reviews.append(f"{label}: source counterpart is UNRESOLVED")

    source_chapter = side.get("source_chapter")
    destination_chapter = side.get("destination_chapter")
    if source_chapter is not None and source_chapter not in CHAPTERS:
        errors.append(f"{label}: invalid source_chapter {source_chapter!r}")
    if destination_chapter is not None and destination_chapter not in CHAPTERS:
        errors.append(f"{label}: invalid destination_chapter {destination_chapter!r}")
    if source_chapter and destination_chapter and source_chapter != destination_chapter:
        errors.append(
            f"{label}: source chapter {source_chapter} != destination chapter "
            f"{destination_chapter}"
        )
    return errors, reviews


def validate(
    manifest: Any,
    manifest_path: Path,
    check_files: bool,
    cn_md: Path | None,
    en_md: Path | None,
) -> dict[str, Any]:
    errors: list[str] = []
    reviews: list[str] = []
    if not isinstance(manifest, dict):
        return {"status": "FAIL", "errors": ["manifest must be a JSON object"]}

    for field in ("issuer", "version_id"):
        if not require_text(manifest.get(field)):
            errors.append(f"manifest requires {field}")

    pairs = manifest.get("pairs")
    if not isinstance(pairs, list) or not pairs:
        errors.append("manifest requires a non-empty pairs array")
        pairs = []

    seen: set[str] = set()
    included_cn = 0
    included_en = 0
    paired = 0
    asymmetric = 0
    paired_ids: dict[str, set[str]] = {"cn": set(), "en": set()}
    for index, pair in enumerate(pairs, start=1):
        if not isinstance(pair, dict):
            errors.append(f"pair #{index}: must be an object")
            continue
        pair_id = pair.get("pair_id")
        if not require_text(pair_id):
            pair_id = f"pair#{index}"
            errors.append(f"{pair_id}: missing pair_id")
        elif pair_id in seen:
            errors.append(f"{pair_id}: duplicate pair_id")
        else:
            seen.add(pair_id)

        chapter = pair.get("chapter")
        if chapter not in CHAPTERS:
            errors.append(f"{pair_id}: invalid chapter {chapter!r}")
        criteria = pair.get("criterion")
        if not isinstance(criteria, list) or not criteria or not all(
            require_text(item) for item in criteria
        ):
            errors.append(f"{pair_id}: criterion must be a non-empty string array")

        cn = pair.get("cn")
        en = pair.get("en")
        side_errors, side_reviews = validate_side(
            pair_id, "cn", cn, manifest_path, check_files
        )
        errors.extend(side_errors)
        reviews.extend(side_reviews)
        side_errors, side_reviews = validate_side(
            pair_id, "en", en, manifest_path, check_files
        )
        errors.extend(side_errors)
        reviews.extend(side_reviews)

        if not isinstance(cn, dict) or not isinstance(en, dict):
            continue
        cn_included = cn.get("excerpt_status") == "INCLUDED"
        en_included = en.get("excerpt_status") == "INCLUDED"
        for language, side in (("cn", cn), ("en", en)):
            if side.get("excerpt_status") == "INCLUDED":
                for excerpt_id in side.get("excerpt_ids", []):
                    if excerpt_id in paired_ids[language]:
                        errors.append(f"{pair_id}.{language}: duplicate excerpt_id {excerpt_id}")
                    paired_ids[language].add(excerpt_id)
        included_cn += int(cn_included)
        included_en += int(en_included)
        if not cn_included and not en_included:
            errors.append(f"{pair_id}: pair manifest item includes neither language")

        cn_present = cn.get("source_status") == "PRESENT"
        en_present = en.get("source_status") == "PRESENT"
        if cn_present and en_present:
            if not (cn_included and en_included):
                errors.append(
                    f"{pair_id}: both sources are PRESENT but both excerpts are not INCLUDED"
                )
            else:
                paired += 1
        elif cn_present != en_present:
            asymmetric += 1
            if "UNRESOLVED" not in {cn.get("source_status"), en.get("source_status")}:
                reviews.append(f"{pair_id}: visually confirmed source asymmetry requires review")

    coverage_checked = cn_md is not None and en_md is not None
    if (cn_md is None) != (en_md is None):
        errors.append("provide both --cn-md and --en-md for coverage validation")
    elif not coverage_checked:
        reviews.append("pair manifest was not cross-checked against CN and EN Markdown IDs")
    else:
        for language, md_path in (("cn", cn_md), ("en", en_md)):
            try:
                source_ids = markdown_ids(md_path)
            except (OSError, UnicodeError, ValueError) as exc:
                errors.append(f"{language} Markdown ID check failed: {exc}")
                continue
            missing_from_manifest = sorted(source_ids - paired_ids[language])
            absent_from_markdown = sorted(paired_ids[language] - source_ids)
            if missing_from_manifest:
                errors.append(
                    f"{language} Markdown IDs missing from pair manifest: {missing_from_manifest}"
                )
            if absent_from_markdown:
                errors.append(
                    f"{language} pair IDs absent from Markdown: {absent_from_markdown}"
                )

    status = "FAIL" if errors else "REVIEW" if reviews else "PASS"
    return {
        "status": status,
        "issuer": manifest.get("issuer"),
        "version_id": manifest.get("version_id"),
        "pair_count": len(pairs),
        "included_cn": included_cn,
        "included_en": included_en,
        "paired": paired,
        "asymmetric": asymmetric,
        "coverage_checked": coverage_checked,
        "errors": errors,
        "reviews": reviews,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--cn-md", type=Path)
    parser.add_argument("--en-md", type=Path)
    parser.add_argument("--json", dest="json_path", type=Path)
    parser.add_argument(
        "--skip-file-check",
        action="store_true",
        help="Validate schema and pairing without requiring source paths to exist",
    )
    args = parser.parse_args()
    manifest_path = args.manifest.expanduser().resolve()
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        cn_md = args.cn_md.expanduser().resolve() if args.cn_md else None
        en_md = args.en_md.expanduser().resolve() if args.en_md else None
        report = validate(
            manifest, manifest_path, not args.skip_file_check, cn_md, en_md
        )
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2

    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.json_path:
        args.json_path.parent.mkdir(parents=True, exist_ok=True)
        args.json_path.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

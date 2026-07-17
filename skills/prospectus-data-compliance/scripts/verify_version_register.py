#!/usr/bin/env python3
"""Validate prospectus source identity, hashes, and CN-EN version pairing."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any


LANGUAGES = {"CN", "EN"}
LATEST_CLAIMS = {"OFFICIAL_LATEST", "LATEST_SUPPLIED", "NOT_CLAIMED"}


def require_text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def resolve(base: Path, value: str) -> Path:
    path = Path(value).expanduser()
    return path if path.is_absolute() else (base / path).resolve()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate(register: Any, register_path: Path) -> dict[str, Any]:
    errors: list[str] = []
    reviews: list[str] = []
    if not isinstance(register, dict):
        return {"status": "FAIL", "errors": ["register must be a JSON object"]}
    versions = register.get("versions")
    if not isinstance(versions, list) or not versions:
        return {"status": "FAIL", "errors": ["versions must be a non-empty array"]}

    by_id: dict[str, dict[str, Any]] = {}
    for index, item in enumerate(versions, start=1):
        label = f"version #{index}"
        if not isinstance(item, dict):
            errors.append(f"{label}: must be an object")
            continue
        version_id = item.get("version_id")
        if not require_text(version_id):
            errors.append(f"{label}: missing version_id")
            continue
        label = version_id
        if version_id in by_id:
            errors.append(f"{label}: duplicate version_id")
        by_id[version_id] = item

        for field in (
            "issuer",
            "document_type",
            "title_page_date",
            "filing_date",
            "filing_source",
            "source_file",
            "sha256",
            "paired_version_id",
        ):
            if not require_text(item.get(field)):
                errors.append(f"{label}: missing {field}")
        if item.get("language") not in LANGUAGES:
            errors.append(f"{label}: language must be CN or EN")
        latest_claim = item.get("latest_claim")
        if latest_claim not in LATEST_CLAIMS:
            errors.append(f"{label}: invalid latest_claim {latest_claim!r}")
        if latest_claim == "OFFICIAL_LATEST":
            if item.get("official_history_checked") is not True:
                errors.append(f"{label}: OFFICIAL_LATEST requires official_history_checked=true")
            source = str(item.get("filing_source", ""))
            if not re.match(r"https?://", source, flags=re.IGNORECASE):
                errors.append(f"{label}: OFFICIAL_LATEST requires an official filing URL")

        source_value = item.get("source_file")
        expected_hash = item.get("sha256")
        if require_text(expected_hash) and not re.fullmatch(r"[0-9a-fA-F]{64}", expected_hash):
            errors.append(f"{label}: invalid SHA-256")
        if require_text(source_value):
            source_path = resolve(register_path.parent, source_value)
            if not source_path.is_file():
                errors.append(f"{label}: source file not found: {source_path}")
            elif require_text(expected_hash) and sha256(source_path) != expected_hash.lower():
                errors.append(f"{label}: SHA-256 does not match source file")

    checked_pairs: set[tuple[str, str]] = set()
    pair_count = 0
    for version_id, item in by_id.items():
        paired_id = item.get("paired_version_id")
        if not require_text(paired_id):
            continue
        other = by_id.get(paired_id)
        if other is None:
            errors.append(f"{version_id}: paired_version_id not found: {paired_id}")
            continue
        key = tuple(sorted((version_id, paired_id)))
        if key in checked_pairs:
            continue
        checked_pairs.add(key)
        pair_count += 1
        if other.get("paired_version_id") != version_id:
            errors.append(f"{version_id}/{paired_id}: pairing is not reciprocal")
        if {item.get("language"), other.get("language")} != LANGUAGES:
            errors.append(f"{version_id}/{paired_id}: pair must contain one CN and one EN source")
        for field in ("issuer", "document_type", "title_page_date", "filing_date"):
            if item.get(field) != other.get(field):
                errors.append(
                    f"{version_id}/{paired_id}: mismatched {field}: "
                    f"{item.get(field)!r} != {other.get(field)!r}"
                )
        if item.get("latest_claim") != other.get("latest_claim"):
            reviews.append(f"{version_id}/{paired_id}: latest_claim differs across languages")

    status = "FAIL" if errors else "REVIEW" if reviews else "PASS"
    return {
        "status": status,
        "version_count": len(by_id),
        "pair_count": pair_count,
        "version_ids": sorted(by_id),
        "pairs": [list(pair) for pair in sorted(checked_pairs)],
        "errors": errors,
        "reviews": reviews,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("register", type=Path)
    parser.add_argument("--json", dest="json_path", type=Path)
    args = parser.parse_args()
    register_path = args.register.expanduser().resolve()
    try:
        register = json.loads(register_path.read_text(encoding="utf-8"))
        report = validate(register, register_path)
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

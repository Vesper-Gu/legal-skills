#!/usr/bin/env python3
"""Validate a consolidated prospectus-excerpt Word delivery manifest."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET


W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W = f"{{{W_NS}}}"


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


def normalize_text(value: str) -> str:
    return re.sub(r"\s+", "", value)


def read_docx(path: Path) -> tuple[str, int, int, int, bool, list[str | None]]:
    with zipfile.ZipFile(path) as archive:
        root = ET.fromstring(archive.read("word/document.xml"))
        try:
            settings = ET.fromstring(archive.read("word/settings.xml"))
            track_revisions = settings.find(f".//{W}trackRevisions") is not None
        except KeyError:
            track_revisions = False

    visible: list[str] = []

    def visit(node: ET.Element, deleted: bool = False) -> None:
        now_deleted = deleted or node.tag == W + "del"
        if node.tag == W + "t" and not now_deleted and node.text:
            visible.append(node.text)
        elif node.tag in {W + "p", W + "tr", W + "tc"} and visible:
            visible.append("\n")
        for child in node:
            visit(child, now_deleted)

    visit(root)
    insertions = len(root.findall(f".//{W}ins"))
    deletions = len(root.findall(f".//{W}del"))
    tables = len(root.findall(f".//{W}tbl"))
    insertion_run_colors: list[str | None] = []
    for insertion in root.findall(f".//{W}ins"):
        for run in insertion.findall(f".//{W}r"):
            if not any(node.text for node in run.findall(f".//{W}t")):
                continue
            color = run.find(f"./{W}rPr/{W}color")
            insertion_run_colors.append(
                color.get(W + "val").upper()
                if color is not None and color.get(W + "val")
                else None
            )
    return (
        "".join(visible),
        insertions,
        deletions,
        tables,
        track_revisions,
        insertion_run_colors,
    )


def check_file_hash(
    label: str,
    base: Path,
    item: dict[str, Any],
    path_field: str,
    hash_field: str,
    errors: list[str],
) -> Path | None:
    path_value = item.get(path_field)
    hash_value = item.get(hash_field)
    if not require_text(path_value):
        errors.append(f"{label}: missing {path_field}")
        return None
    if not require_text(hash_value) or not re.fullmatch(r"[0-9a-fA-F]{64}", hash_value):
        errors.append(f"{label}: missing or invalid {hash_field}")
    path = resolve(base, path_value)
    if not path.is_file():
        errors.append(f"{label}: file not found: {path}")
        return None
    actual = sha256(path)
    if require_text(hash_value) and actual.lower() != hash_value.lower():
        errors.append(f"{label}: {hash_field} does not match {path}")
    return path


def validate(manifest: Any, manifest_path: Path) -> dict[str, Any]:
    errors: list[str] = []
    reviews: list[str] = []
    if not isinstance(manifest, dict):
        return {"status": "FAIL", "errors": ["manifest must be a JSON object"]}
    base = manifest_path.parent

    master_value = manifest.get("master_document")
    if not require_text(master_value):
        return {"status": "FAIL", "errors": ["missing master_document"]}
    master = resolve(base, master_value)
    if not master.is_file():
        return {"status": "FAIL", "errors": [f"master document not found: {master}"]}
    try:
        (
            text,
            insertions,
            deletions,
            tables,
            track_revisions,
            insertion_run_colors,
        ) = read_docx(master)
    except (OSError, KeyError, zipfile.BadZipFile, ET.ParseError) as exc:
        return {"status": "FAIL", "errors": [f"cannot inspect master DOCX: {exc}"]}
    compact_text = normalize_text(text)

    require_tracked = bool(manifest.get("require_tracked_changes"))
    if require_tracked and insertions + deletions == 0:
        errors.append("master document has no OOXML tracked insertions or deletions")
    if require_tracked and not track_revisions:
        errors.append("master document settings do not enable Track Changes")
    if tables == 0:
        errors.append("master document contains no Word table")

    required_revision_color = manifest.get("required_revision_color")
    if required_revision_color is not None:
        if not require_text(required_revision_color) or not re.fullmatch(
            r"[0-9A-Fa-f]{6}", required_revision_color
        ):
            errors.append("required_revision_color must be a six-digit RGB value")
        else:
            required_revision_color = required_revision_color.upper()
            mismatched_colors = [
                color for color in insertion_run_colors if color != required_revision_color
            ]
            if not insertion_run_colors or mismatched_colors:
                errors.append(
                    "tracked insertion runs do not all use required direct RGB color "
                    f"{required_revision_color}"
                )

    version_report_value = manifest.get("version_audit_report")
    audited_version_ids: set[str] = set()
    audited_version_pairs: set[tuple[str, str]] = set()
    if not require_text(version_report_value):
        errors.append("missing version_audit_report")
    else:
        version_report_path = resolve(base, version_report_value)
        if not version_report_path.is_file():
            errors.append(f"version_audit_report not found: {version_report_path}")
        else:
            try:
                version_report = json.loads(version_report_path.read_text(encoding="utf-8"))
                if version_report.get("status") != "PASS":
                    errors.append("version_audit_report itself is not PASS")
                audited_version_ids = set(version_report.get("version_ids", []))
                audited_version_pairs = {
                    tuple(sorted(pair))
                    for pair in version_report.get("pairs", [])
                    if isinstance(pair, list) and len(pair) == 2
                }
            except (OSError, UnicodeError, json.JSONDecodeError) as exc:
                errors.append(f"invalid version_audit_report: {exc}")

    required = manifest.get("required_issuers")
    issuers = manifest.get("issuers")
    if not isinstance(required, list) or not required or not all(require_text(x) for x in required):
        errors.append("required_issuers must be a non-empty string array")
        required = []
    if len(set(required)) != len(required):
        errors.append("required_issuers contains duplicates")
    if not isinstance(issuers, list) or not issuers:
        errors.append("issuers must be a non-empty array")
        issuers = []

    entries: dict[str, dict[str, Any]] = {}
    for index, item in enumerate(issuers, start=1):
        if not isinstance(item, dict) or not require_text(item.get("issuer")):
            errors.append(f"issuer entry #{index}: missing issuer")
            continue
        name = item["issuer"]
        if name in entries:
            errors.append(f"duplicate issuer entry: {name}")
        entries[name] = item

    if set(required) != set(entries):
        missing = sorted(set(required) - set(entries))
        extra = sorted(set(entries) - set(required))
        if missing:
            errors.append(f"missing issuer entries: {missing}")
        if extra:
            errors.append(f"unexpected issuer entries: {extra}")

    issuer_results: list[dict[str, Any]] = []
    segment_specs: list[tuple[int, str, dict[str, Any], str]] = []
    for name in required:
        item = entries.get(name)
        if item is None:
            continue
        label = f"issuer {name}"
        for field in ("cn_version_id", "en_version_id", "master_anchor"):
            if not require_text(item.get(field)):
                errors.append(f"{label}: missing {field}")

        cn_version_id = item.get("cn_version_id")
        en_version_id = item.get("en_version_id")
        if require_text(cn_version_id) and cn_version_id not in audited_version_ids:
            errors.append(f"{label}: cn_version_id absent from version audit")
        if require_text(en_version_id) and en_version_id not in audited_version_ids:
            errors.append(f"{label}: en_version_id absent from version audit")
        if require_text(cn_version_id) and require_text(en_version_id):
            if tuple(sorted((cn_version_id, en_version_id))) not in audited_version_pairs:
                errors.append(f"{label}: CN and EN version IDs are not an audited pair")

        check_file_hash(
            label, base, item, "selected_output", "selected_output_sha256", errors
        )
        check_file_hash(label, base, item, "cn_source", "cn_source_sha256", errors)
        check_file_hash(label, base, item, "en_source", "en_source_sha256", errors)

        anchor = item.get("master_anchor", "")
        expected = item.get("expected_anchor_count")
        if expected != 1:
            errors.append(f"{label}: expected_anchor_count must be 1 for a unique anchor")
            expected = 1
        actual_count = compact_text.count(normalize_text(anchor)) if require_text(anchor) else 0
        if actual_count != expected:
            errors.append(
                f"{label}: anchor count {actual_count}, expected {expected}: {anchor!r}"
            )

        if actual_count == 1:
            segment_specs.append(
                (compact_text.index(normalize_text(anchor)), name, item, anchor)
            )

        issuer_results.append(
            {
                "issuer": name,
                "anchor_count": actual_count,
                "expected_anchor_count": expected,
                "pair_audit_status": item.get("pair_audit_status"),
            }
        )

        pair_status = item.get("pair_audit_status")
        pair_report_value = item.get("pair_audit_report")
        if pair_status != "PASS":
            errors.append(f"{label}: pair_audit_status is not PASS")
        if not require_text(pair_report_value):
            errors.append(f"{label}: missing pair_audit_report")
        else:
            pair_report = resolve(base, pair_report_value)
            if not pair_report.is_file():
                errors.append(f"{label}: pair audit report not found: {pair_report}")
            else:
                try:
                    report_data = json.loads(pair_report.read_text(encoding="utf-8"))
                    if report_data.get("status") != "PASS":
                        errors.append(f"{label}: pair audit report itself is not PASS")
                except (OSError, UnicodeError, json.JSONDecodeError) as exc:
                    errors.append(f"{label}: invalid pair audit report: {exc}")

    segment_specs.sort(key=lambda spec: spec[0])
    for index, (start, name, item, anchor) in enumerate(segment_specs):
        end = segment_specs[index + 1][0] if index + 1 < len(segment_specs) else len(compact_text)
        section = compact_text[start:end]
        label = f"issuer {name}"

        chapter_anchors = item.get("chapter_anchors")
        if not isinstance(chapter_anchors, list) or not chapter_anchors:
            errors.append(f"{label}: chapter_anchors must be non-empty")
            chapter_anchors = []
        missing_chapters = [
            chapter for chapter in chapter_anchors
            if not require_text(chapter) or normalize_text(chapter) not in section
        ]
        if missing_chapters:
            errors.append(f"{label}: missing chapter anchors {missing_chapters}")

    master_hash = sha256(master)
    render_value = manifest.get("render_record")
    if not require_text(render_value):
        errors.append("missing render_record")
    else:
        render_path = resolve(base, render_value)
        if not render_path.is_file():
            errors.append(f"render_record not found: {render_path}")
        else:
            try:
                render = json.loads(render_path.read_text(encoding="utf-8"))
                if render.get("status") != "PASS":
                    errors.append("render_record status is not PASS")
                if not require_text(render.get("rendered_at")):
                    errors.append("render_record is missing rendered_at")
                if required_revision_color is not None and re.fullmatch(
                    r"[0-9A-Fa-f]{6}", str(required_revision_color)
                ):
                    if str(render.get("revision_color_verified", "")).upper() != str(
                        required_revision_color
                    ).upper():
                        errors.append(
                            "render_record does not confirm the required revision color"
                        )
                if str(render.get("document_sha256", "")).lower() != master_hash:
                    errors.append("render_record document_sha256 is stale or incorrect")
                checked = render.get("issuers_checked")
                if not isinstance(checked, list) or set(required) - set(checked):
                    errors.append("render_record does not cover every required issuer")
                artifacts = render.get("render_artifacts")
                if not isinstance(artifacts, list) or not artifacts:
                    errors.append("render_record has no render_artifacts")
                else:
                    for artifact in artifacts:
                        if not require_text(artifact) or not resolve(render_path.parent, artifact).is_file():
                            errors.append(f"render artifact not found: {artifact!r}")
            except (OSError, UnicodeError, json.JSONDecodeError) as exc:
                errors.append(f"invalid render_record: {exc}")

    status = "FAIL" if errors else "REVIEW" if reviews else "PASS"
    return {
        "status": status,
        "master_document": str(master),
        "master_sha256": master_hash,
        "tracked_insertions": insertions,
        "tracked_deletions": deletions,
        "track_revisions_enabled": track_revisions,
        "tracked_insertion_run_colors": sorted(
            {color if color is not None else "UNCOLORED" for color in insertion_run_colors}
        ),
        "tables": tables,
        "required_issuers": len(required),
        "issuer_results": issuer_results,
        "errors": errors,
        "reviews": reviews,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--json", dest="json_path", type=Path)
    args = parser.parse_args()
    manifest_path = args.manifest.expanduser().resolve()
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        report = validate(manifest, manifest_path)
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

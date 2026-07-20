# Bilingual pairing and delivery protocol

## Contents

1. Version identity
2. Bilingual pair manifest
3. Chapter placement
4. Word revision appearance
5. Master-document delivery manifest
6. Claim control

## 1. Version identity

Create a version record for every source PDF before extraction:

Before the version register, freeze a task roster for every requested issuer. Record the official issuer name, required simplified display name, `INCLUDED`/`EXCLUDED` status, reason for exclusion, CN and EN source availability, expected final anchor count, and destination row/order. Treat the roster as immutable input to the delivery manifest; every later user addition or deletion must create a new roster version and invalidate the prior Gate D report.

| Field | Requirement |
|---|---|
| `version_id` | Stable identifier combining issuer, document type, filing date, and language |
| `issuer` | Exact issuer name from the title page |
| `language` | `CN` or `EN` |
| `document_type` | Such as application proof, hearing proof, prospectus, or global offering prospectus |
| `title_page_date` | Date printed on the document, if any |
| `filing_date` | Date proved by the official filing record, if available |
| `filing_source` | Official URL or a precise note explaining why unavailable |
| `sha256` | Hash of the local source file |
| `paired_version_id` | Other-language document proved to be the same version |

Do not use the file modification time or a filename such as `最新版` as version proof. Do not call a document the latest unless the relevant official filing history was checked. If only local sources are in scope, say `latest among supplied files`.

Create a JSON version register and run `scripts/verify_version_register.py`:

```json
{
  "versions": [
    {
      "version_id": "issuer-a-global-offering-2025-11-03-CN",
      "issuer": "Issuer A",
      "language": "CN",
      "document_type": "GLOBAL_OFFERING_PROSPECTUS",
      "title_page_date": "2025-11-03",
      "filing_date": "2025-11-03",
      "filing_source": "https://official-filing.example/document",
      "source_file": "sources/issuer-a-cn.pdf",
      "sha256": "64-character SHA-256",
      "paired_version_id": "issuer-a-global-offering-2025-11-03-EN",
      "latest_claim": "OFFICIAL_LATEST",
      "official_history_checked": true
    }
  ]
}
```

Add the reciprocal EN record. Allowed latest claims are `OFFICIAL_LATEST`, `LATEST_SUPPLIED`, and `NOT_CLAIMED`. Use `OFFICIAL_LATEST` only after reviewing the relevant official filing history; use `LATEST_SUPPLIED` when comparing only the user's local files.

## 2. Bilingual pair manifest

Create JSON with this shape and run `scripts/verify_bilingual_pairs.py`:

```json
{
  "issuer": "Example Issuer",
  "version_id": "example-prospectus-2026-07-17",
  "pairs": [
    {
      "pair_id": "RG-001",
      "chapter": "REGULATIONS",
      "criterion": ["RG-DATA"],
      "cn": {
        "source_status": "PRESENT",
        "excerpt_status": "INCLUDED",
        "source_file": "招股书-CN.pdf",
        "pdf_pages": [113],
        "printed_pages": [104],
        "heading": "互联网广告",
        "excerpt_ids": ["RG-CN-001"],
        "source_chapter": "REGULATIONS",
        "destination_chapter": "REGULATIONS"
      },
      "en": {
        "source_status": "PRESENT",
        "excerpt_status": "INCLUDED",
        "source_file": "Prospectus-EN.pdf",
        "pdf_pages": [113],
        "printed_pages": [104],
        "heading": "Internet Advertising",
        "excerpt_ids": ["RG-EN-001"],
        "source_chapter": "REGULATIONS",
        "destination_chapter": "REGULATIONS"
      },
      "notes": ""
    }
  ]
}
```

Allowed chapters are `RISK_FACTORS`, `BUSINESS`, and `REGULATIONS`. Allowed source statuses are `PRESENT`, `ABSENT`, and `UNRESOLVED`. Allowed excerpt statuses are `INCLUDED`, `EXCLUDED`, `MISSING`, and `NOT_APPLICABLE`.

Rules:

- Give every included CN and EN excerpt exactly one `pair_id`.
- Give every Markdown metadata block a unique `id` and list all included block IDs in `excerpt_ids`.
- When either source side is `PRESENT`, record its source file, PDF page, printed page, and exact heading.
- For every `INCLUDED` side, record both `source_chapter` and `destination_chapter`; they must match.
- When both source sides are `PRESENT`, both excerpt sides must be `INCLUDED` or the pair fails.
- `ABSENT` requires a visual source check and a note explaining the search performed.
- `UNRESOLVED` always prevents a clean pass.
- Different paragraph counts do not prove asymmetry. Map multiple blocks under one pair when official language versions structure the same disclosure differently.
- Do not use translation as the quoted counterpart. Quote the official other-language prospectus.
- Run the verifier with both user-facing Markdown files: `verify_bilingual_pairs.py manifest.json --cn-md issuer_CN.md --en-md issuer_EN.md`. A manifest-only run returns `REVIEW`, not `PASS`, because it cannot prove that every excerpt block was paired.

## 3. Chapter placement

Record both source chapter and destination Word chapter for every included item. They must match. Use the page's running header, chapter range, and table destination—not the heading wording alone—as evidence.

Fail delivery when:

- a Regulations passage is placed under Business;
- Chinese and English counterparts are placed under different chapters without a documented source-structure reason;
- content is inserted into another issuer's row or an adjacent table cell;
- a correct quotation is attached to the wrong title or locator.

## 4. Word revision appearance

Tracked-change semantics and visible revision color are different checks.

- Require real OOXML revisions (`w:ins` or `w:del`) and `w:trackRevisions` in document settings when Track Changes is requested.
- Inspect the reference document's revision authors, run formatting, and rendered appearance before editing.
- Do not claim a specific revision color from OOXML revision markup alone; Word may assign display color by reviewer and local settings.
- If the user requires a fixed visible color, reproduce the reference run color as direct formatting inside the tracked insertion and render the file in Word using the same review-display settings.
- After the last edit, reopen, inspect OOXML, and render again. A pre-edit render is not delivery evidence.

## 5. Master-document delivery manifest

Create JSON with this shape and run `scripts/verify_delivery_manifest.py`:

```json
{
  "master_document": "output/final.docx",
  "require_tracked_changes": true,
  "require_simplified_chinese": true,
  "render_record": "output/final-render-report.json",
  "version_audit_report": "output/version-audit-report.json",
  "excluded_issuers": [],
  "required_issuers": ["Issuer A", "Issuer B"],
  "issuers": [
    {
      "issuer": "Issuer A",
      "master_anchor": "Issuer A",
      "expected_anchor_count": 1,
      "selected_output": "output/issuer-a.docx",
      "selected_output_sha256": "64-character SHA-256",
      "cn_source": "sources/a-cn.pdf",
      "cn_source_sha256": "64-character SHA-256",
      "en_source": "sources/a-en.pdf",
      "en_source_sha256": "64-character SHA-256",
      "cn_version_id": "issuer-a-prospectus-2026-07-17-CN",
      "en_version_id": "issuer-a-prospectus-2026-07-17-EN",
      "pair_audit_report": "output/issuer-a-pair-report.json",
      "pair_audit_status": "PASS",
      "chapter_anchors": ["【风险因素】", "【业务】", "【监管概览】"]
    }
  ]
}
```

Every declared file hash is mandatory. Use an issuer anchor that is unique in the final document and set its expected occurrence count explicitly. Chapter anchors are checked inside that issuer's document segment, not merely somewhere in the master document.

The render record must contain:

```json
{
  "status": "PASS",
  "document_sha256": "SHA-256 of the exact final.docx that was rendered",
  "rendered_at": "2026-07-17T16:00:00+08:00",
  "issuers_checked": ["Issuer A", "Issuer B"],
  "modified_pages_checked": "ALL",
  "gate_f_report": "final-format-report.json",
  "render_artifacts": ["rendered-final.pdf"]
}
```

Paths inside the render record are resolved relative to the render record file. The verifier checks inventory, paths, hashes, issuer-scoped anchor counts, chapter anchors, pair-audit status, tracked-change presence, and whether the render record covers the exact final document hash. Its pass is necessary but not sufficient: visually inspect the render artifacts before recording `PASS`.

The Gate F report must bind to the same final Word SHA-256 and enumerate every new or modified paragraph and every final rendered page containing one. Record paragraph-boundary checks, copied reference style, paragraph-property comparison, heading-completeness status, simplified-Chinese status and visual page status. `modified_pages_checked` may be `ALL` only when the checked-page inventory covers every page mapped from the modified paragraphs.

Use this minimum Gate F shape:

```json
{
  "status": "PASS",
  "document_sha256": "SHA-256 of the exact final.docx",
  "modified_paragraphs": ["issuer-a-cn-risk-001"],
  "checked_paragraphs": ["issuer-a-cn-risk-001"],
  "modified_pages": [42],
  "checked_pages": [42],
  "heading_completeness": {"checked": 1, "failed": 0, "review": 0},
  "paragraph_format": {"checked": 1, "failed": 0, "review": 0},
  "simplified_chinese": {"required": true, "checked": 1, "failed": 0, "review": 0},
  "negative_checks": {
    "truncated_headings": 0,
    "non_source_headings": 0,
    "table_header_fragments": 0,
    "line_per_paragraph": 0,
    "traditional_residue": 0
  }
}
```

The delivery verifier requires exact set equality between modified and checked paragraph IDs and between modified and checked pages. When the document contains tracked changes, both inventories must be non-empty. Set `require_simplified_chinese` in the master manifest whenever the user requests simplified Chinese; then the simplified-Chinese summary is mandatory and must have zero failures and reviews.

Add an exclusion audit to the delivery package. For every roster entry marked `EXCLUDED`, search the final document, contents, tables, audit statistics, filenames and manifest for its official name, display name and known aliases. Any unexplained hit fails Gate D. Do not interpret deletion of one table row as proof that the issuer was removed from the package.

Represent exclusions in the master manifest and report as follows:

```json
{
  "excluded_issuers": [
    {"issuer": "Excluded Issuer", "aliases": ["排除公司", "Excluded Brand"]}
  ],
  "exclusion_audit_report": "output/exclusion-audit.json"
}
```

```json
{
  "status": "PASS",
  "document_sha256": "SHA-256 of the exact final.docx",
  "checked_aliases": ["Excluded Issuer", "排除公司", "Excluded Brand"],
  "residual_hits": []
}
```

Always include `excluded_issuers` as an array, even when empty. When it is non-empty, the verifier requires the exclusion report, independently searches the final Word text for every declared name and alias, and rejects a stale hash or any residual hit.

When the user requires a fixed revision color, inspect the reference document instead of assuming an RGB value. Add `required_revision_color` to the delivery manifest and the same inspected RGB value as `revision_color_verified` in the render record. The verifier then requires every text-bearing tracked insertion run to use that direct color and requires matching render evidence.

## 6. Claim control

Base every final claim on the latest saved reports, not conversation memory.

| Claim | Required evidence |
|---|---|
| A specific paragraph is original | Gate A pass plus page image check |
| A heading is original and complete | Gate A heading-completeness audit for that exact heading, including all physical lines and its body transition |
| No relevant passage was missed | Gate B pass and fully resolved candidate register |
| Chinese and English match | Gate P pass and no missing or unresolved pair |
| Correct versions were compared | Completed version register and source hashes |
| Chinese display is simplified | Character-only conversion audit, immutable traditional evidence, zero non-whitelisted residue |
| Word formatting matches the reference | Gate F pass for every modified paragraph and modified page |
| A deleted issuer is absent | Exclusion audit with zero unexplained residual hits |
| A reported problem is resolved | The corrected final hash passes every affected Gate and the relevant negative test returns zero |
| Final Word is complete | Gate D and Gate F pass plus post-edit full modified-page render audit |
| Lawyer-ready | Gates S, A, B, P, F and D pass, no review item, and final artifact hash recorded |

If the evidence proves only that no error was found in the checked sample, say exactly that. Never upgrade a sample-based result to a document-wide assurance.

Do not say “已解决”, “全部检查”, “格式已统一” or equivalent while any affected Gate is stale, still running, sampled, bound to a prior hash, or has unresolved review items. Say “已修正，尚待最终核验” until the last post-edit reports pass.

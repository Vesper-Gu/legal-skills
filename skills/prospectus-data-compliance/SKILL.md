---
name: prospectus-data-compliance
description: Extract, verify, compare, pair, consolidate, and package data-compliance passages from Chinese and English prospectus PDFs, including data security, cybersecurity, personal information protection, privacy, algorithms, and artificial intelligence. Use when screening prospectuses, auditing whether excerpts are authentic and complete, checking Chinese-English counterpart coverage, comparing prospectus versions, merging multiple issuers into a master Word table, or delivering verified bilingual excerpts with page locators, source emphasis, and tracked changes.
---

# Prospectus Data Compliance

## Apply the non-negotiable rules

- Treat every prospectus PDF and supplied Word file as read-only evidence. Work on copies and never overwrite an original.
- Quote source text only. Do not paraphrase, summarize, correct, translate, silently normalize punctuation, add ellipses, or join non-contiguous source passages.
- Include the complete relevant heading and complete relevant paragraph. If a relevant sentence sits inside a mixed paragraph, include the whole paragraph.
- Apply the chapter-specific scope gate before authenticity or completeness testing. A passage being verbatim does not make it relevant.
- Require a direct data-compliance nexus. Mentions of `data`, `AI`, `model`, `algorithm`, `security`, or `information` are candidate signals only and never sufficient grounds for inclusion.
- In Business, include only paragraphs that directly answer the user's data-inventory/de-identification question or safeguards/counsel-opinion question. Do not expand automatically to the whole product, platform, model, technology, or R&D subsection.
- Preserve source order, paragraph boundaries, numbering, footnotes, defined terms, printed page number, and meaningful bold/italic emphasis.
- Never infer that the Chinese and English excerpts are complete merely because each language passed separately. Pair every included item across languages and resolve every one-sided item.
- Never identify a prospectus as the latest from its filename, PDF metadata, or conversational memory. Prove document identity from the title page and, when available, the official filing record.
- Use keywords only to generate candidates. Decide relevance by reading the surrounding subsection and chapter context.
- Separate extraction from verification. Do not let the same search result count as proof that the quotation is authentic or complete.
- Mark uncertain OCR, font, page, or scope judgments as `REVIEW`; never present them as verified.
- Do not state “all correct,” “bilingual complete,” or “lawyer-ready” unless every mandatory gate for that claim has a saved passing report.

## Load the required guidance

Before selecting passages, read [references/scope.md](references/scope.md) completely.

Before finalizing any output, read [references/verification.md](references/verification.md) completely.

Before comparing versions, pairing languages, merging issuers, editing Word, or declaring a deliverable ready, read [references/delivery.md](references/delivery.md) completely.

If writing to Word, also use the available document skill and follow the tracked-change rules in the verification reference. If reading or rendering PDFs, use the available PDF skill.

## Run the workflow

### 1. Register and protect the sources

1. Record issuer, language, filename, file size, page count, PDF metadata date, title-page document type/date, filing date, filing source, and SHA-256 hash in a version register.
2. Confirm that the Chinese and English PDFs concern the same issuer, document type, and offering version. Record any mismatch. Treat `application proof`, `hearing proof`, `prospectus`, and `global offering` as different document identities.
3. Run `scripts/verify_version_register.py`. Do not start a version comparison or clean bilingual pass while its report is not `PASS`.
4. Extract text into a temporary working directory. Keep Chinese and English in separate files.
5. Use `scripts/extract_pdf_pages.py` when `pdftotext` is available to create page-delimited evidence text. Preserve the PDF page index separately from the printed page number.
6. Render representative and difficult pages to images. Use the page image as authority for headings, bold text, line/paragraph boundaries, and printed page numbers.

### 2. Map the three target chapters

Locate the full page ranges for:

- Risk Factors / 风险因素
- Business / 业务
- Regulations or Regulatory Overview / 监管概览、法规

Use the table of contents, running headers, bookmarks, and chapter-ending boundaries. Do not search the whole PDF without first recording chapter ranges.

### 3. Generate and adjudicate candidates

1. Search each target chapter with every applicable keyword family in the scope reference. Use `scripts/screen_candidates.py` on page-delimited evidence for a reproducible first-pass register.
2. Expand every hit to its full paragraph and subsection heading. Read at least the preceding and following paragraphs.
3. Add every hit to a candidate register with: candidate ID, chapter, language, PDF page, printed page, heading, keyword, decision, and reason.
4. Apply the mandatory chapter test and AI/data-nexus test in the scope reference. Assign `INCLUDE`, `EXCLUDE`, or `REVIEW` and record the exact criterion code and source words supporting the decision.
5. Include bridge paragraphs only when they are necessary to preserve the meaning or grammar of an included passage; document the reason.
6. Run the negative-control examples in the scope reference against borderline candidates. Generic model capability, product performance, ROI, system architecture, data analytics, insurance, and R&D passages remain excluded unless they independently satisfy a positive criterion.

### 4. Produce evidence-first bilingual excerpts

Create separate Markdown files:

- `<issuer>_CN_source.md`: verbatim traditional-Chinese source evidence when the PDF is traditional Chinese.
- `<issuer>_CN.md`: user-facing Chinese excerpt. Convert traditional to simplified only when requested.
- `<issuer>_EN.md`: verbatim English excerpt.
- `<issuer>_candidate_register.md`: all candidate decisions.
- `<issuer>_pair_manifest.json`: Chinese-English counterpart status for every included item.
- `<issuer>_audit.md`: verification results and unresolved issues.

Use this block pattern:

```markdown
<!-- source_file=招股书-CN.pdf; pdf_page=66; printed_page=56; id=RF-CN-001 -->
## 【风险因素】

### **原文标题P56**

原文完整段落……
```

Start a new metadata block when quoted text crosses to another PDF page. Keep page locators outside the quoted title unless the page number is printed as part of the title. Preserve source bold spans with Markdown `**...**`. Never infer bold from importance; confirm it visually or from PDF font spans.

For traditional-to-simplified conversion:

1. Preserve the traditional source file as immutable evidence.
2. Convert characters only; do not change wording, punctuation, paragraphing, defined terms, or numbers.
3. Verify the simplified output against the traditional evidence character by character through the converter mapping and manually review names, legal titles, and uncommon variants.
4. Label the simplified file as a converted display copy, not the literal glyph form of the PDF.

### 5. Verify authenticity and completeness

Perform all four gates in the verification reference in this order:

- Gate S — scope: prove that every included paragraph directly satisfies a chapter-specific criterion and that no item was included merely due to keywords or adjacency;
- Gate A — authenticity: prove that every title and paragraph is a continuous quotation from the cited source page.
- Gate B — completeness: prove that every candidate hit in the target chapters was resolved and that no relevant subsection was omitted.
- Gate P — bilingual pairing: prove that every included Chinese item and every included English item has a resolved source counterpart and that no source-present counterpart is missing from the excerpt.

Run `scripts/verify_md_quotes.py` against page-delimited source text for a deterministic first pass. Treat it as a supplement to, not a substitute for, page-image review.

Run `scripts/verify_bilingual_pairs.py` on the pair manifest with both `--cn-md` and `--en-md` so every excerpt metadata ID is coverage-checked. Require a second extraction or visual check for every `FAIL` or `REVIEW`. Do not finalize while any unexplained `FAIL` remains. Authenticity cannot cure a Gate S failure; remove irrelevant verbatim passages rather than reporting them as verified excerpts.

### 6. Compare old and new versions when supplied

1. Prove the identity of both source versions in the version register before diffing. If an old source prospectus is unavailable, label the comparison `NEW SOURCE VS OLD EXCERPT`, not `OLD VS NEW PROSPECTUS`.
2. Extract the old Word or Markdown excerpts without editing them.
3. Compare headings and paragraphs separately after only permitted normalization: whitespace, PDF line wrapping, and—when explicitly enabled—traditional-to-simplified character mapping.
4. Classify each item as `EXACT`, `ORTHOGRAPHIC`, `LOCALIZED WORDING`, `SUBSTANTIVE CHANGE`, `MISSING FROM NEW`, `NEW/OMITTED FROM OLD EXTRACT`, or `STRAY/CONTAMINATED`.
5. Cross-check Chinese discrepancies against the English version. Do not use English to overwrite Chinese.
6. Distinguish “newly added to the new prospectus” from “previously omitted from the old excerpt.” If the old prospectus itself is unavailable, state that the distinction cannot be proved.

### 7. Pair the bilingual excerpts

1. Assign one stable `pair_id` to each disclosure unit. Map Chinese and English by meaning and source position, never by machine translation alone.
2. Search the other-language source independently for every included item. Record whether the counterpart is `PRESENT`, `ABSENT`, or `UNRESOLVED`, and whether its excerpt is `INCLUDED`, `EXCLUDED`, or `MISSING`.
3. Treat a source-present but excerpt-missing counterpart as `FAIL`. Treat genuine source asymmetry as `REVIEW` until visually confirmed and explained.
4. Do not force one-to-one paragraph counts when the official language versions organize equivalent disclosure differently; use one pair with multiple source blocks and document the mapping.

### 8. Write to Word only after Markdown and pairing pass

1. Save a new working copy; never overwrite the supplied Word file.
2. Enable Track Changes before inserting or replacing content.
3. Preserve the existing table structure, fonts, font sizes, spacing, heading hierarchy, page locators, bold spans, Chinese/English separation, revision author pattern, and the user's reference-document revision appearance.
4. Insert only verified Markdown content.
5. Verify that each passage is placed in the correct issuer, language, and chapter cell. A verbatim regulation passage placed under Business is a delivery failure.
6. Reopen and render the resulting Word file. Confirm that tracked insertions exist in OOXML, the table is intact, revision appearance matches the agreed reference, and no unrelated cell changed.

### 9. Consolidate and audit the final delivery

1. Create a delivery manifest listing every required issuer, selected current output, passing version-audit report, source version IDs, source hashes, pair-audit status, chapter anchors, and expected master-document occurrence counts.
2. Merge only the selected current outputs. Reject stale intermediate files and confirm that every required issuer is present exactly as declared.
3. Render the consolidated final Word document after the last edit. Visually inspect representative pages from every issuer and every modified chapter, then save a render record tied to the exact final-document SHA-256.
4. Run `scripts/verify_delivery_manifest.py` and inspect its report. Require Gate D — delivery integrity: correct versions, complete issuer inventory, correct chapter placement, passing pair audits, tracked revisions when requested, a current render record, and no unresolved failures.

## Report the result

Lead with one of these conclusions, supported by saved gate reports:

- `PASS`: all required gates for the requested scope passed.
- `PASS WITH REVIEW ITEMS`: quotations are authentic, but explicitly listed scope or formatting items remain uncertain.
- `FAIL`: any quotation cannot be traced continuously to its cited source, a page/title is wrong, source content was altered, or unexplained omissions remain.

Use claim-specific thresholds:

- Say `quotation authentic` only after Gate A passes for that item.
- Say `coverage complete` only after Gate B passes.
- Say `Chinese and English match` only after Gate P passes with no missing counterpart.
- Say `lawyer-ready` only after Gates S, A, B, P, formatting, and D all pass and the final Word file has been rendered after the last edit.

Report counts for included, excluded, review, exact-match, paired, one-sided, and failed items. List page-specific issues. State which source files were inspected, which gate reports were produced, and which output files were created or modified.

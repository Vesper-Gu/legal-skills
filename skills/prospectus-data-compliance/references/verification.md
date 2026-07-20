# Verification and output protocol

## Contents

1. Evidence hierarchy
2. Gate S: scope
3. Gate A: authenticity
4. Gate B: completeness
5. Gate P: bilingual pairing
6. Gate F: formatting and structural fidelity
7. Version comparison
8. Word tracked changes
9. Gate D: delivery integrity
10. Audit report

## 1. Evidence hierarchy

Use this order when evidence conflicts:

1. Rendered source PDF page
2. PDF font spans and object-level text extraction
3. Independent text extraction
4. OCR
5. Existing excerpt or Word transcription

Treat OCR as provisional. Verify every OCR-derived quotation against the rendered page.

Preserve validation independence. The Gate A/B/F verifier must reopen the source files and derive its own page text, layout spans or rendered-page evidence. It must not treat the generator's candidate register, reconstructed headings, paragraph boundaries, normalized strings or manually supplied expected answer as ground truth. When generation and verification use the same library, require a second evidence mode such as rendered-page geometry, object-level spans or a separately configured extractor.

## 2. Gate S: scope

Run scope verification before quote verification. For every included paragraph, verify:

- it is within Risk Factors, Business, or Regulations / Regulatory Overview;
- it has at least one criterion code from `scope.md`;
- the candidate register quotes the exact source words satisfying that code;
- it contains a material qualifying data/cyber/privacy fact, risk, safeguard, opinion, or rule rather than only an incidental example inside a generic product, AI, technology, performance, insurance, or R&D subject;
- every Business paragraph directly answers one of the two permitted Business question groups;
- every AI paragraph passes the AI/data-nexus test;
- adjacency, a broad heading, or a keyword was not the sole reason for inclusion;
- paragraph-level selection was used instead of automatic whole-subsection expansion.

Gate S is `FAIL` if any included paragraph lacks a positive criterion or fails a negative-control example. Remove it from the excerpt and retain it in the candidate register as `EXCLUDE`. A verbatim quotation cannot pass an item that fails Gate S.

## 3. Gate A: authenticity

For every included item, verify all of the following:

- the cited PDF is the correct issuer and language;
- the PDF page and printed page exist and correspond;
- the heading is copied exactly, is complete, and structurally belongs to that paragraph;
- every physical line of a wrapped or cross-page heading was captured in source order, with no strict-prefix truncation;
- the heading exists as source text; no descriptive, translated, shortened, inferred or editorial heading was introduced;
- every sentence is a continuous source quotation in the correct order;
- no word, punctuation mark, number, defined term, footnote marker, or paragraph boundary was added, deleted, or corrected;
- no text was imported from a different issuer, adjacent Word-table row, older prospectus, or the other language version;
- bold and italic spans reflect the source page;
- traditional-to-simplified conversion, if requested, changes characters only and retains the traditional source evidence.

Run the quote verifier on raw-glyph excerpts or against a separately converted source-text file. Then manually inspect page images for all failures, line-break anomalies, bold spans, and unusual characters.

Run a dedicated heading-completeness audit over every included heading, not a sample. Re-derive heading events from source layout and record page, bounding region, style continuity, all joined physical lines and the following body transition. Fail when an output heading is a nonterminal strict prefix of a longer source heading, ends in a dangling function word or unfinished clause, equals a table/chart field such as `Number of`, or cannot be located as a governing source heading. A title string found somewhere in extracted text is insufficient unless its complete boundary and relationship to the paragraph are proved.

Accept normalization only for:

- PDF line wrapping and repeated whitespace;
- soft hyphens or line-end hyphenation proven to be extraction artifacts;
- running headers, footers, and standalone page numbers outside the quotation;
- traditional-to-simplified character mapping when explicitly requested and separately documented.

Do not normalize spelling, grammar, punctuation style, defined terms, legal names, or substantive wording.

## 4. Gate B: completeness

Build a candidate register covering every keyword hit inside the recorded target-chapter page ranges. Verify:

- every hit has an `INCLUDE`, `EXCLUDE`, or `REVIEW` decision and reason;
- every included passage preserves its complete paragraph and exact locating heading;
- continuation pages were captured;
- Business and Regulations candidates were adjudicated paragraph by paragraph rather than automatically expanded to the subsection boundary;
- qualifying data-type, identity-status, authorization, safeguard, incident, and counsel-opinion passages were not missed by narrow privacy keywords;
- AI, data-quality, third-party-data, and infrastructure passages were included only when they passed a positive scope criterion and the AI/data-nexus rule;
- Chinese and English chapter maps were checked independently;
- repeated disclosures in separate target chapters were considered separately.

Completeness is `FAIL` when relevant unresolved hits remain. It is `REVIEW` when poor OCR, inaccessible pages, ambiguous hierarchy, or a missing language/version prevents a definitive decision.

## 5. Gate P: bilingual pairing

Build a pair manifest covering every included item in both languages. Verify:

- every included CN and EN excerpt has exactly one stable pair ID and every Markdown metadata ID appears in the pair manifest;
- the other-language source was searched independently rather than inferred by translation;
- source-present counterparts are included in both excerpt columns;
- source-absent conclusions are supported by a visual check and a recorded search note;
- source-structure differences are mapped explicitly when one disclosure spans different paragraph counts;
- each side retains its own exact heading and printed-page locator;
- no counterpart was attached to the wrong issuer, version, chapter, or heading.

Run `scripts/verify_bilingual_pairs.py` with both Markdown files. Gate P is `FAIL` for a missing source-present counterpart, unpaired Markdown ID, invalid or duplicate pair, or incomplete source locator. It is `REVIEW` for source asymmetry, any unresolved counterpart, or a manifest-only run without Markdown coverage. A clean bilingual-completeness claim requires zero `FAIL` and zero `REVIEW`.

## 6. Gate F: formatting and structural fidelity

Gate F is separate from quote authenticity. Check title hierarchy, printed page locators, blank lines, paragraph indentation, numbering, bullets, footnotes, and bold/italic spans against rendered source pages and the user's reference Word document.

Do not mistake visually prominent page headers for excerpt headings. Do not infer bold from semantic importance. Record the page locator next to the excerpt heading in the user's established style, while keeping the locator outside quoted source text.

For every new or modified Word paragraph:

- prove its source paragraph boundary independently from PDF physical lines;
- keep automatic PDF line wrapping inside one Word paragraph and remove extraction-only line-end hyphenation only when proved;
- create a new Word paragraph only for a genuine source paragraph, list item or heading boundary;
- compare paragraph style, direct formatting, line spacing, before/after spacing, indentation, keep rules, font, size and language properties with a pre-existing accepted paragraph from the same table, language column and chapter role;
- check that one source paragraph was not exploded into one Word paragraph per physical line;
- check that multiple source paragraphs were not silently merged;
- apply tracked-change markup without discarding the copied paragraph properties.

Inspect OOXML for all new or modified paragraphs. After the last edit, render the exact final Word file and visually inspect every final page containing a new or modified passage, plus the preceding and following page when pagination could affect layout. Sampling or issuer-level representative pages cannot produce Gate F `PASS` for a document-wide formatting claim.

When simplified Chinese is requested, verify every user-visible Chinese run after conversion. Compare it through a documented character-only mapping to the immutable traditional source evidence. Fail for unexplained traditional-character residue, wording changes, punctuation changes, missing text, or conversions that alter an official name; maintain an explicit whitelist for intentional variants.

Gate F is `FAIL` for any unproved paragraph boundary, line-per-paragraph artifact, inconsistent spacing/style, incomplete source heading, unexplained traditional-character residue, or uninspected modified page. Use `REVIEW` only when rendering or source layout is genuinely inaccessible.

## 7. Version comparison

Compare at paragraph level and retain a diff record. Use these labels:

- `EXACT`: identical after permitted whitespace normalization;
- `ORTHOGRAPHIC`: glyph/character variant only;
- `LOCALIZED WORDING`: language-version wording changed without a supported substantive change;
- `SUBSTANTIVE CHANGE`: obligation, fact, measure, risk, conclusion, threshold, date, or scope changed;
- `MISSING FROM NEW`: old excerpt has no counterpart in the new prospectus;
- `NEW/OMITTED FROM OLD EXTRACT`: new prospectus contains a relevant passage absent from the old excerpt;
- `STRAY/CONTAMINATED`: the passage is attributable to another issuer, wrong page, wrong chapter, or another source.

Do not call a passage “newly added” unless the old prospectus itself was checked. When only an old excerpt exists, report that the passage may have been newly added or previously omitted.

## 8. Word tracked changes

When a Word deliverable is requested:

1. Duplicate the document and edit the duplicate only.
2. Inspect the existing table, styles, fonts, font sizes, spacing, page-locator pattern, and bilingual layout before inserting text.
3. Enable Track Changes (`w:trackRevisions`) in document settings and encode insertions as tracked revisions rather than merely coloring or underlining text.
4. Preserve source bold inside tracked insertions.
5. Do not modify unrelated cells, styles, headers, footers, or metadata.
6. Reopen the saved file, inspect OOXML for tracked insertions and all modified paragraph properties, and render every page containing modified content for visual QA.
7. Verify issuer, language, and chapter destination for every insertion; quotation authenticity does not cure placement in the wrong table cell.
8. Report the new output path and confirm that the original hash is unchanged.

Do not treat revision color as proved by tracked-change markup alone. When a fixed color is requested, verify both direct run color and rendered Word appearance against the user's reference document.

## 9. Gate D: delivery integrity

Before final delivery, create and verify the delivery manifest described in `delivery.md`. Confirm:

- every required issuer appears once in the manifest and at the declared anchor count in the final document;
- every excluded or deleted issuer has zero residual anchors, excerpts, table rows, contents entries and filename references in the final package;
- only the selected current issuer output was merged and no stale intermediate was substituted;
- source version IDs and hashes are present and consistent;
- the version-register audit is `PASS` and the compared CN/EN sources are a reciprocal version pair;
- every issuer has a passing pair audit;
- chapter anchors and destination cells are correct;
- tracked revisions exist when requested;
- Gate F is `PASS` for the exact final Word hash;
- the final Word file was rendered after the last edit and every page containing new or modified content was visually checked.

Run `scripts/verify_delivery_manifest.py`. Gate D cannot pass on manifest assertions alone: attach the post-edit render record and record the final artifact SHA-256.

## 10. Audit report

Use a table with at least:

| ID | Pair ID | Language | Chapter | PDF page | Printed page | Heading | Criterion | Decision | Scope | Authenticity | Pairing | Formatting | Notes |
|---|---|---|---|---:|---:|---|---|---|---|---|---|---|---|

End with:

- source hashes and versions;
- included/excluded/review counts;
- Gate S pass/fail counts and every removed false positive;
- heading-completeness counts, including strict-prefix, dangling-fragment, table-header and non-source-title failures;
- quote-verifier pass/fail counts;
- bilingual paired/missing/asymmetric/unresolved counts;
- Gate F paragraph-property, modified-page, simplified-Chinese and negative-residue counts;
- delivery-manifest and master-document status when applicable;
- unresolved items;
- whether complete coverage can be claimed;
- whether any file was modified;
- an overall `PASS`, `PASS WITH REVIEW ITEMS`, or `FAIL` conclusion.

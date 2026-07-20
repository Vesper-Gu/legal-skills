# Selection scope

## Contents

1. Controlling rule
2. Mandatory decision test
3. Risk Factors
4. Business
5. Regulations / Regulatory Overview
6. Artificial-intelligence nexus
7. Paragraph and heading boundaries
8. Negative controls
9. Keyword families

## 1. Controlling rule

Extract only passages in Risk Factors, Business, and Regulations / Regulatory Overview that concern data security, cybersecurity, personal-information or privacy protection, or artificial intelligence with a direct data nexus.

Keywords generate candidates only. A passage must pass the chapter-specific test below. Verbatim accuracy and topical relevance are separate: an exact quotation must still be excluded when it does not satisfy the selection rule.

## 2. Mandatory decision test

For every candidate:

1. Confirm that it is inside one of the three target chapters.
2. Identify at least one positive criterion code from sections 3–5.
3. Quote the exact source words that satisfy that criterion in the candidate register.
4. Apply the material-nexus test: the paragraph must directly disclose a qualifying risk, data fact, safeguard, legal opinion, or applicable rule. A substantive relevant sentence inside a mixed paragraph qualifies, in which case include the whole paragraph; a merely incidental example or keyword is insufficient.
5. Apply the direct-answer test for Business: if the paragraph does not answer `what data is collected/processed and its identity status` or `what protection/compliance assurance exists`, mark `EXCLUDE`.
6. Apply the AI/data-nexus test in section 6 to every AI, model, algorithm, or agent passage.

Use `REVIEW` only for genuine ambiguity in the source or paragraph function, not to retain a weak candidate.

## 3. Risk Factors

Include only complete paragraphs that directly and materially satisfy at least one code:

- `RF-DATA`: risk arising from data collection, use, processing, storage, retention, deletion, sharing, transfer, access, accuracy, availability, ownership, authorization, licensing, or provenance;
- `RF-CYBER`: cybersecurity, network attack, vulnerability, unauthorized access, breach, leakage, tampering, loss, infrastructure security, disaster recovery, or incident response risk;
- `RF-PI`: personal information, sensitive personal information, privacy, consent, profiling, identifiers, de-identification, anonymization, or cross-border personal-information risk;
- `RF-REG`: cybersecurity review, data localization/export, regulatory investigation, sanction, claim, or business interruption directly arising from data, cyber, or personal-information rules;
- `RF-AI-DATA`: AI risk directly involving training/input/output data, data quality or bias, data authorization/provenance, personal information/privacy, data or model security, or data-related AI regulation.

Exclude a risk factor whose principal subject is insurance coverage, general operational disruption, competition, staffing, costs, technology adoption, ordinary system availability, intellectual property, or reputation merely because data/IT/AI appears as an example. Do not automatically include every paragraph under a broad risk heading; apply the test paragraph by paragraph while retaining the exact heading needed to locate included paragraphs.

## 4. Business

Business has only two permitted question groups. Include a complete paragraph only if it directly answers at least one code.

### Question 1 — what data is collected or processed, and what is its identity status?

- `BU-DATA-TYPE`: identifies concrete data categories, fields, content, datasets, inputs, outputs, or records collected or processed;
- `BU-SOURCE-PURPOSE`: identifies whose data it is, where/how it is obtained, the collection/processing channel, or the purpose of processing;
- `BU-IDENTITY`: states whether data is personal, sensitive, client-controlled, aggregated, de-identified, desensitized, masked, anonymized, or otherwise unable to identify individuals;
- `BU-AUTH`: states consent, client authorization, platform or vendor permission/license, lawful source, restrictions on reuse/disclosure, or authorized training data;
- `BU-LIFECYCLE`: describes storage, retention, deletion, access, sharing, transfer, export, backup, recovery, or segregation of identified data. A generic processing pipeline qualifies only when it also identifies concrete data types, sources, identity status, authorization, or a protection measure.

Do not infer that data is personal, non-personal, de-identified, or anonymized. Include only what the prospectus states.

### Question 2 — what safeguards or compliance assurances exist?

- `BU-SAFEGUARD`: confidentiality, access control, least privilege, encryption, masking/desensitization, anonymization, secure development/testing, monitoring, logging, audit, incident response, employee training, governance, backup/recovery, or comparable data/cyber/privacy protection;
- `BU-INCIDENT`: data leakage, cybersecurity, privacy, or personal-information incident history and remediation;
- `BU-ASSURANCE`: PRC or overseas legal-adviser opinion, internal-control consultant finding, sponsor observation, director conclusion, certification, filing, assessment, or conclusion on adequacy/compliance of data, cyber, privacy, or directly data-related AI measures.

Exclude generic product modules, model descriptions, technical architecture, data fabric, cloud-native design, R&D, elastic resources, analytics, visualization, automation, customer cases, performance outcomes, rankings, accuracy, ROI, revenue effects, awards, or operating metrics unless that same paragraph independently satisfies a permitted Business code. Adjacency to a qualifying paragraph does not make it relevant.

## 5. Regulations / Regulatory Overview

Include complete operative or application paragraphs satisfying at least one code:

- `RG-CYBER`: cybersecurity, network operation, cybersecurity review, critical information infrastructure, or multi-level protection;
- `RG-DATA`: data security, network-data security, data localization, cross-border data transfer/export, security assessment, filing, or certification;
- `RG-PI`: personal-information or privacy collection, processing, consent, rights, sensitive information, transfer, retention, deletion, or sanctions;
- `RG-AI-DATA`: AI, algorithm, deep-synthesis, generative-AI, automated-decision, or synthetic-content rules only when the passage imposes or explains obligations concerning training/input/output data, personal information/privacy, data security, data provenance, algorithmic-recommendation records/transparency, or data-related filing/assessment;
- `RG-APPLICATION`: regulator consultation or legal-adviser analysis applying one of the above rules to the issuer.

Include effective dates, thresholds, duties, sanctions, and issuer-specific application analysis when they are part of the same relevant paragraph. Exclude general telecommunications, advertising, intellectual-property, consumer, industry-promotion, or AI-development policy that lacks the required data/cyber/privacy nexus.

## 6. Artificial-intelligence nexus

The word `AI` does not create relevance. Include AI content only when the same paragraph directly concerns at least one of:

- training, input, prompt, or output data categories and sources;
- legality, authorization, licensing, provenance, quality, bias, or identity status of such data;
- personal information or privacy in AI inputs, training, decisions, or outputs;
- leakage, unauthorized access, misuse, tampering, or security of AI/model data;
- de-identification, anonymization, privacy-preserving computation, or data-related model safeguards;
- a data/cyber/privacy obligation, filing, assessment, or legal conclusion specifically applicable to AI.

Exclude generic AI integration, model capability, inference, generation quality, hallucination, accuracy, efficiency, adaptive learning, agent workflow, competitive performance, rankings, awards, market forecasts, ethics, copyright, or system architecture unless the paragraph expressly connects that subject to one of the qualifying data matters above. Training-data copyright qualifies only when the paragraph actually discusses the source, authorization, license, or provenance of training data.

## 7. Paragraph and heading boundaries

- Include every qualifying paragraph in full, even when only one sentence is relevant.
- Use only a heading that appears on the rendered source page and structurally governs the quoted paragraph. Never create an editorial, descriptive, translated, shortened, or inferred heading.
- Reconstruct a wrapped heading from all consecutive physical lines that share its heading style and column position. Continue across a page break when the source layout shows the same heading continues; stop only at a proved heading boundary, body-style transition, or complete terminal line. Preserve source punctuation and join Chinese physical lines without inventing spaces.
- Treat any nonterminal strict prefix of a longer layout-backed heading as incomplete. Also treat a dangling conjunction, preposition, possessive, comma, colon, or syntactically unfinished clause as `REVIEW` until the following line is checked.
- If no source heading exists, cite only the nearest genuine source section heading or leave the heading field empty according to the output schema. Never manufacture a label to improve readability.
- Recover paragraphs from semantic and layout boundaries, not PDF line breaks. Automatic wrapping within one source paragraph must remain one excerpt paragraph; a blank line, indentation change, list marker, or font/layout transition must be visually proved before creating a new paragraph.
- Do not include an entire Business or Regulations subsection merely because one paragraph qualifies. Decide each paragraph separately.
- Do not include an entire Risk Factors subsection automatically. Preserve the relevant risk heading and every complete qualifying paragraph; include a non-qualifying bridge paragraph only when omission would make the quoted risk grammatically incomplete or materially misleading, and record why.
- Include a preceding definition or setup paragraph only when the qualifying paragraph cannot be understood accurately without it.
- Never splice sentences from different pages or paragraphs into a synthetic paragraph.
- Preserve repeated qualifying disclosures in different target chapters.
- Record every excluded keyword hit with a criterion-based reason.

## 8. Negative controls

Use these as regression tests:

| Candidate | Decision | Reason |
|---|---|---|
| “关键平台模块与表现成效” followed only by model functions and results | `EXCLUDE` | Product/performance description; no permitted Business answer |
| AI model trained on “large amounts of data” without data type, source, authorization, identity status, or safeguard | `EXCLUDE` | Generic model description |
| Authorized operational/marketing data is used for training and the paragraph identifies the data or authorization | `INCLUDE` | `BU-DATA-TYPE` and/or `BU-AUTH` |
| Data pipeline performs ingestion, cleaning and feature construction but identifies no concrete data and no safeguard | `EXCLUDE` | Generic architecture/process |
| Paragraph identifies images, text, videos, account data, conversion paths, or other concrete processed data | `INCLUDE` | `BU-DATA-TYPE`; add other codes only if expressly stated |
| Cloud-native architecture, elastic resource management, analytics, visualization, R&D, ROI, model ranking or accuracy | `EXCLUDE` | Generic technology or performance |
| Insurance-coverage risk lists cyberattack or data loss among many uninsured events | `EXCLUDE` | Insurance is the dominant risk object |
| Access control, encryption, masking, deletion, incident response, audit, training, or data-governance measures | `INCLUDE` | `BU-SAFEGUARD` |
| PRC/overseas counsel states data/cyber/privacy compliance or adequacy of measures | `INCLUDE` | `BU-ASSURANCE` |
| AI passage discusses integration cost, workflow disruption or competition only | `EXCLUDE` | No AI/data nexus |
| Extracted title is only the first line of a longer bold heading | `REVIEW` then reconstruct | A physical line is not a complete source heading |
| `Number of`, `Key Arrangement`, a column label, chart caption, award row, or table header appears near a keyword | `EXCLUDE` | Table/chart contamination, not a governing source heading or qualifying paragraph |
| Proposed title accurately summarizes the paragraph but does not appear in the PDF | `EXCLUDE` | Non-source editorial heading violates authenticity |

## 9. Keyword families

Search Chinese and English variants, stems, and OCR-confusable forms.

- Data: 数据、數據、资料、資料、data, dataset, database, information
- Personal/privacy: 个人信息、個人信息、个人资料、個人資料、隐私、隱私、敏感、标识符、識別碼、cookie、设备标识、設備識別、personal information, personal data, privacy, sensitive, identifier, cookie, device ID
- Security: 数据安全、網絡安全、网络安全、信息安全、泄露、洩露、cyber, security, breach, leakage, unauthorized, tamper
- Lifecycle: 收集、处理、處理、使用、存储、儲存、保留、删除、刪除、共享、转移、轉移、跨境、日志、日誌、记录、記錄、广告投放记录、廣告投放記錄、collect, process, use, store, retain, delete, share, transfer, cross-border, log, record, advertising delivery record
- Safeguards: 加密、脱敏、脫敏、去标识、去標識、匿名、访问控制、訪問控制、encryption, masking, desensitization, de-identification, anonymization, access control
- Governance: 合规、合規、法律顾问、法律顧問、内部控制、內部控制、认证、認證、compliance, legal adviser, internal control, certification
- AI candidate-only terms: 人工智能、算法、演算法、模型、训练数据、訓練數據、生成式、深度合成、AI, artificial intelligence, algorithm, model, training data, generative, deep synthesis, automated decision
- Regulation: 网络安全审查、網絡安全審查、数据出境、數據出境、关键信息基础设施、關鍵信息基礎設施、cybersecurity review, data export, critical information infrastructure

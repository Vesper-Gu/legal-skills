#!/usr/bin/env python3
"""Generate data-compliance candidate hits from page-delimited prospectus text."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

PAGE_RE = re.compile(r"^=== PDF_PAGE (\d+) ===$", re.MULTILINE)

CATEGORIES = {
    "data": [
        "数据", "數據", "资料", "資料", "data", "dataset", "database",
    ],
    "personal_privacy": [
        "个人信息", "個人信息", "个人资料", "個人資料", "隐私", "隱私",
        "敏感", "标识符", "識別碼", "设备标识", "設備識別",
        "personal information", "personal data", "privacy", "sensitive",
        "identifier", "identifiers", "cookie", "cookies", "device ID", "device IDs",
    ],
    "security": [
        "数据安全", "數據安全", "网络安全", "網絡安全", "信息安全", "資訊安全",
        "泄露", "洩露", "cybersecurity", "cyberattack", "security breach",
        "data breach", "leakage", "unauthorized", "tamper", "ransomware",
    ],
    "lifecycle": [
        "收集", "搜集", "处理", "處理", "存储", "儲存", "保留", "删除", "刪除",
        "共享", "分享", "转移", "轉移", "跨境", "日志", "日誌", "记录", "記錄",
        "广告投放记录", "廣告投放記錄", "collect", "process", "store",
        "retain", "delete", "share", "transfer", "cross-border", "log", "logs",
        "record", "records", "advertising delivery record", "advertising delivery records",
    ],
    "safeguards": [
        "加密", "脱敏", "脫敏", "去标识", "去標識", "匿名", "访问控制", "訪問控制",
        "encryption", "masking", "desensitization", "de-identification",
        "anonymization", "access control", "federated learning",
    ],
    "governance": [
        "合规", "合規", "法律顾问", "法律顧問", "内部控制", "內部控制", "认证", "認證",
        "compliance", "legal adviser", "legal advisor", "internal control",
        "certification", "data ethics",
    ],
    "ai": [
        "人工智能", "算法", "演算法", "模型", "训练数据", "訓練數據", "生成式", "深度合成",
        "artificial intelligence", "algorithm", "model", "training data", "generative",
        "deep synthesis", "automated decision", "hallucination", "AI ethics",
    ],
    "regulation": [
        "网络安全审查", "網絡安全審查", "数据出境", "數據出境", "关键信息基础设施",
        "關鍵信息基礎設施", "个人信息保护法", "個人信息保護法", "個人資料保護法",
        "cybersecurity review", "data export", "critical information infrastructure",
        "Personal Information Protection Law", "Data Security Law", "Cybersecurity Law",
    ],
}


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


def matches_term(text: str, term: str) -> bool:
    if term.isascii() and term.replace("-", "").replace(" ", "").isalpha():
        pattern = r"(?<![A-Za-z])" + re.escape(term) + r"(?![A-Za-z])"
        return re.search(pattern, text, flags=re.IGNORECASE) is not None
    return term.casefold() in text.casefold()


def paragraphs(page_text: str) -> list[str]:
    parts = re.split(r"\n\s*\n", page_text)
    return [re.sub(r"\s+", " ", part).strip() for part in parts if part.strip()]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("source_text", type=Path)
    parser.add_argument("--first", type=int)
    parser.add_argument("--last", type=int)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    pages = split_pages(args.source_text.read_text(encoding="utf-8"))
    hits = []
    sequence = 0
    for page in sorted(pages):
        if args.first is not None and page < args.first:
            continue
        if args.last is not None and page > args.last:
            continue
        for paragraph_number, text in enumerate(paragraphs(pages[page]), start=1):
            found = {
                category: [term for term in terms if matches_term(text, term)]
                for category, terms in CATEGORIES.items()
            }
            found = {category: terms for category, terms in found.items() if terms}
            if not found:
                continue
            sequence += 1
            hits.append(
                {
                    "candidate_id": f"CAND-{sequence:04d}",
                    "pdf_page": page,
                    "paragraph": paragraph_number,
                    "categories": sorted(found),
                    "matched_terms": found,
                    "text": text,
                    "decision": "REVIEW",
                    "reason": "",
                }
            )

    report = {"source": str(args.source_text), "hits": len(hits), "candidates": hits}
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
        print(f"Wrote {len(hits)} candidates to {args.output}")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, UnicodeError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(2)

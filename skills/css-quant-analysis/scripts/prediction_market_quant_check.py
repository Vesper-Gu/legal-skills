#!/usr/bin/env python3
"""
Validate and derive core quantitative variables for prediction-market CSS datasets.

Uses only Python standard library.

Input CSV requires:
  market_id, final_outcome, close_price

Recommended optional columns:
  volume, liquidity, trade_count, initial_price, price_7d, price_3d,
  price_1d, duration, category
"""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path
from statistics import median


REQUIRED = ["market_id", "final_outcome", "close_price"]
PROBABILITY_COLUMNS = ["close_price", "initial_price", "price_7d", "price_3d", "price_1d"]


def as_float(value: str | None) -> float | None:
    if value is None or value == "":
        return None
    return float(value)


def as_int(value: str | None) -> int | None:
    if value is None or value == "":
        return None
    return int(float(value))


def clip_prob(x: float, eps: float = 1e-6) -> float:
    return min(max(float(x), eps), 1.0 - eps)


def brier(p: float, y: int) -> float:
    return (float(p) - int(y)) ** 2


def log_loss(p: float, y: int) -> float:
    p = clip_prob(p)
    return -(int(y) * math.log(p) + (1 - int(y)) * math.log(1 - p))


def abs_error(p: float, y: int) -> float:
    return abs(float(p) - int(y))


def fmt(value: float | int | str | None) -> str:
    if value is None:
        return ""
    if isinstance(value, float):
        return f"{value:.8g}"
    return str(value)


def mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else float("nan")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input_csv", help="Input prediction-market dataset CSV")
    parser.add_argument("--out-csv", default=None, help="Derived output CSV path")
    parser.add_argument("--report", default=None, help="Markdown QA report path")
    parser.add_argument("--low-volume-threshold", type=float, default=0.0)
    args = parser.parse_args()

    input_path = Path(args.input_csv)
    out_csv = Path(args.out_csv) if args.out_csv else input_path.with_name(input_path.stem + "_derived.csv")
    report_path = Path(args.report) if args.report else input_path.with_name(input_path.stem + "_qa_report.md")

    with input_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []
        rows = list(reader)

    missing = [c for c in REQUIRED if c not in fieldnames]
    if missing:
        raise SystemExit(f"Missing required columns: {', '.join(missing)}")

    issues: list[str] = []
    seen_ids: set[str] = set()
    duplicate_count = 0
    category_counts: dict[str, int] = {}
    brier_values: list[float] = []
    log_loss_values: list[float] = []
    close_error_values: list[float] = []

    derived_fields = [
        "brier_score",
        "log_loss",
        "close_abs_error",
        "log_volume",
        "low_volume_flag",
        "initial_uncertainty",
        "error_7d",
        "error_3d",
        "error_1d",
        "price_convergence_7d_to_1d",
    ]
    output_fields = list(fieldnames) + [f for f in derived_fields if f not in fieldnames]

    for row in rows:
        market_id = row.get("market_id", "")
        if market_id in seen_ids:
            duplicate_count += 1
        seen_ids.add(market_id)

        y = as_int(row.get("final_outcome"))
        if y not in (0, 1):
            issues.append(f"Invalid final_outcome for market_id={market_id}: {row.get('final_outcome')}")
            continue

        for col in PROBABILITY_COLUMNS:
            if col in fieldnames and row.get(col, "") != "":
                p_check = as_float(row.get(col))
                if p_check is not None and not (0 <= p_check <= 1):
                    issues.append(f"{col} outside [0,1] for market_id={market_id}: {p_check}")

        close_price = as_float(row.get("close_price"))
        if close_price is None:
            issues.append(f"Missing close_price for market_id={market_id}")
            continue

        row["brier_score"] = fmt(brier(close_price, y))
        row["log_loss"] = fmt(log_loss(close_price, y))
        row["close_abs_error"] = fmt(abs_error(close_price, y))
        brier_values.append(float(row["brier_score"]))
        log_loss_values.append(float(row["log_loss"]))
        close_error_values.append(float(row["close_abs_error"]))

        if "volume" in fieldnames:
            volume = as_float(row.get("volume")) or 0.0
            row["log_volume"] = fmt(math.log1p(max(volume, 0.0)))
            row["low_volume_flag"] = "1" if volume <= args.low_volume_threshold else "0"

        if "initial_price" in fieldnames and row.get("initial_price", "") != "":
            initial_price = as_float(row.get("initial_price"))
            if initial_price is not None:
                row["initial_uncertainty"] = fmt(1 - 2 * abs(initial_price - 0.5))

        for window in ["7d", "3d", "1d"]:
            col = f"price_{window}"
            if col in fieldnames and row.get(col, "") != "":
                price = as_float(row.get(col))
                if price is not None:
                    row[f"error_{window}"] = fmt(abs_error(price, y))

        if row.get("error_7d", "") != "" and row.get("error_1d", "") != "":
            row["price_convergence_7d_to_1d"] = fmt(float(row["error_7d"]) - float(row["error_1d"]))

        if "category" in fieldnames:
            category = row.get("category") or "(missing)"
            category_counts[category] = category_counts.get(category, 0) + 1

    if duplicate_count:
        issues.append(f"Duplicate market_id rows: {duplicate_count}")

    out_csv.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    with out_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=output_fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    report_lines = [
        "# Prediction Market Quant QA Report",
        "",
        f"- Input rows: {len(rows)}",
        f"- Output CSV: `{out_csv}`",
        f"- Required columns present: {', '.join(REQUIRED)}",
        "",
        "## Derived Columns",
        "",
    ]
    for col in derived_fields:
        if any(row.get(col, "") != "" for row in rows):
            report_lines.append(f"- `{col}`")

    report_lines += ["", "## Summary", ""]
    if brier_values:
        report_lines.append(f"- brier_score: mean={mean(brier_values):.4f}, median={median(brier_values):.4f}")
        report_lines.append(f"- log_loss: mean={mean(log_loss_values):.4f}, median={median(log_loss_values):.4f}")
        report_lines.append(f"- close_abs_error: mean={mean(close_error_values):.4f}, median={median(close_error_values):.4f}")

    if category_counts:
        report_lines += ["", "## Category Counts", ""]
        for category, count in sorted(category_counts.items()):
            report_lines.append(f"- {category}: {count}")

    report_lines += ["", "## Issues", ""]
    if issues:
        report_lines.extend(f"- {issue}" for issue in issues)
    else:
        report_lines.append("- No blocking issues detected by this script.")

    report_path.write_text("\n".join(report_lines) + "\n", encoding="utf-8")
    print(f"Wrote {out_csv}")
    print(f"Wrote {report_path}")


if __name__ == "__main__":
    main()

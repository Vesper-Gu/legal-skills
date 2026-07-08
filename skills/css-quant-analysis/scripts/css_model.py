#!/usr/bin/env python3
"""
Run regression models for CSS research and export tidy, publication-ready results.

Requires: pandas, statsmodels  (pip install pandas statsmodels)

Usage examples:

  # OLS with category fixed effects and heteroskedasticity-robust SEs
  python3 css_model.py data.csv \
      --formula "brier_score ~ log_volume + liquidity + C(category)" \
      --family ols --se HC1 --name baseline

  # Logistic regression for a binary outcome
  python3 css_model.py data.csv \
      --formula "forecast_correct ~ log_volume + initial_uncertainty" \
      --family logit --name accuracy

  # Poisson for count outcomes, SEs clustered by user
  python3 css_model.py data.csv \
      --formula "n_comments ~ treatment + C(week)" \
      --family poisson --cluster user_id --name engagement

Outputs (in --out-dir, default ./results):
  <name>_coefficients.csv   tidy table: term, estimate, std_error, p_value,
                            conf_low, conf_high, significance
  <name>_summary.md         fit statistics + coefficient table + full summary

The tidy CSV plugs directly into `css_plot.py coef` for a coefficient plot.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def stars(p: float) -> str:
    if p < 0.001:
        return "***"
    if p < 0.01:
        return "**"
    if p < 0.05:
        return "*"
    if p < 0.1:
        return "."
    return ""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", help="Input CSV file")
    parser.add_argument("--formula", required=True, help='Patsy formula, e.g. "y ~ x1 + x2 + C(group)"')
    parser.add_argument("--family", default="ols", choices=["ols", "logit", "poisson", "negbin"],
                        help="Model family (default: ols)")
    parser.add_argument("--se", default=None,
                        help="Robust SE type: HC1, HC2, or HC3 (default: classical SEs)")
    parser.add_argument("--cluster", default=None, metavar="COL",
                        help="Column to cluster standard errors on (overrides --se)")
    parser.add_argument("--out-dir", default="results", help="Output directory (default: results)")
    parser.add_argument("--name", default="model", help="Output file prefix (default: model)")
    args = parser.parse_args()

    try:
        import pandas as pd
        import statsmodels.formula.api as smf
    except ImportError as exc:
        sys.exit(f"Missing dependency: {exc.name}. Install with: pip install pandas statsmodels")

    df = pd.read_csv(args.data)
    n_raw = len(df)

    if args.cluster:
        if args.cluster not in df.columns:
            sys.exit(f"Cluster column not found: {args.cluster}")
        df = df.dropna(subset=[args.cluster])

    factory = {
        "ols": smf.ols,
        "logit": smf.logit,
        "poisson": smf.poisson,
        "negbin": smf.negativebinomial,
    }[args.family]

    model = factory(args.formula, data=df)

    fit_kwargs = {}
    if args.cluster:
        groups = df.loc[model.data.row_labels, args.cluster]
        fit_kwargs = {"cov_type": "cluster", "cov_kwds": {"groups": groups}}
        se_label = f"clustered by {args.cluster} ({groups.nunique()} clusters)"
    elif args.se:
        fit_kwargs = {"cov_type": args.se}
        se_label = args.se
    else:
        se_label = "classical (non-robust)"

    if args.family in ("logit", "poisson", "negbin"):
        res = model.fit(disp=False, **fit_kwargs)
    else:
        res = model.fit(**fit_kwargs)

    ci = res.conf_int()
    tidy = pd.DataFrame({
        "term": res.params.index,
        "estimate": res.params.values,
        "std_error": res.bse.values,
        "p_value": res.pvalues.values,
        "conf_low": ci[0].values,
        "conf_high": ci[1].values,
    })
    tidy["significance"] = tidy["p_value"].map(stars)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    coef_path = out_dir / f"{args.name}_coefficients.csv"
    summary_path = out_dir / f"{args.name}_summary.md"
    tidy.to_csv(coef_path, index=False)

    fit_lines = [
        f"- Family: {args.family}",
        f"- Formula: `{args.formula}`",
        f"- N used: {int(res.nobs)} (of {n_raw} rows; rows with missing values dropped)",
        f"- Standard errors: {se_label}",
    ]
    if hasattr(res, "rsquared"):
        fit_lines.append(f"- R²: {res.rsquared:.4f}  |  Adj. R²: {res.rsquared_adj:.4f}")
    if hasattr(res, "prsquared"):
        fit_lines.append(f"- Pseudo R² (McFadden): {res.prsquared:.4f}")
    if hasattr(res, "aic"):
        fit_lines.append(f"- AIC: {res.aic:.1f}  |  BIC: {res.bic:.1f}")

    header = ["term", "estimate", "std_error", "p_value", "conf_low", "conf_high", ""]
    table_lines = ["| " + " | ".join(header) + " |",
                   "|" + "|".join(["---"] * len(header)) + "|"]
    for _, r in tidy.iterrows():
        table_lines.append(
            f"| {r['term']} | {r['estimate']:.4f} | {r['std_error']:.4f} "
            f"| {r['p_value']:.4g} | {r['conf_low']:.4f} | {r['conf_high']:.4f} "
            f"| {r['significance']} |"
        )

    md = [
        f"# Model: {args.name}",
        "",
        "## Fit",
        "",
        *fit_lines,
        "",
        "## Coefficients",
        "",
        *table_lines,
        "",
        "Significance: *** p<0.001, ** p<0.01, * p<0.05, . p<0.1",
        "",
        "## Full summary",
        "",
        "```text",
        str(res.summary()),
        "```",
        "",
    ]
    summary_path.write_text("\n".join(md), encoding="utf-8")

    print(f"Wrote {coef_path}")
    print(f"Wrote {summary_path}")
    print(f"\nNext: python3 css_plot.py coef {coef_path} --drop-pattern 'C\\(' "
          f"--out {out_dir / (args.name + '_coefplot.png')}")


if __name__ == "__main__":
    main()

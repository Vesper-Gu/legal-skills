#!/usr/bin/env python3
"""
Generate publication-quality figures for CSS research from a CSV file.

Requires: pandas, matplotlib, statsmodels  (pip install pandas matplotlib statsmodels)

Subcommands:

  dist         Histogram of one variable, optionally overlaid by group
  scatter      Scatter plot with optional OLS/LOWESS fit and 95% CI band
  binscatter   Binned scatter (quantile bins, mean + 95% CI per bin)
  box          Box plot of a numeric variable across categories
  bar          Group means with 95% CI error bars (optionally grouped by a second variable)
  line         Time series / trend lines, optionally aggregated with CI band
  heatmap      Correlation matrix heatmap (Pearson or Spearman)
  coef         Coefficient (forest) plot from a tidy coefficients CSV
  interaction  Moderation plot: predicted Y vs X at levels of moderator M

Usage examples:

  python3 css_plot.py dist data.csv --col brier_score --by category
  python3 css_plot.py scatter data.csv --x log_volume --y brier_score --fit ols
  python3 css_plot.py binscatter data.csv --x log_volume --y brier_score --bins 20
  python3 css_plot.py box data.csv --x category --y brier_score
  python3 css_plot.py bar data.csv --x category --y brier_score
  python3 css_plot.py line data.csv --x month --y brier_score --agg mean
  python3 css_plot.py heatmap data.csv --cols log_volume,liquidity,brier_score
  python3 css_plot.py coef results/baseline_coefficients.csv --drop-pattern "C\\("
  python3 css_plot.py interaction data.csv --x log_volume --y brier_score \
      --m initial_uncertainty --controls "duration + C(category)"

All commands accept --out, --title, --xlabel, --ylabel, --figsize, --dpi.
Default style: colorblind-safe Okabe-Ito palette, no chartjunk, 300 dpi PNG.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

try:
    import numpy as np
    import pandas as pd
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from cycler import cycler
except ImportError as exc:
    sys.exit(f"Missing dependency: {exc.name}. Install with: pip install pandas matplotlib statsmodels")

# Okabe-Ito colorblind-safe palette
PALETTE = ["#0072B2", "#E69F00", "#009E73", "#D55E00", "#CC79A7", "#56B4E9", "#F0E442", "#000000"]


def setup_style() -> None:
    plt.rcParams.update({
        "axes.prop_cycle": cycler(color=PALETTE),
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "grid.linewidth": 0.6,
        "axes.axisbelow": True,
        "font.size": 11,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.labelsize": 11,
        "legend.frameon": False,
        "figure.constrained_layout.use": True,
    })


def load_data(path: str) -> pd.DataFrame:
    return pd.read_csv(path)


def new_fig(args):
    w, h = (float(v) for v in args.figsize.split(","))
    return plt.subplots(figsize=(w, h))


def finish(fig, ax, args, default_name: str) -> None:
    if args.title:
        ax.set_title(args.title)
    if args.xlabel:
        ax.set_xlabel(args.xlabel)
    if args.ylabel:
        ax.set_ylabel(args.ylabel)
    out = Path(args.out) if args.out else Path(default_name)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=args.dpi, bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out}")


def mean_ci(values: pd.Series):
    values = values.dropna()
    m = values.mean()
    if len(values) < 2:
        return m, 0.0
    half = 1.96 * values.std(ddof=1) / np.sqrt(len(values))
    return m, half


def group_iter(df: pd.DataFrame, by: str):
    for i, (name, sub) in enumerate(df.groupby(by, observed=True)):
        yield i, str(name), sub


# ---------------------------------------------------------------- commands

def cmd_dist(args) -> None:
    df = load_data(args.data)
    fig, ax = new_fig(args)
    if args.by:
        for i, name, sub in group_iter(df, args.by):
            ax.hist(sub[args.col].dropna(), bins=args.bins, density=True,
                    histtype="step", linewidth=1.8, label=name, color=PALETTE[i % len(PALETTE)])
        ax.set_ylabel("Density")
        ax.legend(title=args.by)
    else:
        values = df[args.col].dropna()
        ax.hist(values, bins=args.bins, color=PALETTE[0], alpha=0.85, edgecolor="white")
        ax.axvline(values.mean(), color=PALETTE[3], linestyle="--", linewidth=1.5,
                   label=f"mean = {values.mean():.3g}")
        ax.axvline(values.median(), color=PALETTE[2], linestyle=":", linewidth=1.5,
                   label=f"median = {values.median():.3g}")
        ax.set_ylabel("Count")
        ax.legend()
    ax.set_xlabel(args.col)
    finish(fig, ax, args, f"dist_{args.col}.png")


def add_ols_fit(ax, x: pd.Series, y: pd.Series, color: str, ci: bool = True) -> None:
    import statsmodels.api as sm
    mask = x.notna() & y.notna()
    xv, yv = x[mask].astype(float), y[mask].astype(float)
    res = sm.OLS(yv, sm.add_constant(xv)).fit()
    grid = np.linspace(xv.min(), xv.max(), 100)
    pred = res.get_prediction(sm.add_constant(grid)).summary_frame(alpha=0.05)
    ax.plot(grid, pred["mean"], color=color, linewidth=2)
    if ci:
        ax.fill_between(grid, pred["mean_ci_lower"], pred["mean_ci_upper"], color=color, alpha=0.18)


def cmd_scatter(args) -> None:
    df = load_data(args.data)
    fig, ax = new_fig(args)
    if args.by:
        for i, name, sub in group_iter(df, args.by):
            color = PALETTE[i % len(PALETTE)]
            ax.scatter(sub[args.x], sub[args.y], s=18, alpha=args.alpha, color=color, label=name)
            if args.fit == "ols":
                add_ols_fit(ax, sub[args.x], sub[args.y], color, ci=False)
        ax.legend(title=args.by)
    else:
        ax.scatter(df[args.x], df[args.y], s=18, alpha=args.alpha, color=PALETTE[0])
        if args.fit == "ols":
            add_ols_fit(ax, df[args.x], df[args.y], PALETTE[3])
        elif args.fit == "lowess":
            import statsmodels.api as sm
            mask = df[args.x].notna() & df[args.y].notna()
            smoothed = sm.nonparametric.lowess(df.loc[mask, args.y], df.loc[mask, args.x])
            ax.plot(smoothed[:, 0], smoothed[:, 1], color=PALETTE[3], linewidth=2)
    if args.logx:
        ax.set_xscale("log")
    if args.logy:
        ax.set_yscale("log")
    ax.set_xlabel(args.x)
    ax.set_ylabel(args.y)
    finish(fig, ax, args, f"scatter_{args.y}_vs_{args.x}.png")


def cmd_binscatter(args) -> None:
    df = load_data(args.data).dropna(subset=[args.x, args.y])
    df["_bin"] = pd.qcut(df[args.x], q=args.bins, duplicates="drop")
    stats = df.groupby("_bin", observed=True).agg(
        x_mean=(args.x, "mean"),
        y_mean=(args.y, "mean"),
        y_std=(args.y, lambda v: v.std(ddof=1)),
        n=(args.y, "size"),
    )
    stats["ci"] = 1.96 * stats["y_std"] / np.sqrt(stats["n"])
    fig, ax = new_fig(args)
    ax.errorbar(stats["x_mean"], stats["y_mean"], yerr=stats["ci"], fmt="o",
                color=PALETTE[0], ecolor=PALETTE[0], elinewidth=1.2, capsize=3, markersize=6)
    if args.fit:
        add_ols_fit(ax, df[args.x], df[args.y], PALETTE[3])
    ax.set_xlabel(args.x)
    ax.set_ylabel(f"{args.y} (bin mean, 95% CI)")
    finish(fig, ax, args, f"binscatter_{args.y}_vs_{args.x}.png")


def cmd_box(args) -> None:
    df = load_data(args.data).dropna(subset=[args.x, args.y])
    order = df.groupby(args.x, observed=True)[args.y].median().sort_values().index.tolist()
    groups = [df.loc[df[args.x] == g, args.y].values for g in order]
    fig, ax = new_fig(args)
    boxes = ax.boxplot(groups, patch_artist=True,
                       medianprops={"color": "black", "linewidth": 1.5},
                       flierprops={"markersize": 3, "alpha": 0.5})
    ax.set_xticks(range(1, len(order) + 1))
    ax.set_xticklabels([str(g) for g in order])
    for patch in boxes["boxes"]:
        patch.set_facecolor(PALETTE[0])
        patch.set_alpha(0.55)
    counts = [len(g) for g in groups]
    for i, n in enumerate(counts, start=1):
        ax.annotate(f"n={n}", (i, ax.get_ylim()[0]), xytext=(0, -22),
                    textcoords="offset points", ha="center", fontsize=8, color="gray",
                    annotation_clip=False)
    if max(len(str(g)) for g in order) > 8:
        plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    ax.set_xlabel(args.x)
    ax.set_ylabel(args.y)
    finish(fig, ax, args, f"box_{args.y}_by_{args.x}.png")


def cmd_bar(args) -> None:
    df = load_data(args.data).dropna(subset=[args.x, args.y])
    fig, ax = new_fig(args)
    levels = sorted(df[args.x].astype(str).unique())
    pos = np.arange(len(levels))
    if args.by:
        sub_levels = sorted(df[args.by].astype(str).unique())
        width = 0.8 / len(sub_levels)
        for j, sub_level in enumerate(sub_levels):
            means, cis = [], []
            for level in levels:
                sel = df[(df[args.x].astype(str) == level) & (df[args.by].astype(str) == sub_level)]
                m, half = mean_ci(sel[args.y])
                means.append(m)
                cis.append(half)
            ax.bar(pos + j * width, means, width=width * 0.92, yerr=cis, capsize=3,
                   color=PALETTE[j % len(PALETTE)], label=sub_level)
        ax.set_xticks(pos + 0.4 - width / 2)
        ax.legend(title=args.by)
    else:
        means, cis = [], []
        for level in levels:
            m, half = mean_ci(df.loc[df[args.x].astype(str) == level, args.y])
            means.append(m)
            cis.append(half)
        ax.bar(pos, means, width=0.65, yerr=cis, capsize=3, color=PALETTE[0])
        ax.set_xticks(pos)
    ax.set_xticklabels(levels)
    if max(len(str(g)) for g in levels) > 8:
        plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    ax.set_xlabel(args.x)
    ax.set_ylabel(f"Mean {args.y} (95% CI)")
    finish(fig, ax, args, f"bar_{args.y}_by_{args.x}.png")


def cmd_line(args) -> None:
    df = load_data(args.data).dropna(subset=[args.x, args.y])
    parsed = pd.to_datetime(df[args.x], errors="coerce")
    if parsed.notna().mean() > 0.9:
        df[args.x] = parsed
    df = df.sort_values(args.x)
    fig, ax = new_fig(args)

    def plot_one(sub: pd.DataFrame, color: str, label=None):
        if args.agg == "mean":
            stats = sub.groupby(args.x)[args.y].agg(["mean", "std", "size"])
            ci = 1.96 * stats["std"] / np.sqrt(stats["size"])
            ax.plot(stats.index, stats["mean"], color=color, linewidth=1.8, label=label)
            ax.fill_between(stats.index, stats["mean"] - ci, stats["mean"] + ci,
                            color=color, alpha=0.18)
        else:
            ax.plot(sub[args.x], sub[args.y], color=color, linewidth=1.8, label=label)

    if args.by:
        for i, name, sub in group_iter(df, args.by):
            plot_one(sub, PALETTE[i % len(PALETTE)], label=name)
        ax.legend(title=args.by)
    else:
        plot_one(df, PALETTE[0])
    if np.issubdtype(df[args.x].dtype, np.datetime64):
        plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    ax.set_xlabel(args.x)
    ax.set_ylabel(args.y)
    finish(fig, ax, args, f"line_{args.y}_over_{args.x}.png")


def cmd_heatmap(args) -> None:
    df = load_data(args.data)
    if args.cols:
        cols = [c.strip() for c in args.cols.split(",")]
    else:
        cols = df.select_dtypes(include="number").columns.tolist()
    corr = df[cols].corr(method=args.method)
    n = len(cols)
    fig, ax = plt.subplots(figsize=(max(5, 0.75 * n + 2), max(4, 0.75 * n + 1.5)))
    im = ax.imshow(corr.values, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(n))
    ax.set_yticks(range(n))
    ax.set_xticklabels(cols, rotation=45, ha="right")
    ax.set_yticklabels(cols)
    ax.grid(False)
    for i in range(n):
        for j in range(n):
            v = corr.values[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=9,
                    color="white" if abs(v) > 0.6 else "black")
    fig.colorbar(im, ax=ax, shrink=0.8, label=f"{args.method.title()} correlation")
    finish(fig, ax, args, "heatmap_correlation.png")


def cmd_coef(args) -> None:
    df = load_data(args.data)
    if "term" not in df.columns or "estimate" not in df.columns:
        sys.exit("Coefficient CSV needs at least: term, estimate "
                 "(plus conf_low/conf_high or std_error)")
    if not args.keep_intercept:
        df = df[~df["term"].str.lower().isin(["intercept", "const", "(intercept)"])]
    if args.drop_pattern:
        df = df[~df["term"].str.contains(args.drop_pattern, regex=True)]
    if "conf_low" not in df.columns:
        df["conf_low"] = df["estimate"] - 1.96 * df["std_error"]
        df["conf_high"] = df["estimate"] + 1.96 * df["std_error"]
    df = df.iloc[::-1]  # first term on top
    fig, ax = plt.subplots(figsize=(7, max(2.5, 0.45 * len(df) + 1)))
    y = np.arange(len(df))
    significant = (df["conf_low"] > 0) | (df["conf_high"] < 0)
    colors = [PALETTE[0] if s else "gray" for s in significant]
    ax.hlines(y, df["conf_low"], df["conf_high"], color=colors, linewidth=2)
    ax.scatter(df["estimate"], y, color=colors, s=45, zorder=3)
    ax.axvline(0, color="black", linewidth=1, linestyle="--")
    ax.set_yticks(y)
    ax.set_yticklabels(df["term"])
    ax.set_xlabel("Estimate (95% CI)")
    finish(fig, ax, args, "coefplot.png")


def cmd_interaction(args) -> None:
    import statsmodels.formula.api as smf
    df = load_data(args.data)
    formula = f"{args.y} ~ {args.x} * {args.m}"
    if args.controls:
        formula += f" + {args.controls}"
    res = smf.ols(formula, data=df).fit()

    used = df.loc[res.model.data.row_labels]
    x_grid = np.linspace(used[args.x].quantile(0.02), used[args.x].quantile(0.98), 60)

    m_series = used[args.m]
    categorical_m = (not np.issubdtype(m_series.dtype, np.number)) or m_series.nunique() <= 5
    if args.m_values:
        m_levels = [(v, str(v)) for v in (float(x) for x in args.m_values.split(","))]
    elif categorical_m:
        m_levels = [(v, str(v)) for v in sorted(m_series.unique())]
    else:
        mu, sd = m_series.mean(), m_series.std(ddof=1)
        m_levels = [(mu - sd, f"{args.m} = M−1SD"), (mu, f"{args.m} = M"), (mu + sd, f"{args.m} = M+1SD")]

    # hold controls at mean (numeric) or mode (categorical)
    base = {}
    control_cols = re.findall(r"C\(\s*(\w+)\s*\)|(\w+)", args.controls) if args.controls else []
    for cat_name, plain_name in control_cols:
        col = cat_name or plain_name
        if col in used.columns:
            if np.issubdtype(used[col].dtype, np.number) and not cat_name:
                base[col] = used[col].mean()
            else:
                base[col] = used[col].mode().iloc[0]

    fig, ax = new_fig(args)
    for i, (m_value, label) in enumerate(m_levels):
        pred_df = pd.DataFrame({args.x: x_grid, args.m: m_value, **base})
        pred = res.get_prediction(pred_df).summary_frame(alpha=0.05)
        color = PALETTE[i % len(PALETTE)]
        ax.plot(x_grid, pred["mean"], color=color, linewidth=2, label=label)
        ax.fill_between(x_grid, pred["mean_ci_lower"], pred["mean_ci_upper"], color=color, alpha=0.15)
    ax.legend()
    ax.set_xlabel(args.x)
    ax.set_ylabel(f"Predicted {args.y}")
    finish(fig, ax, args, f"interaction_{args.y}_{args.x}_by_{args.m}.png")


# ---------------------------------------------------------------- CLI

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("data", help="Input CSV file")
    common.add_argument("--out", default=None, help="Output image path (default: auto-named PNG)")
    common.add_argument("--title", default=None)
    common.add_argument("--xlabel", default=None)
    common.add_argument("--ylabel", default=None)
    common.add_argument("--figsize", default="7,4.5", help="Width,height in inches (default 7,4.5)")
    common.add_argument("--dpi", type=int, default=300)

    p = sub.add_parser("dist", parents=[common], help="Histogram of one variable")
    p.add_argument("--col", required=True)
    p.add_argument("--by", default=None, help="Overlay distributions by this categorical column")
    p.add_argument("--bins", type=int, default=30)
    p.set_defaults(func=cmd_dist)

    p = sub.add_parser("scatter", parents=[common], help="Scatter with optional fit")
    p.add_argument("--x", required=True)
    p.add_argument("--y", required=True)
    p.add_argument("--by", default=None)
    p.add_argument("--fit", choices=["ols", "lowess"], default=None)
    p.add_argument("--alpha", type=float, default=0.5)
    p.add_argument("--logx", action="store_true")
    p.add_argument("--logy", action="store_true")
    p.set_defaults(func=cmd_scatter)

    p = sub.add_parser("binscatter", parents=[common], help="Quantile-binned scatter with CIs")
    p.add_argument("--x", required=True)
    p.add_argument("--y", required=True)
    p.add_argument("--bins", type=int, default=20)
    p.add_argument("--fit", action="store_true", help="Add OLS fit line with CI band")
    p.set_defaults(func=cmd_binscatter)

    p = sub.add_parser("box", parents=[common], help="Box plot across categories")
    p.add_argument("--x", required=True, help="Categorical column")
    p.add_argument("--y", required=True, help="Numeric column")
    p.set_defaults(func=cmd_box)

    p = sub.add_parser("bar", parents=[common], help="Group means with 95% CI")
    p.add_argument("--x", required=True, help="Categorical column")
    p.add_argument("--y", required=True, help="Numeric column")
    p.add_argument("--by", default=None, help="Second grouping for grouped bars")
    p.set_defaults(func=cmd_bar)

    p = sub.add_parser("line", parents=[common], help="Time series / trend")
    p.add_argument("--x", required=True, help="Time or ordered column")
    p.add_argument("--y", required=True)
    p.add_argument("--by", default=None)
    p.add_argument("--agg", choices=["none", "mean"], default="none",
                   help="'mean' aggregates multiple rows per x with a 95% CI band")
    p.set_defaults(func=cmd_line)

    p = sub.add_parser("heatmap", parents=[common], help="Correlation heatmap")
    p.add_argument("--cols", default=None, help="Comma-separated columns (default: all numeric)")
    p.add_argument("--method", choices=["pearson", "spearman"], default="pearson")
    p.set_defaults(func=cmd_heatmap)

    p = sub.add_parser("coef", parents=[common], help="Coefficient/forest plot")
    p.add_argument("--keep-intercept", action="store_true")
    p.add_argument("--drop-pattern", default=None,
                   help=r"Regex of terms to hide, e.g. 'C\(' for fixed-effect dummies")
    p.set_defaults(func=cmd_coef)

    p = sub.add_parser("interaction", parents=[common], help="Moderation / interaction plot")
    p.add_argument("--x", required=True, help="Focal predictor (numeric)")
    p.add_argument("--y", required=True, help="Outcome (numeric)")
    p.add_argument("--m", required=True, help="Moderator (numeric or categorical)")
    p.add_argument("--controls", default=None, help='Extra terms, e.g. "duration + C(category)"')
    p.add_argument("--m-values", default=None,
                   help="Comma-separated numeric moderator values to plot (default: M±1SD)")
    p.set_defaults(func=cmd_interaction)

    return parser


def main() -> None:
    setup_style()
    args = build_parser().parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

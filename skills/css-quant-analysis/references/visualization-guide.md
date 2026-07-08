# CSS Visualization Guide

How to turn data + a computed result into publication-quality figures. The workhorse is
`scripts/css_plot.py`; this guide covers which figure answers which question, and the
conventions every figure must follow.

## Which Figure for Which Question

| Question | Figure | Command |
|---|---|---|
| What does this variable look like? | Histogram (+ mean/median) | `css_plot.py dist --col y` |
| Does the distribution differ by group? | Overlaid density histograms | `css_plot.py dist --col y --by g` |
| Are X and Y related? | Scatter + OLS/LOWESS fit with CI | `css_plot.py scatter --x x --y y --fit ols` |
| Same, but n is large / overplotted | Binned scatter with CIs | `css_plot.py binscatter --x x --y y` |
| How does Y differ across categories? | Box plot (medians, spread) | `css_plot.py box --x g --y y` |
| Which group means differ (with uncertainty)? | Bar + 95% CI | `css_plot.py bar --x g --y y [--by g2]` |
| How does Y move over time? | Line, optionally aggregated with CI band | `css_plot.py line --x date --y y --agg mean` |
| Are predictors collinear? | Correlation heatmap | `css_plot.py heatmap --cols a,b,c` |
| What did the regression find? | Coefficient (forest) plot | `css_plot.py coef results/m_coefficients.csv` |
| Does the moderator change the X→Y slope? | Interaction plot with CI bands | `css_plot.py interaction --x x --y y --m m` |

Standard sequence for an empirical section:

1. **Descriptives**: `dist` for the DV, `heatmap` for predictors, `box`/`bar` across key groups.
2. **Main relationship**: `binscatter` (preferred over raw scatter when n > ~500).
3. **Model results**: `css_model.py` → `coef` plot with `--drop-pattern 'C\('` to hide FE dummies.
4. **Moderation**: `interaction` plot — required whenever the model has an interaction term.

## Non-Negotiable Conventions

- **Every estimate shown carries uncertainty**: CIs on bars, bands on fits, whiskers on
  coefficients. State the level (95%) in the axis label or caption.
- **Axes labeled with units**, not variable codenames: "Brier score (lower = more accurate)",
  not `brier_score`. Use `--xlabel/--ylabel` to override defaults.
- **Colorblind-safe palette** (Okabe–Ito, built into the script). Never encode meaning in
  red/green alone.
- **Log scales for heavy-tailed platform data** (volume, followers, karma): `--logx`, or plot
  the pre-logged variable.
- **One message per figure.** If a figure needs a paragraph to explain, split it.
- **No chartjunk**: no 3D, no dual y-axes (use small multiples), no background gradients.
- Vector or 300-dpi output (script default is 300-dpi PNG; captions live in the paper, not the image).

## Reading a Coefficient Plot

- `css_model.py` writes tidy coefficients (`term, estimate, std_error, p_value, conf_low,
  conf_high`); `css_plot.py coef` renders it.
- Gray markers = CI crosses zero; colored = it does not. This replaces significance stars.
- Hide nuisance terms (fixed-effect dummies) with `--drop-pattern 'C\('`; the caption must say
  the model includes them.
- Coefficients are only comparable in one plot if predictors are on comparable scales —
  standardize first, or plot per-variable panels.

## Figures Beyond the Toolkit

Sketches for figures the script does not generate; write ad-hoc matplotlib on the same style.

- **Event-study plot** (DiD): estimate period-relative effects `y ~ Σ β_k·1[t=k] + unit FE +
  time FE` with k = −K…+K (omit k = −1), then plot `β_k` with CIs against k; vertical line at
  the event, horizontal at zero. Flat pre-period = parallel-trends evidence.
- **Covariate balance plot** (matching): standardized mean differences before/after matching,
  dot plot with |SMD| = 0.1 reference line.
- **RDD plot**: `binscatter` on each side of the cutoff, separate fits, vertical cutoff line.
- **Calibration plot** (probabilistic predictions): predicted probability (x, binned) vs
  observed frequency (y), 45° reference line.
- **Small multiples**: per-group panels sharing axes (`plt.subplots(nrows, ncols, sharex=True,
  sharey=True)`) — the honest alternative to dual axes and 6-line spaghetti.
- **Network graphs**: use `networkx` spring layout only for small graphs; for larger ones show
  degree distributions (log-log) and community summaries instead.

## Style Block for Ad-Hoc Figures

Match hand-written figures to the toolkit's look:

```python
from cycler import cycler
import matplotlib.pyplot as plt

OKABE_ITO = ["#0072B2", "#E69F00", "#009E73", "#D55E00",
             "#CC79A7", "#56B4E9", "#F0E442", "#000000"]
plt.rcParams.update({
    "axes.prop_cycle": cycler(color=OKABE_ITO),
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": 0.25, "axes.axisbelow": True,
    "font.size": 11, "axes.titlesize": 12, "axes.titleweight": "bold",
    "legend.frameon": False, "figure.constrained_layout.use": True,
})
fig.savefig("figure.png", dpi=300, bbox_inches="tight")
```

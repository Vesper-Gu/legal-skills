---
name: css-quant-analysis
description: Quantitative analysis assistant for computational social science (CSS) research. Design and sanity-check empirical studies (variables, OLS/logistic/count/panel models, mediation, moderation, causal designs like DiD/RDD/IV, robustness), run regressions from a CSV, and generate publication-quality figures (distributions, binned scatters, coefficient plots, interaction plots, time series, heatmaps). Use when the user has a CSS research question, dataset, proposal, or paper and needs a defensible model, a data audit, an analysis run, or figures produced from data and a stated method — including prediction-market (Polymarket) studies with Brier Score or Log Loss.
---

# CSS Quant Analysis

## Core Rule

Start with research design, not code. Lock, in order: (1) social-science mechanism,
(2) unit of analysis, (3) dependent variable, (4) independent variables,
(5) mediator/moderator/control roles, (6) observable measurement for each construct,
(7) model that matches the data structure.

Never present observational regressions as causal unless the design identifies causal effects.

## Workflow

1. **Frame the model.** Theory in one sentence; unit of analysis (market, user, post,
   market-day, event…); constructs mapped to variables before choosing statistics.

2. **Audit the data.** Check outcome coding, ranges (probabilities in [0,1]), missingness,
   duplicates, low-quality units, group balance. For prediction-market CSVs run
   `scripts/prediction_market_quant_check.py` (stdlib-only).

3. **Describe before modeling.** Distributions of the DV, correlations among predictors,
   group comparisons — as figures, not just tables (see step 5).

4. **Fit the minimal valid model.** Continuous DV → OLS; binary → logistic; counts →
   Poisson/negative binomial; panel → fixed effects; moderation → interaction terms.
   Robust (HC1) or clustered SEs by default for platform data. Run with:

   ```bash
   python3 scripts/css_model.py data.csv \
     --formula "y ~ x1 + x2 + C(group)" --family ols --se HC1 --name m1
   ```

   Outputs a tidy coefficient CSV + markdown summary. Read
   `references/methods-guide.md` for model selection, causal designs, and robustness.

5. **Visualize.** Given data and a computed result, produce the figure with
   `scripts/css_plot.py` (nine figure types: dist, scatter, binscatter, box, bar, line,
   heatmap, coef, interaction). Examples:

   ```bash
   python3 scripts/css_plot.py binscatter data.csv --x log_volume --y brier_score --fit
   python3 scripts/css_plot.py coef results/m1_coefficients.csv --drop-pattern 'C\('
   python3 scripts/css_plot.py interaction data.csv --x log_volume --y brier_score \
     --m initial_uncertainty --controls "duration + C(category)"
   ```

   Read `references/visualization-guide.md` for figure selection and conventions.
   Every estimate shown carries a 95% CI; axes get real labels, not variable codenames.

6. **Interpret conservatively.** "Associated with", "predicts", "is related to" — not
   "causes" — unless identification is explicit. State coefficient signs relative to the DV
   direction (for error metrics like Brier, negative = better).

## Scripts

| Script | Purpose | Dependencies |
|---|---|---|
| `scripts/prediction_market_quant_check.py` | Validate a prediction-market CSV; derive Brier/LogLoss/convergence columns + QA report | stdlib only |
| `scripts/css_model.py` | OLS/logit/Poisson/negbin with robust or clustered SEs → tidy coefficients + summary | pandas, statsmodels |
| `scripts/css_plot.py` | Nine publication-quality figure types from a CSV | pandas, matplotlib, statsmodels |

If pandas/matplotlib/statsmodels are missing, create a venv and
`pip install pandas matplotlib statsmodels` before running the analysis scripts.

## References

- `references/methods-guide.md` — variable roles, model selection by outcome type, standard
  errors/clustering, causal designs (DiD, RDD, IV, matching), text/network pointers,
  inference hygiene, robustness checklist. Read when designing or auditing an analysis.
- `references/visualization-guide.md` — which figure answers which question, `css_plot.py`
  recipes, conventions, and patterns for event-study/balance/calibration plots. Read before
  generating figures.
- `references/prediction-markets.md` — Polymarket/prediction-market study pattern: theory
  frame, variable definitions, baseline specification, model ladder, pilot design. Read for
  prediction-market projects.

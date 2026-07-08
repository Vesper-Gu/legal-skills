# CSS Quantitative Methods Guide

## What Good CSS Quant Design Requires

Top CSS work is usually not "apply ML to social data". It is a social-science question made
observable through computational traces. Use Lazer et al. for the field framing, Salganik
(*Bit by Bit*) for digital trace data, Wallach for problem-first design, and Hofman et al.
(*Nature*, 2021) for integrating explanation and prediction.

Always lock, in order: mechanism → unit of analysis → DV → IVs → mediator/moderator/control
roles → measurement for each construct → model matching the data structure.

## Variable Role Checklist

- **Dependent variable**: one primary outcome. State its direction ("lower is better"?).
- **Independent variables**: main explanatory constructs. Log-transform heavy-tailed platform
  counts (`log1p(volume)`, `log1p(followers)`).
- **Mediator**: only if temporally between X and Y and the design can support it. Treat
  mediation as exploratory unless timing and sequential-ignorability assumptions are credible.
- **Moderator**: expresses theoretical tension; model with an interaction term and always plot
  the predicted values (never interpret interaction coefficients from the table alone).
- **Controls**: plausible confounders only. Never control for post-treatment variables, and
  watch for controls that mechanically absorb the outcome.

## Choosing the Model: Outcome Type → Model

| Outcome | Model | Notes |
|---|---|---|
| Continuous (score, error, duration in logs) | OLS | Default; check residuals for skew |
| Binary (correct/incorrect, adopted/not) | Logistic | Report odds ratios or marginal effects, not raw logits |
| Count (posts, comments, retweets) | Poisson → Negative Binomial | Platform counts are almost always overdispersed; if Var(y) ≫ Mean(y), use NB |
| Proportion in [0,1] | Fractional logit or beta regression | OLS acceptable if values are away from 0/1 |
| Panel (unit × time) | Fixed effects (within) | Unit FE absorbs time-invariant confounders; add time FE for shocks |
| Nested (users in communities) | Multilevel / mixed effects | Or FE + clustered SEs if group effects are nuisance |
| Time-to-event (churn, survival) | Cox / discrete-time logit | |

Rules that go with the table:

- Use descriptive statistics and plots before any regression.
- Categorical heterogeneity → fixed effects (`C(group)` in the formula), not one-hot ad-hoc.
- Moderation → interaction term + interaction plot.
- Start from the minimal valid model; add complexity only when the question demands it.

## Standard Errors

Platform data almost never satisfies i.i.d. errors. Defaults:

- Cross-sectional: heteroskedasticity-robust (HC1) at minimum.
- Observations share a group (markets in categories, posts by users, users in subreddits):
  **cluster at the level of treatment assignment or sampling**, whichever is coarser.
- Rule of thumb: <40 clusters → cluster-robust SEs are unreliable; consider wild bootstrap.
- Report which SE type was used in every table note.

`css_model.py` supports `--se HC1|HC2|HC3` and `--cluster <col>`.

## Causal Inference Designs

Observational regression with controls is *not* causal identification. If the claim needs to be
causal, use one of these designs; otherwise write "associated with".

| Design | When | Key assumption | Key diagnostic / figure |
|---|---|---|---|
| Difference-in-differences | Policy/feature change hits some units, not others | Parallel pre-trends | Event-study plot of period-by-period effects with CIs |
| Event study / interrupted time series | Sharp event, no clean control group | No coincident shock | Time series with event line; placebo dates |
| Regression discontinuity | Threshold rule (ranking cutoffs, badges, limits) | No manipulation of running variable | Binned scatter around cutoff; McCrary density test |
| Instrumental variables | Credible instrument exists | Exclusion restriction (argue it, can't test it) | First-stage F > 10; report first stage |
| Matching / IPW | Rich pre-treatment covariates | Selection on observables | Covariate balance plot (SMD before/after) |
| Natural experiment | Platform outage, exogenous shock | As-if random assignment | Balance checks on pre-period |

Notes:

- Staggered-adoption DiD with heterogeneous effects biases two-way FE estimates; use modern
  estimators (Callaway–Sant'Anna, Sun–Abraham) if treatment timing varies.
- Every causal design has a signature figure (column 4). Producing it is not optional.

## Text and Networks (When Traces Are Not Numbers)

Text as data: dictionary methods (fast, brittle) → supervised classifiers or LLM annotation
(validate against human labels on a held-out sample, report agreement) → topic models
(LDA/STM) for exploration. Text-derived variables then enter the regression framework above;
propagate measurement uncertainty when feasible.

Networks: degree/centrality and community membership as unit-level covariates; homophily and
selection confound peer-effect claims — do not interpret network autocorrelation as influence
without a design (e.g., natural experiments in tie formation).

## Prediction + Explanation

If the goal includes out-of-sample prediction (Hofman et al.'s "integrative modeling"):

- Always benchmark against a trivial baseline (mean, majority class, last value).
- Use cross-validation that respects data structure: group-aware folds (no user in both train
  and test), time-aware splits for forecasting.
- Report a calibrated metric (Brier, AUC, RMSE) with an uncertainty interval, not accuracy alone.
- Feature importance (permutation, SHAP) describes the model, not the world; do not present it
  as a causal claim.

## Inference Hygiene

- **Effect sizes**: report standardized effects or substantively meaningful units ("+1 SD of
  log volume → −0.012 Brier"), not just stars.
- **Multiple testing**: many DVs or subgroups → Benjamini–Hochberg FDR correction; say so.
- **Small samples**: bootstrap or permutation tests instead of asymptotic p-values.
- **Power**: before collecting, compute the minimum detectable effect at n; underpowered
  designs produce inflated significant estimates (Type M errors).
- **Researcher degrees of freedom**: fix the primary specification before looking at results;
  everything else is labeled a robustness check.

## Robustness Checklist

1. Alternative DV operationalization (e.g., Brier ↔ Log Loss; count ↔ log count).
2. Exclude low-quality observations (low volume, bots, near-empty threads) and compare.
3. Alternative model family (OLS ↔ quantile; Poisson ↔ NB).
4. Alternative SE choices (cluster level up/down).
5. Subsample stability (by category, time period) if n allows.
6. Leave-one-group-out for influential clusters.

## Interpretation Rules

- State coefficient signs relative to the DV direction ("negative coefficient on log volume
  means lower prediction error, i.e., better accuracy").
- Say "associated with", "predicts", or "is related to" — never "causes" — unless a causal
  design from the table above identifies the effect.
- Do not overinterpret small samples or unbalanced categories.
- A significant interaction with a tiny effect size is a decoration, not a finding.

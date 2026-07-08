# Prediction-Market Study Pattern

Domain reference for Polymarket / prediction-market CSS studies. General method rules live in
`methods-guide.md`; figure rules in `visualization-guide.md`.

## Theory Frame

- Hayek: prices aggregate dispersed knowledge.
- Collective wisdom: more participants help only when information is diverse and independent.
- Prediction-market theory: prices can be useful probability signals but may be biased
  (favorite–longshot bias, thin markets).
- Platform-data CSS: prices, volume, liquidity, and outcome resolution are behavioral traces.

## Variables

**Unit**: resolved binary market.

**DV** (pick one primary; lower is better for the first two):

- `brier_score = (p - y)^2` — primary choice
- `log_loss = -[y·log(p) + (1-y)·log(1-p)]` — robustness alternative
- `forecast_correct = 1[(p >= 0.5) == (y == 1)]` — descriptive only; discards information

**IVs**: `log_volume = log1p(volume)`, `liquidity`, `trade_count`, `open_interest`.
Do not assume "more volume = more information"; volume can be noise or speculation.

**Mediator** (only if historical prices are reliable):

```text
price_convergence = error_7d_before_close - error_1d_before_close
```

Higher = the market moved toward the final outcome as resolution approached. Avoid volatility
as a primary mediator: it conflates information updating with noise.

**Moderators**: `initial_uncertainty = 1 - 2·|initial_price - 0.5|`, `event_category`,
binary high/low-uncertainty split. Key moderation question: does participation improve
accuracy less when uncertainty is high?

**Controls**: `duration`, `initial_price`, category FE, resolved month/year FE. Beware
`close_price` as a control when the DV is computed from close price — it mechanically absorbs
the outcome.

## Baseline Specification

```text
BrierScore_i = β0 + β1 log(Volume_i) + β2 Liquidity_i
             + β3 InitialUncertainty_i + β4 Duration_i
             + CategoryFE_i + ε_i
```

## Model Ladder (do not skip levels)

1. **Data audit** — run `scripts/prediction_market_quant_check.py`:
   resolved binary markets only; outcome coded 0/1; prices in [0, 1]; duplicates,
   missingness, and low-volume markets flagged; category balance checked. Do not rely on
   historical order-book depth unless the dataset actually contains it.
2. **Descriptives** — counts by category, volume/liquidity/Brier summaries, missingness
   table; `dist` of Brier, `binscatter` of log volume vs Brier.
3. **Baseline OLS** — the specification above, HC1 or category-clustered SEs.
4. **Moderation** — `BrierScore ~ log_volume * initial_uncertainty + liquidity + duration +
   category FE`, with an interaction plot.
5. **Convergence extension** — add `price_convergence` if price history is credible.
6. **Robustness** — swap Brier ↔ Log Loss; exclude low-volume markets; vary the price window
   (close, 1d, 3d, 7d); category-specific models if sample allows.

## Interpretation

- DV is an error metric: negative coefficient = lower error = better accuracy. Say so
  explicitly every time.
- Volume/liquidity effects are associations; market participation is self-selected, so causal
  language requires a design (e.g., exogenous listing rules or attention shocks).

## Minimum Viable Pilot

For a proposal or first pass:

1. Sample: 30–50 resolved binary markets.
2. Variables: close price, outcome, volume, liquidity, duration, category.
3. Metrics: Brier score + descriptives.
4. Model: one OLS with category FE.
5. Robustness: exclude bottom 10% by volume and compare.
6. Figures: `dist` of Brier, `binscatter` volume vs Brier, `coef` plot.

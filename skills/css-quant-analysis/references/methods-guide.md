# CSS Quantitative Research Methods Guide

## What Good CSS Quant Design Requires

Top CSS work is usually not “apply ML to social data”. It is a social-science question made observable through computational traces. Use Lazer et al. for the field framing, Salganik for digital trace data, Wallach for problem-first design, and Hofman et al. for integrating explanation and prediction.

For prediction markets, combine:

- Hayek: prices aggregate dispersed knowledge.
- Collective wisdom: more participants help only when information is diverse and independent.
- Prediction market theory: prices can be useful probability signals but may be biased.
- Platform-data CSS: prices, volume, liquidity, and outcome resolution are behavioral traces.

## Variable Role Checklist

### Dependent Variable

Choose one primary outcome.

- `brier_score = (p - y)^2`
- `log_loss = -[y log(p) + (1-y) log(1-p)]`
- `forecast_correct = 1[p >= 0.5 and y = 1, or p < 0.5 and y = 0]`

Use Brier Score as the primary DV for binary market accuracy. Lower is better.

### Independent Variables

Use market participation and liquidity as the main explanatory constructs.

- `log_volume = log1p(volume)`
- `liquidity`
- `trade_count`
- `open_interest`

Do not assume “more volume = more information”; volume can also be noise or speculation.

### Mediators

Use only if the mediator is temporally between X and Y.

Recommended:

```text
price_convergence = error_7d_before_close - error_1d_before_close
```

Higher values mean the market moved closer to the final outcome as resolution approached.

Avoid using volatility as a primary mediator. It can represent both information update and noise.

### Moderators

Use moderators to express theoretical tension.

- `initial_uncertainty = 1 - 2 * abs(initial_price - 0.5)`
- `event_category`
- `high_uncertainty` binary split

The key moderation question: does market participation improve accuracy less when uncertainty is high?

### Controls

Use controls that are not downstream of the treatment/main explanatory variable.

Common controls:

- `duration`
- `initial_price`
- event category fixed effects
- resolved month/year fixed effects
- sample threshold indicators

Be careful with `close_price` as a control if the DV uses close price; it can mechanically absorb the outcome.

## Model Ladder

Use this order. Do not skip levels.

1. **Data audit**
   - Unit of analysis is correct.
   - Resolved binary markets only.
   - Outcome is coded 0/1.
   - Prices are probabilities in `[0, 1]`.
   - Low-volume markets are flagged.

2. **Descriptive statistics**
   - Counts by category.
   - Mean/median volume, liquidity, Brier Score.
   - Missingness table.
   - Scatter: log volume vs Brier Score.

3. **Baseline OLS**

```text
BrierScore ~ log_volume + liquidity + initial_uncertainty + duration + category FE
```

4. **Moderation**

```text
BrierScore ~ log_volume * initial_uncertainty + liquidity + duration + category FE
```

5. **Convergence extension**

```text
BrierScore ~ log_volume + liquidity + price_convergence + initial_uncertainty + controls
```

6. **Robustness**
   - Replace Brier with Log Loss.
   - Exclude low-volume markets.
   - Change price window: close, 1d, 3d, 7d.
   - Run category-specific models if enough sample size.

## Interpretation Rules

- If DV is Brier Score, a negative coefficient means lower error and better accuracy.
- If DV is Log Loss, same: lower is better.
- If DV is forecast_correct, positive coefficient means higher correctness.
- Do not overinterpret small samples or unbalanced categories.
- Use “associated with” unless causal identification exists.

## Minimum Viable Proposal Analysis

If the user is new to quant analysis, recommend:

1. sample: 30-50 resolved binary markets for pilot,
2. variables: close price, final outcome, volume, liquidity, duration, category,
3. metrics: Brier Score and descriptive statistics,
4. model: one OLS with category fixed effects,
5. robustness: exclude bottom 10% by volume and compare.

This is enough for an application proposal if the theory and measurement are clear.


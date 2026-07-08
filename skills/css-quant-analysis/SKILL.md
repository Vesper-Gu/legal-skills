---
name: css-quant-analysis
description: Design, review, and sanity-check quantitative empirical research for computational social science proposals and papers, especially platform-data studies using prediction error, Brier Score, Log Loss, OLS/fixed effects regressions, mediation paths, moderation/interaction terms, robustness checks, and variable dictionaries. Use when the user needs help turning a CSS research question into a defensible quantitative model, validating variables and assumptions, planning analysis tables, or checking a Polymarket/prediction-market dataset before writing results.
---

# CSS Quant Analysis

## Core Rule

Start with research design, not code. For CSS empirical work, first lock:

1. social-science mechanism,
2. unit of analysis,
3. dependent variable,
4. independent variables,
5. mediator/moderator/control roles,
6. observable measurement for each construct,
7. model that matches the data structure.

Never present observational regressions as causal unless the design identifies causal effects.

## Workflow

1. **Frame the model**
   - State the theory in one sentence.
   - Identify the unit of analysis: market, market-day, trade, user, post, event, etc.
   - Map constructs to variables before choosing statistics.

2. **Classify variables**
   - Dependent variable: outcome to explain.
   - Independent variables: main explanatory factors.
   - Mediator: mechanism between X and Y.
   - Moderator: condition changing the X-Y relation.
   - Controls: plausible confounders, not post-treatment variables.

3. **Choose the minimal valid model**
   - Use descriptive statistics and plots before regression.
   - Use OLS for continuous outcomes such as Brier Score.
   - Use logistic regression for binary outcomes such as correct/incorrect.
   - Use fixed effects when category/time heterogeneity matters.
   - Use interaction terms for moderation.
   - Treat mediation as exploratory unless timing and assumptions are credible.

4. **Run correctness checks**
   - Validate outcome coding.
   - Confirm probability variables are in `[0, 1]`.
   - Confirm lower Brier/Log Loss means better prediction.
   - Check missingness, duplicates, low-volume markets, and category balance.
   - Avoid historical order-book dependence unless the dataset actually supports it.

5. **Explain results conservatively**
   - Say “associated with”, “predicts”, “is related to”, or “helps explain”.
   - Do not say “causes” unless identification is explicit.
   - Interpret coefficient signs relative to the dependent variable direction.

## Prediction-Market CSS Pattern

For Polymarket or prediction-market studies, prefer this baseline:

```text
BrierScore_i =
β0 + β1 log(Volume_i)
   + β2 Liquidity_i
   + β3 InitialUncertainty_i
   + β4 Duration_i
   + CategoryFE_i
   + ε_i
```

Recommended constructs:

- **Theory**: market participation may improve information aggregation, but noisy crowd participation can weaken accuracy.
- **Unit**: resolved binary market.
- **DV**: Brier Score or Log Loss.
- **IVs**: log volume, liquidity, trade count.
- **Mediator**: price convergence, if historical prices are reliable.
- **Moderator**: initial uncertainty or event category.
- **Controls**: duration, initial price, category fixed effects, resolved month/year.

## Resources

- Read `references/methods-guide.md` when designing or auditing variables, models, and robustness checks.
- Run `scripts/prediction_market_quant_check.py` when a CSV dataset exists and you need deterministic validation plus derived Brier/LogLoss/convergence columns.


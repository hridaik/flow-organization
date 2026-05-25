# CONTEXT.md

## Project context
This repo implements the first simulation check for a theoretical biology project on current-corrected conditional dependence and flow-supported functional organization.

The key identity is

```math
J - D H = partial v.
```

For Gaussian OU systems,

```math
H=-Q, Q=Sigma^{-1}, partial v = A + DQ.
```

The scientific question is not whether the identity holds. It must hold under the assumptions. The question is whether changing current geometry under fixed direct-coupling support changes the stationary conditional-dependence organization in a nontrivial and interpretable way.

## Reasoning notes

## 2026-05-25 — Phase 4 — Development-grid figure choices

**Expectation:**

A technically informed reader would expect the main figure to document any
visualization choices that could otherwise make the effect look easier to see,
especially matrix color scales and the threshold used for graph panels.

**Observed result:**

The Phase 4 figure was built from the saved Phase 3 development sweep only:
`n=8`, `g=1.0`, `alpha={1,5,20}`. Matrix heatmaps use one symmetric color scale
per matrix family across all alpha values: `Omega` uses limit `3.129906331290195`
and `R` uses limit `0.6936427807869024`. The graph panel uses `tau=0.06`, chosen
as the middle value of the existing threshold grid, not as a tuned threshold.

**Gap or surprise:**

This is not a full-sweep paper figure because the full Phase 3 sweep has not been
run. There was no unexpected numerical behavior in the figure construction.

**Interpretation:**

The figure is legitimate as a development-grid visualization because it uses
saved analytic outputs and preserves the model, grid, thresholds, and metric
definitions. The visual graph panel remains secondary to the continuous metrics.

**Implication for next step:**

Do not treat this as the final full-sweep main figure. A full-sweep run still
requires a checkpoint, and any later final figure should be regenerated from the
approved full-sweep outputs.

Use this format when needed:

## YYYY-MM-DD — Phase N — Topic

**Expectation:**

**Observed result:**

**Gap or surprise:**

**Interpretation:**

**Implication for next step:**

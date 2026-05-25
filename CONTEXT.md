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

## 2026-05-25 — Phase 5 — Development-grid overlap evidence

**Expectation:**

A technically informed reader would expect overlap and blanket claims to use the
predeclared definitions from `task.md`, avoid threshold tuning, and report whether
the result is stable across the saved threshold grid rather than relying on one
threshold.

**Observed result:**

The Phase 5 analysis used only saved Phase 3 development-sweep outputs. Candidate
blanket windows were fixed before inspecting Phase 5 results as all contiguous
middle blanket blocks of width 1 or 2 with nonempty left `mu` and right `eta`
blocks. Mean `nBI` increased across alpha:
`4.85766184322e-05 -> 0.000338119090699 -> 0.00153865287818`.
Mean overlap across thresholds increased:
`0.775 -> 0.875 -> 0.9`.
The comparison variable `S_cur` also increased:
`0.0717906311866 -> 0.36379528672 -> 1.61158283567`.
The fixed classification rule labeled the development-grid evidence as strong.

**Gap or surprise:**

The result is positive on the development grid, but this is not yet a full-sweep
overlap result. No metric definition, blanket-selection rule, normalization, or
thresholding scheme was changed after seeing the result.

**Interpretation:**

Within the approved dev grid, increasing current geometry is accompanied by
increasing normalized blanket-index signal and high, mildly increasing
multi-membership overlap across the full threshold grid. This is strong
development-grid evidence for overlap under the predeclared rule.

**Implication for next step:**

Do not generalize this classification beyond the dev grid without checkpointed
full-sweep analysis. If the supervisor wants the paper-level Phase 5 claim, rerun
the same Phase 5 code on approved full-sweep outputs after the full sweep exists.

Use this format when needed:

## YYYY-MM-DD — Phase N — Topic

**Expectation:**

**Observed result:**

**Gap or surprise:**

**Interpretation:**

**Implication for next step:**

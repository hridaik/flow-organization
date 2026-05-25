# DEVIATIONS.md

Use this format:

## YYYY-MM-DD — Phase N — Short title

**Deviation:**

**Why it was necessary for scientific validity:**

**What downstream interpretation it affects:**

**Approved by human?** yes/no

## 2026-05-25 — Phase 4 — Development-sweep main figure

**Deviation:**

Phase 4 figure construction was performed from the saved Phase 3 development sweep
only (`n=8`, `g=1.0`, `alpha={1,5,20}`), before running the full Phase 3 sweep.

**Why it was necessary for scientific validity:**

The human explicitly requested Phase 4 only using the successful development-sweep
parameterization, and also explicitly prohibited changing the model, thresholds, or
sweep grid. Building from saved outputs avoids unapproved compute increases and
does not tune model definitions or thresholds.

**What downstream interpretation it affects:**

The resulting figure set is a development-grid main figure, not the final
full-sweep figure required for broad Phase 3/Phase 4 completion. It supports the
visual and quantitative pattern on the dev grid only.

**Approved by human?** yes

## 2026-05-25 — Phase 5 — Development-sweep overlap analysis

**Deviation:**

Phase 5 approximate blanket / overlap analysis was performed from the saved Phase
3 development sweep only (`n=8`, `g=1.0`, `alpha={1,5,20}`), before running the
full Phase 3 sweep.

**Why it was necessary for scientific validity:**

The human explicitly requested Phase 5 only on the same saved development-sweep
outputs and prohibited changes to the model, sweep grid, Phase 4 figure logic,
overlap metric, blanket-selection rule, or thresholding scheme. This preserves the
existing data-generating setup and avoids an unapproved compute increase.

**What downstream interpretation it affects:**

The resulting strong overlap classification applies only to the development grid.
It should not be presented as full-sweep evidence until the full Phase 3 sweep and
any regenerated final figures/analyses are approved and completed.

**Approved by human?** yes

## 2026-05-25 — Phase 6 — Development-sweep nulls and sampling controls

**Deviation:**

Phase 6 null, threshold-stability, and finite-sample controls were performed using
the saved Phase 3 development sweep only (`n=8`, `g=1.0`, `alpha={1,5,20}`),
before running the full Phase 3 sweep.

**Why it was necessary for scientific validity:**

The human explicitly requested Phase 6 on the existing development-grid outputs
with fixed checkpoint-approved finite-sample settings. The reversible control and
finite-sample settings were fixed before execution, and the threshold grid and
Phase 5 overlap outputs were reused unchanged.

**What downstream interpretation it affects:**

The null and finite-sample checks validate the development-grid pipeline only.
They do not replace full-sweep controls if the full Phase 3 sweep is later run.

**Approved by human?** yes

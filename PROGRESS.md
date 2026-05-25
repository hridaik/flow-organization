# PROGRESS.md

## Current phase
Phase 4 — Development-grid main figure set complete. Full sweep not run; checkpoint required before full sweep.

## What has passed
- Phase 0 scaffold remains complete.
- Phase 1 three-node analytic check remains passing:
  `python -m unittest tests.test_stage1_three_node_check`
- Implemented Phase 2 reusable OU cascade engine functions:
  `make_feedforward_A`, `make_drive_D`, `stationary_covariance`, `precision`,
  `current_jacobian`, `partial_correlation`, `nonlocal_mask`, `offlocal_norm`,
  and `summary_metrics`.
- Added tests in `tests/test_stage2_ou_engine.py`.
- Phase 2 unit tests passed:
  `python -m unittest tests.test_stage2_ou_engine`
- Ran only the approved Phase 2 diagnostic:
  `python scripts/stage2_ou_engine.py`
- Key diagnostics for `n=8`, `g=1.0`, `alpha=1.0`:
  - A support nonzeros: `15`
  - Lyapunov residual Frobenius norm: `0.000e+00`
  - Sigma min eigenvalue: `0.516450260746`
  - Q symmetry residual Frobenius norm: `3.542e-16`
  - R symmetry residual Frobenius norm: `3.520e-16`
  - Omega identity residual Frobenius norm: `0.000e+00`
  - Nonlocal ordered pairs: `42`
  - `S_stat = 0.0715970257287`
  - `S_cur = 0.0717906311866`
- Implemented and ran only the Phase 3 development sweep:
  `n={8}`, `g={1.0}`, `alpha={1,5,20}`.
- Saved development sweep outputs:
  - `results/data/stage3_dev_sweep_summary.csv`
  - `results/data/stage3_dev_sweep_edge_counts.csv`
  - `results/data/stage3_dev_sweep_arrays.npz`
  - `results/data/stage3_dev_sweep_metadata.json`
  - `results/figures/stage3_dev_continuous_metrics.png`
  - `results/figures/stage3_dev_continuous_metrics.pdf`
- Phase 3 development sweep diagnostics:
  - `alpha=1`: `S_stat=0.0715970257287`, `S_cur=0.0717906311866`,
    Lyapunov residual `0.000e+00`, Sigma min eigenvalue `0.516450260746`
  - `alpha=5`: `S_stat=0.192746936518`, `S_cur=0.36379528672`,
    Lyapunov residual `0.000e+00`, Sigma min eigenvalue `0.523118577936`
  - `alpha=20`: `S_stat=0.423043081792`, `S_cur=1.61158283567`,
    Lyapunov residual `0.000e+00`, Sigma min eigenvalue `0.526101835738`
- Continuous metrics changed across alpha in the development sweep.
- A support was checked unchanged across alpha.
- Built the Phase 4 development-grid main figure set from saved Phase 3 outputs only.
- Saved Phase 4 outputs:
  - `results/figures/main_figure_phase4_dev.png`
  - `results/figures/main_figure_phase4_dev.pdf`
  - `results/figures/main_figure_threshold_stability_phase4_dev.png`
  - `results/figures/main_figure_threshold_stability_phase4_dev.pdf`
  - `results/figures/main_figure_caption.md`
  - `results/data/stage4_main_figure_data.npz`
  - `results/data/stage4_main_figure_metadata.json`
- Phase 4 figure choices:
  - No model, grid, threshold-grid, or saved simulation outputs changed.
  - Graph panel uses `tau=0.06`, the middle value of the existing threshold grid.
  - `Omega` heatmaps use a fixed symmetric color scale with limit `3.129906331290195`.
  - `R` heatmaps use a fixed symmetric color scale with limit `0.6936427807869024`.
- Verified Phase 4 script:
  `python scripts/stage4_main_figure.py`
- Regression tests passed:
  `python -m unittest tests.test_stage2_ou_engine tests.test_stage1_three_node_check`

## Current blocker
No technical blocker for the development-grid Phase 4 figure set. The full Phase 3 sweep has not been run and still requires a checkpoint before execution.

## Exact next action
Wait for human review. Before running the full Phase 3 sweep, issue a checkpoint request with the development-sweep diagnostics and wait for explicit human go-ahead. Do not start Phase 5 until the supervisor decides whether the development-grid figure is sufficient or whether a full-sweep figure is required.

## Supervisor notes
The full Phase 3 sweep was not run. The Phase 4 figure set is explicitly a development-grid figure produced at human request; this deviation is recorded in `DEVIATIONS.md`. The thresholded graph panel is secondary to the continuous metrics `S_stat` and `S_cur`. Thresholded nonlocal edge counts are defined in metadata as unique unordered pairs with `|i-j|>1` and `|R_ij|>tau`.

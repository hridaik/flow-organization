# PROGRESS.md

## Current phase
Phase 3 — Development sweep complete. Full sweep not run; checkpoint required before full sweep.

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

## Current blocker
No technical blocker for the Phase 3 development sweep. `pytest` is not installed in the current environment, so tests were run with the standard-library `unittest` runner.

## Exact next action
Before running the full Phase 3 sweep, issue a checkpoint request with the development-sweep diagnostics and wait for explicit human go-ahead.

## Supervisor notes
The full Phase 3 sweep was not run. The thresholded edge count output is recorded as a diagnostic only; the current evidence is the continuous metrics `S_stat` and `S_cur`. Thresholded nonlocal edge counts are defined in metadata as unique unordered pairs with `|i-j|>1` and `|R_ij|>tau`.

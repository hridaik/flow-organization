# PROGRESS.md

## Current phase
Phase 6 — Development-grid nulls and finite-sample controls complete. Full sweep not run; checkpoint required before full sweep.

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
- Implemented Phase 5 approximate blanket / overlap analysis from saved dev-sweep
  outputs only.
- Predeclared Phase 5 candidate-window rule:
  all contiguous middle blanket blocks of width 1 or 2 with nonempty left `mu`
  and right `eta` blocks.
- Phase 5 definitions used unchanged from `task.md`:
  - `BI(mu, eta | b) = ||Q_mu,eta||_F^2`
  - `nBI(mu, eta | b) = ||R_mu,eta||_F^2 / (|mu||eta|)`
  - `Overlap(alpha,tau) = (1/n) sum_j 1[m_j(alpha,tau) >= 2]`
- Saved Phase 5 outputs:
  - `results/data/stage5_dev_nbi_windows.csv`
  - `results/data/stage5_dev_overlap_by_threshold.csv`
  - `results/data/stage5_dev_multi_membership_counts.csv`
  - `results/data/stage5_overlap_analysis_data.npz`
  - `results/data/stage5_overlap_analysis_metadata.json`
  - `results/figures/stage5_dev_nbi_heatmap.png`
  - `results/figures/stage5_dev_nbi_heatmap.pdf`
  - `results/figures/stage5_dev_overlap_threshold_stability.png`
  - `results/figures/stage5_dev_overlap_threshold_stability.pdf`
  - `results/figures/stage5_dev_overlap_vs_scur.png`
  - `results/figures/stage5_dev_overlap_vs_scur.pdf`
- Phase 5 diagnostics:
  - `alpha=1`: mean `nBI=4.85766184322e-05`,
    max `nBI=0.000126389416377`, mean overlap across thresholds `0.775`,
    `S_cur=0.0717906311866`
  - `alpha=5`: mean `nBI=0.000338119090699`,
    max `nBI=0.00259403383375`, mean overlap across thresholds `0.875`,
    `S_cur=0.36379528672`
  - `alpha=20`: mean `nBI=0.00153865287818`,
    max `nBI=0.0111567703509`, mean overlap across thresholds `0.9`,
    `S_cur=1.61158283567`
- Phase 5 outcome classification: strong development-grid overlap evidence.
- Verification passed:
  `python -m unittest tests.test_stage5_overlap_analysis tests.test_stage2_ou_engine tests.test_stage1_three_node_check`
- Phase 5 script passed:
  `python scripts/stage5_overlap_analysis.py`
- Implemented Phase 6 reversible/null, threshold-stability, and finite-sample
  checks using the saved development-grid outputs only.
- Fixed Phase 6 settings used exactly as checkpoint-approved:
  `h=0.25`, `dt=0.01`, burn-in `2000` steps, sample lengths
  `{2000,10000,50000}`, seeds `{0,1,2}`, and alphas `{1,5,20}`.
- Reversible symmetric OU control passed:
  - `||Omega||_F = 3.913795364775038e-15`
  - `||Q + A_rev||_F = 3.913795364775038e-15`
  - Lyapunov residual Frobenius norm `6.702317883025072e-15`
- Threshold-stability verification used saved Phase 5 overlap outputs and the
  unchanged threshold grid `{0.02,0.04,0.06,0.08,0.10}`.
  Final-minus-initial overlap was positive at every threshold:
  `[0.125, 0.125, 0.125, 0.125, 0.125]`.
- Finite-sample median relative errors improved from `2000` to `50000` sample
  steps for every dev-grid alpha:
  - `alpha=1`: `Q 1.02453073072 -> 0.0861992613663`,
    `Omega 1.78906630065 -> 0.150523736407`
  - `alpha=5`: `Q 0.803200274026 -> 0.0839386386686`,
    `Omega 1.18620554835 -> 0.130108058231`
  - `alpha=20`: `Q 0.650150058439 -> 0.0776152515988`,
    `Omega 0.723452888577 -> 0.114163133492`
- Saved Phase 6 outputs:
  - `results/data/stage6_reversible_control_summary.csv`
  - `results/data/stage6_threshold_stability_summary.csv`
  - `results/data/stage6_finite_sample_errors.csv`
  - `results/data/stage6_finite_sample_error_summary.csv`
  - `results/data/stage6_nulls_and_sampling_data.npz`
  - `results/data/stage6_nulls_and_sampling_metadata.json`
  - `results/figures/stage6_reversible_control_heatmaps.png`
  - `results/figures/stage6_reversible_control_heatmaps.pdf`
  - `results/figures/stage6_threshold_stability_check.png`
  - `results/figures/stage6_threshold_stability_check.pdf`
  - `results/figures/stage6_finite_sample_errors.png`
  - `results/figures/stage6_finite_sample_errors.pdf`
- Verification passed:
  `python -m unittest tests.test_stage6_nulls_and_sampling tests.test_stage5_overlap_analysis tests.test_stage2_ou_engine tests.test_stage1_three_node_check`
- Phase 6 script passed:
  `python scripts/stage6_nulls_and_sampling.py`

## Current blocker
No technical blocker for the development-grid Phase 6 controls. The full Phase 3 sweep has not been run and still requires a checkpoint before execution.

## Exact next action
Wait for human review. Before running the full Phase 3 sweep, issue a checkpoint request with the development-sweep and control diagnostics and wait for explicit human go-ahead. Do not begin Phase 7 without explicit human approval.

## Supervisor notes
The full Phase 3 sweep was not run. The Phase 4 figure set, Phase 5 overlap analysis, and Phase 6 controls are explicitly development-grid outputs produced at human request; these deviations are recorded in `DEVIATIONS.md`. The positive Phase 5 classification and Phase 6 controls should be interpreted as dev-grid evidence only.

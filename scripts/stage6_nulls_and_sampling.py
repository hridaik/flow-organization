"""Run Phase 6 nulls, threshold stability, and finite-sample controls."""

from __future__ import annotations

import csv
import json
import os
from pathlib import Path
import sys

os.environ.setdefault("MPLCONFIGDIR", "/tmp/flow_organization_matplotlib_cache")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.ou_model import (
    current_jacobian,
    lyapunov_residual,
    make_drive_D,
    make_feedforward_A,
    precision,
    stationary_covariance,
)

DATA_DIR = REPO_ROOT / "results" / "data"
FIGURE_DIR = REPO_ROOT / "results" / "figures"

STAGE3_ARRAYS = DATA_DIR / "stage3_dev_sweep_arrays.npz"
STAGE5_OVERLAP_CSV = DATA_DIR / "stage5_dev_overlap_by_threshold.csv"
STAGE5_METADATA = DATA_DIR / "stage5_overlap_analysis_metadata.json"

REVERSIBLE_CSV = DATA_DIR / "stage6_reversible_control_summary.csv"
THRESHOLD_STABILITY_CSV = DATA_DIR / "stage6_threshold_stability_summary.csv"
FINITE_SAMPLE_CSV = DATA_DIR / "stage6_finite_sample_errors.csv"
FINITE_SAMPLE_SUMMARY_CSV = DATA_DIR / "stage6_finite_sample_error_summary.csv"
SOURCE_NPZ = DATA_DIR / "stage6_nulls_and_sampling_data.npz"
SOURCE_JSON = DATA_DIR / "stage6_nulls_and_sampling_metadata.json"

REVERSIBLE_FIG_PNG = FIGURE_DIR / "stage6_reversible_control_heatmaps.png"
REVERSIBLE_FIG_PDF = FIGURE_DIR / "stage6_reversible_control_heatmaps.pdf"
THRESHOLD_FIG_PNG = FIGURE_DIR / "stage6_threshold_stability_check.png"
THRESHOLD_FIG_PDF = FIGURE_DIR / "stage6_threshold_stability_check.pdf"
FINITE_SAMPLE_FIG_PNG = FIGURE_DIR / "stage6_finite_sample_errors.png"
FINITE_SAMPLE_FIG_PDF = FIGURE_DIR / "stage6_finite_sample_errors.pdf"

N = 8
G = 1.0
ALPHAS = (1.0, 5.0, 20.0)
THRESHOLDS = (0.02, 0.04, 0.06, 0.08, 0.10)

H_REVERSIBLE = 0.25
DT = 0.01
BURN_IN_STEPS = 2000
SAMPLE_STEPS = (2000, 10000, 50000)
SEEDS = (0, 1, 2)

TOL = 1e-10


def make_symmetric_shift_A(n: int, h: float) -> np.ndarray:
    """Return A_rev = -I + h(S+S^T), with nearest-neighbor shift S."""
    if h >= 0.5:
        raise ValueError("h must be less than 1/2")
    S = np.zeros((n, n))
    for i in range(n - 1):
        S[i, i + 1] = 1.0
    return -np.eye(n) + h * (S + S.T)


def _load_dev_grid() -> dict[str, np.ndarray]:
    data = np.load(STAGE3_ARRAYS)
    alphas = data["alphas"]
    thresholds = data["thresholds"]
    if not np.allclose(alphas, np.array(ALPHAS), rtol=0.0, atol=0.0):
        raise AssertionError(f"Unexpected dev-grid alphas: {alphas}")
    if not np.allclose(thresholds, np.array(THRESHOLDS), rtol=0.0, atol=0.0):
        raise AssertionError(f"Unexpected threshold grid: {thresholds}")
    return {
        "alphas": alphas,
        "thresholds": thresholds,
        "Q": data["Q"],
        "Omega": data["Omega"],
    }


def _run_reversible_control() -> dict[str, object]:
    A_rev = make_symmetric_shift_A(N, H_REVERSIBLE)
    D = np.eye(N)
    Sigma = stationary_covariance(A_rev, D)
    Q = precision(Sigma)
    Omega = current_jacobian(A_rev, D, Q)
    expected_Q = -A_rev
    residual = lyapunov_residual(A_rev, Sigma, D)

    summary = {
        "n": N,
        "h": H_REVERSIBLE,
        "lyapunov_residual_fro": float(np.linalg.norm(residual, ord="fro")),
        "sigma_min_eig": float(np.linalg.eigvalsh(Sigma).min()),
        "q_expected_residual_fro": float(np.linalg.norm(Q - expected_Q, ord="fro")),
        "omega_fro": float(np.linalg.norm(Omega, ord="fro")),
    }
    if summary["omega_fro"] >= TOL:
        raise AssertionError(
            f"Reversible control failed: ||Omega||_F={summary['omega_fro']:.3e}"
        )
    return {
        "A": A_rev,
        "D": D,
        "Sigma": Sigma,
        "Q": Q,
        "expected_Q": expected_Q,
        "Omega": Omega,
        "summary": summary,
    }


def _load_threshold_stability() -> tuple[list[dict[str, float]], np.ndarray]:
    metadata = json.loads(STAGE5_METADATA.read_text())
    if metadata["threshold_grid"] != list(THRESHOLDS):
        raise AssertionError(f"Unexpected Phase 5 threshold grid: {metadata['threshold_grid']}")

    rows: list[dict[str, float]] = []
    with STAGE5_OVERLAP_CSV.open(newline="") as f:
        for row in csv.DictReader(f):
            rows.append({key: float(value) for key, value in row.items()})

    overlap = np.zeros((len(ALPHAS), len(THRESHOLDS)))
    for row in rows:
        alpha_idx = ALPHAS.index(row["alpha"])
        tau_idx = THRESHOLDS.index(row["tau"])
        overlap[alpha_idx, tau_idx] = row["overlap_fraction"]

    improvements = overlap[-1] - overlap[0]
    if int(np.count_nonzero(improvements > 0.0)) < 3:
        raise AssertionError(
            "Threshold stability failed: final-alpha overlap does not increase "
            "over initial alpha for at least three thresholds"
        )
    return rows, overlap


def _simulate_ou_samples(
    A: np.ndarray,
    D: np.ndarray,
    sample_steps: int,
    seed: int,
) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = A.shape[0]
    x = np.zeros(n)
    noise_scale = np.sqrt(2.0 * np.diag(D) * DT)
    total_steps = BURN_IN_STEPS + sample_steps
    samples = np.empty((sample_steps, n))

    for step in range(total_steps):
        x = x + DT * (A @ x) + noise_scale * rng.standard_normal(n)
        if step >= BURN_IN_STEPS:
            samples[step - BURN_IN_STEPS] = x
    return samples


def _estimate_from_samples(samples: np.ndarray) -> np.ndarray:
    centered = samples - samples.mean(axis=0, keepdims=True)
    return centered.T @ centered / (samples.shape[0] - 1)


def _relative_error(estimate: np.ndarray, target: np.ndarray) -> float:
    return float(np.linalg.norm(estimate - target, ord="fro") / np.linalg.norm(target, ord="fro"))


def _run_finite_sample_checks(dev_grid: dict[str, np.ndarray]) -> tuple[list[dict[str, float]], list[dict[str, float]]]:
    rows: list[dict[str, float]] = []
    summary_rows: list[dict[str, float]] = []

    for alpha_idx, alpha in enumerate(ALPHAS):
        A = make_feedforward_A(N, G)
        D = make_drive_D(N, alpha)
        target_Q = dev_grid["Q"][alpha_idx]
        target_Omega = dev_grid["Omega"][alpha_idx]

        for sample_steps in SAMPLE_STEPS:
            q_errors = []
            omega_errors = []
            for seed in SEEDS:
                samples = _simulate_ou_samples(A, D, sample_steps, seed)
                Sigma_hat = _estimate_from_samples(samples)
                Q_hat = precision(Sigma_hat)
                Omega_hat = current_jacobian(A, D, Q_hat)
                q_error = _relative_error(Q_hat, target_Q)
                omega_error = _relative_error(Omega_hat, target_Omega)
                q_errors.append(q_error)
                omega_errors.append(omega_error)
                rows.append(
                    {
                        "alpha": alpha,
                        "sample_steps": sample_steps,
                        "seed": seed,
                        "q_relative_error": q_error,
                        "omega_relative_error": omega_error,
                        "sigma_hat_min_eig": float(np.linalg.eigvalsh(Sigma_hat).min()),
                    }
                )

            summary_rows.append(
                {
                    "alpha": alpha,
                    "sample_steps": float(sample_steps),
                    "q_median_relative_error": float(np.median(q_errors)),
                    "q_mean_relative_error": float(np.mean(q_errors)),
                    "omega_median_relative_error": float(np.median(omega_errors)),
                    "omega_mean_relative_error": float(np.mean(omega_errors)),
                }
            )

    _assert_finite_sample_improvement(summary_rows)
    return rows, summary_rows


def _assert_finite_sample_improvement(summary_rows: list[dict[str, float]]) -> None:
    for alpha in ALPHAS:
        alpha_rows = [row for row in summary_rows if row["alpha"] == alpha]
        alpha_rows.sort(key=lambda row: row["sample_steps"])
        q_initial = alpha_rows[0]["q_median_relative_error"]
        q_final = alpha_rows[-1]["q_median_relative_error"]
        omega_initial = alpha_rows[0]["omega_median_relative_error"]
        omega_final = alpha_rows[-1]["omega_median_relative_error"]
        if not (q_final < q_initial and omega_final < omega_initial):
            raise AssertionError(
                "Finite-sample errors did not improve from shortest to longest "
                f"sample length for alpha={alpha}: "
                f"Q {q_initial:.6g}->{q_final:.6g}, "
                f"Omega {omega_initial:.6g}->{omega_final:.6g}"
            )


def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _plot_reversible(reversible: dict[str, object]) -> None:
    matrices = [
        ("A_rev", reversible["A"], float(np.max(np.abs(reversible["A"])))),
        ("Q", reversible["Q"], float(np.max(np.abs(reversible["Q"])))),
        ("Omega", reversible["Omega"], max(float(np.max(np.abs(reversible["Omega"]))), 1e-12)),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(8.8, 2.8), constrained_layout=True)
    for ax, (title, matrix, limit) in zip(axes, matrices):
        image = ax.imshow(matrix, cmap="coolwarm", vmin=-limit, vmax=limit)
        ax.set_title(title)
        ax.set_xticks(range(N))
        ax.set_yticks(range(N))
        ax.set_xticklabels(range(1, N + 1), fontsize=6)
        ax.set_yticklabels(range(1, N + 1), fontsize=6)
        ax.tick_params(length=0)
        fig.colorbar(image, ax=ax, shrink=0.75)
    fig.suptitle("Phase 6 reversible symmetric OU control")
    fig.savefig(REVERSIBLE_FIG_PNG, dpi=220)
    fig.savefig(REVERSIBLE_FIG_PDF)
    plt.close(fig)


def _plot_threshold_stability(overlap: np.ndarray) -> None:
    fig, ax = plt.subplots(figsize=(6.4, 3.8), constrained_layout=True)
    for alpha_idx, alpha in enumerate(ALPHAS):
        ax.plot(THRESHOLDS, overlap[alpha_idx], marker="o", linewidth=1.8, label=f"alpha={alpha:g}")
    ax.set_xlabel("tau")
    ax.set_ylabel("Overlap(alpha,tau)")
    ax.set_ylim(-0.03, 1.03)
    ax.set_title("Phase 6 threshold-stability verification")
    ax.grid(True, color="#dddddd", linewidth=0.8)
    ax.legend(frameon=False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.savefig(THRESHOLD_FIG_PNG, dpi=220)
    fig.savefig(THRESHOLD_FIG_PDF)
    plt.close(fig)


def _plot_finite_sample(summary_rows: list[dict[str, float]]) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(8.8, 3.6), constrained_layout=True)
    for alpha in ALPHAS:
        rows = [row for row in summary_rows if row["alpha"] == alpha]
        rows.sort(key=lambda row: row["sample_steps"])
        x = [row["sample_steps"] for row in rows]
        q = [row["q_median_relative_error"] for row in rows]
        omega = [row["omega_median_relative_error"] for row in rows]
        axes[0].plot(x, q, marker="o", linewidth=1.8, label=f"alpha={alpha:g}")
        axes[1].plot(x, omega, marker="o", linewidth=1.8, label=f"alpha={alpha:g}")
    axes[0].set_title("Q finite-sample error")
    axes[1].set_title("Omega finite-sample error")
    for ax in axes:
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlabel("sample steps")
        ax.set_ylabel("median relative Frobenius error")
        ax.grid(True, color="#dddddd", linewidth=0.8)
        ax.legend(frameon=False)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    fig.savefig(FINITE_SAMPLE_FIG_PNG, dpi=220)
    fig.savefig(FINITE_SAMPLE_FIG_PDF)
    plt.close(fig)


def _write_outputs(
    reversible: dict[str, object],
    threshold_rows: list[dict[str, float]],
    threshold_overlap: np.ndarray,
    finite_rows: list[dict[str, float]],
    finite_summary_rows: list[dict[str, float]],
) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)

    _write_csv(REVERSIBLE_CSV, [reversible["summary"]])
    _write_csv(THRESHOLD_STABILITY_CSV, threshold_rows)
    _write_csv(FINITE_SAMPLE_CSV, finite_rows)
    _write_csv(FINITE_SAMPLE_SUMMARY_CSV, finite_summary_rows)

    np.savez_compressed(
        SOURCE_NPZ,
        reversible_A=reversible["A"],
        reversible_Q=reversible["Q"],
        reversible_Omega=reversible["Omega"],
        threshold_overlap=threshold_overlap,
        alphas=np.array(ALPHAS, dtype=float),
        thresholds=np.array(THRESHOLDS, dtype=float),
        sample_steps=np.array(SAMPLE_STEPS, dtype=int),
        seeds=np.array(SEEDS, dtype=int),
    )

    metadata = {
        "phase": "Phase 6 nulls and finite-sample controls",
        "uses_saved_dev_grid": True,
        "model_or_metric_changed": False,
        "reversible_control": {
            "h": H_REVERSIBLE,
            "criterion": "||Omega||_F < 1e-10",
            "omega_fro": reversible["summary"]["omega_fro"],
        },
        "threshold_grid": list(THRESHOLDS),
        "threshold_stability_source": str(STAGE5_OVERLAP_CSV.relative_to(REPO_ROOT)),
        "finite_sample": {
            "dt": DT,
            "burn_in_steps": BURN_IN_STEPS,
            "sample_steps": list(SAMPLE_STEPS),
            "seeds": list(SEEDS),
            "estimator": "sample covariance after burn-in, Q_hat=Sigma_hat^{-1}, Omega_hat=A+D Q_hat",
            "criterion": "median relative Q and Omega errors at 50000 steps are lower than at 2000 steps for every alpha",
        },
        "outputs": {
            "reversible_csv": str(REVERSIBLE_CSV.relative_to(REPO_ROOT)),
            "threshold_stability_csv": str(THRESHOLD_STABILITY_CSV.relative_to(REPO_ROOT)),
            "finite_sample_csv": str(FINITE_SAMPLE_CSV.relative_to(REPO_ROOT)),
            "finite_sample_summary_csv": str(FINITE_SAMPLE_SUMMARY_CSV.relative_to(REPO_ROOT)),
            "source_npz": str(SOURCE_NPZ.relative_to(REPO_ROOT)),
            "reversible_fig": str(REVERSIBLE_FIG_PNG.relative_to(REPO_ROOT)),
            "threshold_fig": str(THRESHOLD_FIG_PNG.relative_to(REPO_ROOT)),
            "finite_sample_fig": str(FINITE_SAMPLE_FIG_PNG.relative_to(REPO_ROOT)),
        },
    }
    SOURCE_JSON.write_text(json.dumps(metadata, indent=2) + "\n")


def _print_summary(
    reversible: dict[str, object],
    threshold_overlap: np.ndarray,
    finite_summary_rows: list[dict[str, float]],
) -> None:
    print("Phase 6 nulls and finite-sample controls")
    print(f"reversible h: {H_REVERSIBLE}")
    print(f"reversible ||Omega||_F: {reversible['summary']['omega_fro']:.3e}")
    print("threshold overlap rows are from saved Phase 5 dev-grid outputs")
    print(f"threshold final-minus-initial: {threshold_overlap[-1] - threshold_overlap[0]}")
    print("alpha,sample_steps,q_median_relative_error,omega_median_relative_error")
    for row in finite_summary_rows:
        print(
            f"{row['alpha']:.12g},"
            f"{row['sample_steps']:.0f},"
            f"{row['q_median_relative_error']:.12g},"
            f"{row['omega_median_relative_error']:.12g}"
        )
    print(f"saved metadata: {SOURCE_JSON.relative_to(REPO_ROOT)}")
    print("PASS")


def main() -> None:
    dev_grid = _load_dev_grid()
    reversible = _run_reversible_control()
    threshold_rows, threshold_overlap = _load_threshold_stability()
    finite_rows, finite_summary_rows = _run_finite_sample_checks(dev_grid)

    _plot_reversible(reversible)
    _plot_threshold_stability(threshold_overlap)
    _plot_finite_sample(finite_summary_rows)
    _write_outputs(
        reversible,
        threshold_rows,
        threshold_overlap,
        finite_rows,
        finite_summary_rows,
    )
    _print_summary(reversible, threshold_overlap, finite_summary_rows)


if __name__ == "__main__":
    main()

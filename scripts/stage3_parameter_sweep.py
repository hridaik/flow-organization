"""Run the approved Phase 3 development sweep only."""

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

from src.metrics import nonlocal_mask, partial_correlation, summary_metrics
from src.ou_model import (
    current_jacobian,
    lyapunov_residual,
    make_drive_D,
    make_feedforward_A,
    precision,
    stationary_covariance,
)

N_VALUES = (8,)
G_VALUES = (1.0,)
ALPHAS = (1.0, 5.0, 20.0)
THRESHOLDS = (0.02, 0.04, 0.06, 0.08, 0.10)
TOL = 1e-10

DATA_DIR = REPO_ROOT / "results" / "data"
FIGURE_DIR = REPO_ROOT / "results" / "figures"
SUMMARY_CSV = DATA_DIR / "stage3_dev_sweep_summary.csv"
EDGE_COUNTS_CSV = DATA_DIR / "stage3_dev_sweep_edge_counts.csv"
ARRAYS_NPZ = DATA_DIR / "stage3_dev_sweep_arrays.npz"
METADATA_JSON = DATA_DIR / "stage3_dev_sweep_metadata.json"
PLOT_PNG = FIGURE_DIR / "stage3_dev_continuous_metrics.png"
PLOT_PDF = FIGURE_DIR / "stage3_dev_continuous_metrics.pdf"


def _thresholded_nonlocal_edge_count(R: np.ndarray, mask: np.ndarray, tau: float) -> int:
    """Count unique unordered nonlocal partial-correlation edges above tau."""
    upper_nonlocal = np.triu(mask, k=1)
    return int(np.count_nonzero((np.abs(R) > tau) & upper_nonlocal))


def _run_case(n: int, g: float, alpha: float) -> dict[str, object]:
    A = make_feedforward_A(n, g)
    D = make_drive_D(n, alpha)
    Sigma = stationary_covariance(A, D)
    Q = precision(Sigma)
    R = partial_correlation(Q)
    Omega = current_jacobian(A, D, Q)
    residual = lyapunov_residual(A, Sigma, D)
    mask = nonlocal_mask(n, radius=1)
    scores = summary_metrics(R, Omega, mask)

    diagnostics = {
        "lyapunov_residual_fro": float(np.linalg.norm(residual, ord="fro")),
        "sigma_min_eig": float(np.linalg.eigvalsh(Sigma).min()),
        "q_symmetry_fro": float(np.linalg.norm(Q - Q.T, ord="fro")),
        "r_symmetry_fro": float(np.linalg.norm(R - R.T, ord="fro")),
        "omega_identity_residual_fro": float(
            np.linalg.norm(Omega - (A + D @ Q), ord="fro")
        ),
    }

    if diagnostics["lyapunov_residual_fro"] >= TOL:
        raise AssertionError(
            f"Lyapunov residual too large for alpha={alpha}: "
            f"{diagnostics['lyapunov_residual_fro']:.3e}"
        )
    if diagnostics["sigma_min_eig"] <= 0.0:
        raise AssertionError(
            f"Sigma is not positive definite for alpha={alpha}: "
            f"min eig {diagnostics['sigma_min_eig']}"
        )
    if diagnostics["q_symmetry_fro"] >= TOL:
        raise AssertionError(
            f"Q symmetry residual too large for alpha={alpha}: "
            f"{diagnostics['q_symmetry_fro']:.3e}"
        )
    if diagnostics["r_symmetry_fro"] >= TOL:
        raise AssertionError(
            f"R symmetry residual too large for alpha={alpha}: "
            f"{diagnostics['r_symmetry_fro']:.3e}"
        )
    if diagnostics["omega_identity_residual_fro"] >= TOL:
        raise AssertionError(
            f"Omega identity residual too large for alpha={alpha}: "
            f"{diagnostics['omega_identity_residual_fro']:.3e}"
        )
    if not np.all(np.isfinite(R)):
        raise AssertionError(f"Partial correlations are not finite for alpha={alpha}")

    return {
        "n": n,
        "g": g,
        "alpha": alpha,
        "A": A,
        "D": D,
        "Sigma": Sigma,
        "Q": Q,
        "R": R,
        "Omega": Omega,
        "mask": mask,
        "S_stat": float(scores["S_stat"]),
        "S_cur": float(scores["S_cur"]),
        **diagnostics,
    }


def _write_outputs(results: list[dict[str, object]]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)

    summary_fields = [
        "n",
        "g",
        "alpha",
        "S_stat",
        "S_cur",
        "lyapunov_residual_fro",
        "sigma_min_eig",
        "q_symmetry_fro",
        "r_symmetry_fro",
        "omega_identity_residual_fro",
    ]
    with SUMMARY_CSV.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=summary_fields)
        writer.writeheader()
        for result in results:
            writer.writerow({field: result[field] for field in summary_fields})

    with EDGE_COUNTS_CSV.open("w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "n",
                "g",
                "alpha",
                "tau",
                "thresholded_nonlocal_edges_unordered",
            ],
        )
        writer.writeheader()
        for result in results:
            for tau in THRESHOLDS:
                writer.writerow(
                    {
                        "n": result["n"],
                        "g": result["g"],
                        "alpha": result["alpha"],
                        "tau": tau,
                        "thresholded_nonlocal_edges_unordered": (
                            _thresholded_nonlocal_edge_count(
                                result["R"], result["mask"], tau
                            )
                        ),
                    }
                )

    np.savez_compressed(
        ARRAYS_NPZ,
        n_values=np.array(N_VALUES, dtype=int),
        g_values=np.array(G_VALUES, dtype=float),
        alphas=np.array([result["alpha"] for result in results], dtype=float),
        thresholds=np.array(THRESHOLDS, dtype=float),
        A=np.stack([result["A"] for result in results]),
        D=np.stack([result["D"] for result in results]),
        Sigma=np.stack([result["Sigma"] for result in results]),
        Q=np.stack([result["Q"] for result in results]),
        R=np.stack([result["R"] for result in results]),
        Omega=np.stack([result["Omega"] for result in results]),
        nonlocal_mask=results[0]["mask"],
        S_stat=np.array([result["S_stat"] for result in results], dtype=float),
        S_cur=np.array([result["S_cur"] for result in results], dtype=float),
    )

    metadata = {
        "phase": "Phase 3 development sweep",
        "grid": {
            "n": list(N_VALUES),
            "g": list(G_VALUES),
            "alpha": list(ALPHAS),
        },
        "thresholds": list(THRESHOLDS),
        "thresholded_edge_count_definition": (
            "unique unordered pairs with |i-j|>1 and |R_ij|>tau"
        ),
        "full_sweep_run": False,
        "outputs": {
            "summary_csv": str(SUMMARY_CSV.relative_to(REPO_ROOT)),
            "edge_counts_csv": str(EDGE_COUNTS_CSV.relative_to(REPO_ROOT)),
            "arrays_npz": str(ARRAYS_NPZ.relative_to(REPO_ROOT)),
            "plot_png": str(PLOT_PNG.relative_to(REPO_ROOT)),
            "plot_pdf": str(PLOT_PDF.relative_to(REPO_ROOT)),
        },
    }
    METADATA_JSON.write_text(json.dumps(metadata, indent=2) + "\n")


def _plot_continuous_metrics(results: list[dict[str, object]]) -> None:
    alphas = np.array([result["alpha"] for result in results], dtype=float)
    s_stat = np.array([result["S_stat"] for result in results], dtype=float)
    s_cur = np.array([result["S_cur"] for result in results], dtype=float)

    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.2), constrained_layout=True)

    axes[0].plot(alphas, s_stat, marker="o", color="#1f77b4", linewidth=1.8)
    axes[0].set_xscale("log")
    axes[0].set_xlabel("alpha")
    axes[0].set_ylabel("S_stat")
    axes[0].set_title("Nonlocal partial correlation")

    axes[1].plot(alphas, s_cur, marker="o", color="#d62728", linewidth=1.8)
    axes[1].set_xscale("log")
    axes[1].set_xlabel("alpha")
    axes[1].set_ylabel("S_cur")
    axes[1].set_title("Nonlocal current Jacobian")

    axes[2].plot(s_stat, s_cur, marker="o", color="#2ca02c", linewidth=1.8)
    for alpha, x, y in zip(alphas, s_stat, s_cur):
        axes[2].annotate(f"{alpha:g}", (x, y), textcoords="offset points", xytext=(4, 4))
    axes[2].set_xlabel("S_stat")
    axes[2].set_ylabel("S_cur")
    axes[2].set_title("Current vs stationary")

    for ax in axes:
        ax.grid(True, color="#dddddd", linewidth=0.8)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    fig.suptitle("Phase 3 development sweep: n=8, g=1.0")
    fig.savefig(PLOT_PNG, dpi=200)
    fig.savefig(PLOT_PDF)
    plt.close(fig)


def main() -> None:
    results: list[dict[str, object]] = []
    reference_support: np.ndarray | None = None

    for n in N_VALUES:
        for g in G_VALUES:
            for alpha in ALPHAS:
                result = _run_case(n, g, alpha)
                support = np.abs(result["A"]) > 0.0
                if reference_support is None:
                    reference_support = support
                elif not np.array_equal(support, reference_support):
                    raise AssertionError("A support changed across alpha")
                results.append(result)

    _write_outputs(results)
    _plot_continuous_metrics(results)

    print("Phase 3 development sweep")
    print(f"n values: {N_VALUES}")
    print(f"g values: {G_VALUES}")
    print(f"alpha values: {ALPHAS}")
    print("full sweep run: False")
    print(f"saved summary: {SUMMARY_CSV.relative_to(REPO_ROOT)}")
    print(f"saved edge counts: {EDGE_COUNTS_CSV.relative_to(REPO_ROOT)}")
    print(f"saved arrays: {ARRAYS_NPZ.relative_to(REPO_ROOT)}")
    print(f"saved plot png: {PLOT_PNG.relative_to(REPO_ROOT)}")
    print(f"saved plot pdf: {PLOT_PDF.relative_to(REPO_ROOT)}")
    print("alpha,S_stat,S_cur,lyapunov_residual_fro,sigma_min_eig")
    for result in results:
        print(
            f"{result['alpha']:.12g},"
            f"{result['S_stat']:.12g},"
            f"{result['S_cur']:.12g},"
            f"{result['lyapunov_residual_fro']:.3e},"
            f"{result['sigma_min_eig']:.12g}"
        )
    print("PASS")


if __name__ == "__main__":
    main()

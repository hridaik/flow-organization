"""Run Phase 5 approximate blanket/overlap analysis on saved dev-sweep outputs."""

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

from src.metrics import (
    blanket_index,
    contiguous_tripartition_windows,
    multi_membership_counts,
    normalized_blanket_index,
    overlap_fraction,
)

DATA_DIR = REPO_ROOT / "results" / "data"
FIGURE_DIR = REPO_ROOT / "results" / "figures"

STAGE3_ARRAYS = DATA_DIR / "stage3_dev_sweep_arrays.npz"
STAGE3_METADATA = DATA_DIR / "stage3_dev_sweep_metadata.json"

NBI_CSV = DATA_DIR / "stage5_dev_nbi_windows.csv"
OVERLAP_CSV = DATA_DIR / "stage5_dev_overlap_by_threshold.csv"
MULTI_COUNTS_CSV = DATA_DIR / "stage5_dev_multi_membership_counts.csv"
SOURCE_NPZ = DATA_DIR / "stage5_overlap_analysis_data.npz"
SOURCE_JSON = DATA_DIR / "stage5_overlap_analysis_metadata.json"

NBI_HEATMAP_PNG = FIGURE_DIR / "stage5_dev_nbi_heatmap.png"
NBI_HEATMAP_PDF = FIGURE_DIR / "stage5_dev_nbi_heatmap.pdf"
OVERLAP_STABILITY_PNG = FIGURE_DIR / "stage5_dev_overlap_threshold_stability.png"
OVERLAP_STABILITY_PDF = FIGURE_DIR / "stage5_dev_overlap_threshold_stability.pdf"
SCUR_COMPARISON_PNG = FIGURE_DIR / "stage5_dev_overlap_vs_scur.png"
SCUR_COMPARISON_PDF = FIGURE_DIR / "stage5_dev_overlap_vs_scur.pdf"

EXPECTED_N = np.array([8])
EXPECTED_G = np.array([1.0])
EXPECTED_ALPHAS = np.array([1.0, 5.0, 20.0])
EXPECTED_THRESHOLDS = np.array([0.02, 0.04, 0.06, 0.08, 0.10])
BLANKET_WIDTHS = (1, 2)


def _load_inputs() -> dict[str, object]:
    data = np.load(STAGE3_ARRAYS)
    metadata = json.loads(STAGE3_METADATA.read_text())
    n_values = data["n_values"]
    g_values = data["g_values"]
    alphas = data["alphas"]
    thresholds = data["thresholds"]

    if not np.array_equal(n_values, EXPECTED_N):
        raise AssertionError(f"Unexpected n grid: {n_values}")
    if not np.allclose(g_values, EXPECTED_G, rtol=0.0, atol=0.0):
        raise AssertionError(f"Unexpected g grid: {g_values}")
    if not np.allclose(alphas, EXPECTED_ALPHAS, rtol=0.0, atol=0.0):
        raise AssertionError(f"Unexpected alpha grid: {alphas}")
    if not np.allclose(thresholds, EXPECTED_THRESHOLDS, rtol=0.0, atol=0.0):
        raise AssertionError(f"Unexpected threshold grid: {thresholds}")
    if metadata.get("full_sweep_run") is not False:
        raise AssertionError("Phase 5 expects the saved Phase 3 development sweep only")

    return {
        "metadata": metadata,
        "n": int(n_values[0]),
        "alphas": alphas,
        "thresholds": thresholds,
        "Q": data["Q"],
        "R": data["R"],
        "S_cur": data["S_cur"],
    }


def _compute_blanket_rows(payload: dict[str, object]) -> tuple[list[dict[str, object]], np.ndarray]:
    windows = contiguous_tripartition_windows(payload["n"], BLANKET_WIDTHS)
    alphas = payload["alphas"]
    Q_stack = payload["Q"]
    R_stack = payload["R"]
    nbi_matrix = np.zeros((len(alphas), len(windows)))
    rows: list[dict[str, object]] = []

    for alpha_idx, alpha in enumerate(alphas):
        for window in windows:
            window_id = int(window["window_id"])
            mu = window["mu"]
            b = window["b"]
            eta = window["eta"]
            bi = blanket_index(Q_stack[alpha_idx], mu, eta)
            nbi = normalized_blanket_index(R_stack[alpha_idx], mu, eta)
            nbi_matrix[alpha_idx, window_id] = nbi
            rows.append(
                {
                    "alpha": float(alpha),
                    "window_id": window_id,
                    "label": window["label"],
                    "blanket_width": int(window["blanket_width"]),
                    "mu_nodes": _format_nodes(mu),
                    "b_nodes": _format_nodes(b),
                    "eta_nodes": _format_nodes(eta),
                    "mu_size": len(mu),
                    "eta_size": len(eta),
                    "BI": bi,
                    "nBI": nbi,
                }
            )
    return rows, nbi_matrix


def _compute_overlap_rows(
    payload: dict[str, object],
) -> tuple[list[dict[str, object]], list[dict[str, object]], np.ndarray, np.ndarray]:
    alphas = payload["alphas"]
    thresholds = payload["thresholds"]
    R_stack = payload["R"]
    n = payload["n"]
    overlap_matrix = np.zeros((len(alphas), len(thresholds)))
    count_tensor = np.zeros((len(alphas), len(thresholds), n), dtype=int)
    overlap_rows: list[dict[str, object]] = []
    count_rows: list[dict[str, object]] = []

    for alpha_idx, alpha in enumerate(alphas):
        for tau_idx, tau in enumerate(thresholds):
            counts = multi_membership_counts(R_stack[alpha_idx], float(tau))
            overlap = overlap_fraction(R_stack[alpha_idx], float(tau))
            overlap_matrix[alpha_idx, tau_idx] = overlap
            count_tensor[alpha_idx, tau_idx, :] = counts
            overlap_rows.append(
                {
                    "alpha": float(alpha),
                    "tau": float(tau),
                    "overlap_fraction": overlap,
                    "nodes_with_multi_membership": int(np.count_nonzero(counts >= 2)),
                    "mean_multi_membership": float(np.mean(counts)),
                    "max_multi_membership": int(np.max(counts)),
                    "S_cur": float(payload["S_cur"][alpha_idx]),
                }
            )
            for node_idx, count in enumerate(counts):
                count_rows.append(
                    {
                        "alpha": float(alpha),
                        "tau": float(tau),
                        "node": node_idx + 1,
                        "multi_membership_count": int(count),
                    }
                )
    return overlap_rows, count_rows, overlap_matrix, count_tensor


def _classify_evidence(nbi_matrix: np.ndarray, overlap_matrix: np.ndarray) -> str:
    """Classify evidence using a fixed, conservative dev-grid rule."""
    mean_nbi = nbi_matrix.mean(axis=1)
    mean_overlap = overlap_matrix.mean(axis=1)
    nbi_monotone = bool(np.all(np.diff(mean_nbi) > 0.0))
    overlap_monotone = bool(np.all(np.diff(mean_overlap) >= 0.0))
    nbi_large_change = bool(mean_nbi[-1] >= 2.0 * mean_nbi[0])
    stable_overlap_change = int(np.count_nonzero(overlap_matrix[-1] > overlap_matrix[0])) >= 3

    if nbi_monotone and overlap_monotone and nbi_large_change and stable_overlap_change:
        return "strong"
    if nbi_monotone and (nbi_large_change or stable_overlap_change):
        return "weak"
    return "negative"


def _format_nodes(indices: tuple[int, ...]) -> str:
    return " ".join(str(index + 1) for index in indices)


def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        raise ValueError(f"No rows to write for {path}")
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _plot_nbi_heatmap(
    payload: dict[str, object],
    nbi_matrix: np.ndarray,
    windows: list[dict[str, object]],
) -> None:
    fig, ax = plt.subplots(figsize=(9.0, 3.8), constrained_layout=True)
    image = ax.imshow(nbi_matrix, aspect="auto", cmap="viridis")
    ax.set_title("Phase 5 nBI for predeclared contiguous blanket windows")
    ax.set_xlabel("candidate window")
    ax.set_ylabel("alpha")
    ax.set_xticks(range(len(windows)))
    ax.set_xticklabels([window["label"] for window in windows], rotation=45, ha="right")
    ax.set_yticks(range(len(payload["alphas"])))
    ax.set_yticklabels([f"{alpha:g}" for alpha in payload["alphas"]])
    fig.colorbar(image, ax=ax, label="nBI")
    fig.savefig(NBI_HEATMAP_PNG, dpi=220)
    fig.savefig(NBI_HEATMAP_PDF)
    plt.close(fig)


def _plot_overlap_stability(payload: dict[str, object], overlap_matrix: np.ndarray) -> None:
    fig, ax = plt.subplots(figsize=(6.4, 3.8), constrained_layout=True)
    for alpha_idx, alpha in enumerate(payload["alphas"]):
        ax.plot(
            payload["thresholds"],
            overlap_matrix[alpha_idx],
            marker="o",
            linewidth=1.8,
            label=f"alpha={alpha:g}",
        )
    ax.set_xlabel("tau")
    ax.set_ylabel("Overlap(alpha,tau)")
    ax.set_ylim(-0.03, 1.03)
    ax.set_title("Phase 5 threshold stability of overlap")
    ax.grid(True, color="#dddddd", linewidth=0.8)
    ax.legend(frameon=False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.savefig(OVERLAP_STABILITY_PNG, dpi=220)
    fig.savefig(OVERLAP_STABILITY_PDF)
    plt.close(fig)


def _plot_scur_comparison(
    payload: dict[str, object],
    nbi_matrix: np.ndarray,
    overlap_matrix: np.ndarray,
) -> None:
    mean_nbi = nbi_matrix.mean(axis=1)
    mean_overlap = overlap_matrix.mean(axis=1)
    s_cur = payload["S_cur"]

    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.6), constrained_layout=True)
    axes[0].plot(s_cur, mean_nbi, marker="o", color="#1f77b4", linewidth=1.8)
    axes[0].set_xlabel("S_cur")
    axes[0].set_ylabel("mean nBI across windows")
    axes[0].set_title("nBI compared with S_cur")

    axes[1].plot(s_cur, mean_overlap, marker="o", color="#d62728", linewidth=1.8)
    axes[1].set_xlabel("S_cur")
    axes[1].set_ylabel("mean overlap across thresholds")
    axes[1].set_title("Overlap compared with S_cur")

    for ax in axes:
        for alpha, x, y in zip(payload["alphas"], s_cur, ax.lines[0].get_ydata()):
            ax.annotate(f"{alpha:g}", (x, y), textcoords="offset points", xytext=(4, 4))
        ax.grid(True, color="#dddddd", linewidth=0.8)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    fig.savefig(SCUR_COMPARISON_PNG, dpi=220)
    fig.savefig(SCUR_COMPARISON_PDF)
    plt.close(fig)


def _write_outputs(
    payload: dict[str, object],
    blanket_rows: list[dict[str, object]],
    overlap_rows: list[dict[str, object]],
    count_rows: list[dict[str, object]],
    nbi_matrix: np.ndarray,
    overlap_matrix: np.ndarray,
    count_tensor: np.ndarray,
    classification: str,
) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)

    _write_csv(NBI_CSV, blanket_rows)
    _write_csv(OVERLAP_CSV, overlap_rows)
    _write_csv(MULTI_COUNTS_CSV, count_rows)

    windows = contiguous_tripartition_windows(payload["n"], BLANKET_WIDTHS)
    np.savez_compressed(
        SOURCE_NPZ,
        alphas=payload["alphas"],
        thresholds=payload["thresholds"],
        S_cur=payload["S_cur"],
        nBI=nbi_matrix,
        overlap_fraction=overlap_matrix,
        multi_membership_counts=count_tensor,
        blanket_window_ids=np.array([window["window_id"] for window in windows], dtype=int),
        blanket_widths=np.array([window["blanket_width"] for window in windows], dtype=int),
    )

    metadata = {
        "phase": "Phase 5 approximate blanket / overlap analysis",
        "source_arrays": str(STAGE3_ARRAYS.relative_to(REPO_ROOT)),
        "model_or_grid_changed": False,
        "uses_saved_dev_sweep_only": True,
        "grid": {"n": [8], "g": [1.0], "alpha": [1.0, 5.0, 20.0]},
        "threshold_grid": [float(tau) for tau in payload["thresholds"]],
        "blanket_window_rule": (
            "all contiguous middle blanket blocks of width 1 or 2 with nonempty "
            "left mu and right eta blocks"
        ),
        "normalization": "nBI = ||R_mu,eta||_F^2 / (|mu| |eta|)",
        "overlap_definition": (
            "Overlap(alpha,tau) = n^{-1} sum_j 1[# {i: j in N_i(alpha,tau)} >= 2]"
        ),
        "classification_rule": (
            "strong if mean nBI increases monotonically, mean overlap is nondecreasing, "
            "final mean nBI is at least twice initial mean nBI, and overlap increases "
            "at final alpha for at least three thresholds; weak if mean nBI increases "
            "and either the twofold nBI change or stable overlap change holds; "
            "negative otherwise"
        ),
        "classification": classification,
        "outputs": {
            "nbi_csv": str(NBI_CSV.relative_to(REPO_ROOT)),
            "overlap_csv": str(OVERLAP_CSV.relative_to(REPO_ROOT)),
            "multi_membership_csv": str(MULTI_COUNTS_CSV.relative_to(REPO_ROOT)),
            "source_npz": str(SOURCE_NPZ.relative_to(REPO_ROOT)),
            "nbi_heatmap_png": str(NBI_HEATMAP_PNG.relative_to(REPO_ROOT)),
            "overlap_stability_png": str(OVERLAP_STABILITY_PNG.relative_to(REPO_ROOT)),
            "scur_comparison_png": str(SCUR_COMPARISON_PNG.relative_to(REPO_ROOT)),
        },
    }
    SOURCE_JSON.write_text(json.dumps(metadata, indent=2) + "\n")


def _print_summary(
    payload: dict[str, object],
    nbi_matrix: np.ndarray,
    overlap_matrix: np.ndarray,
    classification: str,
) -> None:
    mean_nbi = nbi_matrix.mean(axis=1)
    max_nbi = nbi_matrix.max(axis=1)
    mean_overlap = overlap_matrix.mean(axis=1)

    print("Phase 5 approximate blanket / overlap analysis")
    print("source: saved Phase 3 development sweep outputs")
    print("model_or_grid_changed: False")
    print("alpha,mean_nBI,max_nBI,mean_overlap_across_tau,S_cur")
    for idx, alpha in enumerate(payload["alphas"]):
        print(
            f"{alpha:.12g},"
            f"{mean_nbi[idx]:.12g},"
            f"{max_nbi[idx]:.12g},"
            f"{mean_overlap[idx]:.12g},"
            f"{payload['S_cur'][idx]:.12g}"
        )
    print(f"classification: {classification}")
    print(f"saved nBI csv: {NBI_CSV.relative_to(REPO_ROOT)}")
    print(f"saved overlap csv: {OVERLAP_CSV.relative_to(REPO_ROOT)}")
    print(f"saved source data: {SOURCE_NPZ.relative_to(REPO_ROOT)}")
    print("PASS")


def main() -> None:
    payload = _load_inputs()
    windows = contiguous_tripartition_windows(payload["n"], BLANKET_WIDTHS)
    blanket_rows, nbi_matrix = _compute_blanket_rows(payload)
    overlap_rows, count_rows, overlap_matrix, count_tensor = _compute_overlap_rows(payload)
    classification = _classify_evidence(nbi_matrix, overlap_matrix)

    _plot_nbi_heatmap(payload, nbi_matrix, windows)
    _plot_overlap_stability(payload, overlap_matrix)
    _plot_scur_comparison(payload, nbi_matrix, overlap_matrix)
    _write_outputs(
        payload,
        blanket_rows,
        overlap_rows,
        count_rows,
        nbi_matrix,
        overlap_matrix,
        count_tensor,
        classification,
    )
    _print_summary(payload, nbi_matrix, overlap_matrix, classification)


if __name__ == "__main__":
    main()

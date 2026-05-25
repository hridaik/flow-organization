"""Build the Phase 4 main figure set from saved Phase 3 dev-sweep outputs."""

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

DATA_DIR = REPO_ROOT / "results" / "data"
FIGURE_DIR = REPO_ROOT / "results" / "figures"

STAGE3_ARRAYS = DATA_DIR / "stage3_dev_sweep_arrays.npz"
STAGE3_SUMMARY = DATA_DIR / "stage3_dev_sweep_summary.csv"
STAGE3_EDGE_COUNTS = DATA_DIR / "stage3_dev_sweep_edge_counts.csv"
STAGE3_METADATA = DATA_DIR / "stage3_dev_sweep_metadata.json"

FIGURE_PNG = FIGURE_DIR / "main_figure_phase4_dev.png"
FIGURE_PDF = FIGURE_DIR / "main_figure_phase4_dev.pdf"
STABILITY_PNG = FIGURE_DIR / "main_figure_threshold_stability_phase4_dev.png"
STABILITY_PDF = FIGURE_DIR / "main_figure_threshold_stability_phase4_dev.pdf"
CAPTION_MD = FIGURE_DIR / "main_figure_caption.md"
SOURCE_NPZ = DATA_DIR / "stage4_main_figure_data.npz"
SOURCE_JSON = DATA_DIR / "stage4_main_figure_metadata.json"

EXPECTED_N = np.array([8])
EXPECTED_G = np.array([1.0])
EXPECTED_ALPHAS = np.array([1.0, 5.0, 20.0])
EXPECTED_THRESHOLDS = np.array([0.02, 0.04, 0.06, 0.08, 0.10])


def _load_stage3_outputs() -> dict[str, object]:
    if not STAGE3_ARRAYS.exists():
        raise FileNotFoundError(f"Missing saved sweep arrays: {STAGE3_ARRAYS}")
    if not STAGE3_METADATA.exists():
        raise FileNotFoundError(f"Missing saved sweep metadata: {STAGE3_METADATA}")

    data = np.load(STAGE3_ARRAYS)
    metadata = json.loads(STAGE3_METADATA.read_text())
    summary_rows = _read_summary_rows()
    edge_counts = _read_edge_counts()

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
        raise AssertionError("Phase 4 expects the saved Phase 3 development sweep only")

    A_stack = data["A"]
    reference_support = np.abs(A_stack[0]) > 0.0
    if not all(np.array_equal(np.abs(A) > 0.0, reference_support) for A in A_stack):
        raise AssertionError("A support changed across saved alpha values")

    return {
        "metadata": metadata,
        "summary_rows": summary_rows,
        "edge_counts": edge_counts,
        "n_values": n_values,
        "g_values": g_values,
        "alphas": alphas,
        "thresholds": thresholds,
        "A": A_stack,
        "D": data["D"],
        "Sigma": data["Sigma"],
        "Q": data["Q"],
        "R": data["R"],
        "Omega": data["Omega"],
        "nonlocal_mask": data["nonlocal_mask"],
        "S_stat": data["S_stat"],
        "S_cur": data["S_cur"],
    }


def _read_summary_rows() -> list[dict[str, float]]:
    with STAGE3_SUMMARY.open(newline="") as f:
        return [
            {key: float(value) for key, value in row.items()}
            for row in csv.DictReader(f)
        ]


def _read_edge_counts() -> dict[tuple[float, float], int]:
    with STAGE3_EDGE_COUNTS.open(newline="") as f:
        return {
            (float(row["alpha"]), float(row["tau"])): int(
                row["thresholded_nonlocal_edges_unordered"]
            )
            for row in csv.DictReader(f)
        }


def _selected_threshold(thresholds: np.ndarray) -> float:
    """Use the middle threshold from the pre-existing task grid."""
    return float(thresholds[len(thresholds) // 2])


def _threshold_adjacency(R: np.ndarray, tau: float) -> np.ndarray:
    adjacency = np.abs(R) > tau
    np.fill_diagonal(adjacency, False)
    return adjacency


def _draw_matrix(ax: plt.Axes, matrix: np.ndarray, title: str, cmap: str, limit: float) -> None:
    image = ax.imshow(matrix, cmap=cmap, vmin=-limit, vmax=limit)
    ax.set_title(title, fontsize=9)
    ax.set_xticks(range(matrix.shape[1]))
    ax.set_yticks(range(matrix.shape[0]))
    ax.set_xticklabels(range(1, matrix.shape[1] + 1), fontsize=6)
    ax.set_yticklabels(range(1, matrix.shape[0] + 1), fontsize=6)
    ax.tick_params(length=0)
    return image


def _draw_support(ax: plt.Axes, A: np.ndarray) -> None:
    support = np.abs(A) > 0.0
    ax.imshow(support, cmap="Greys", vmin=0, vmax=1)
    ax.set_title("A. Fixed nonzero support of A", fontsize=10)
    ax.set_xlabel("source index j")
    ax.set_ylabel("target index i")
    ax.set_xticks(range(A.shape[1]))
    ax.set_yticks(range(A.shape[0]))
    ax.set_xticklabels(range(1, A.shape[1] + 1), fontsize=7)
    ax.set_yticklabels(range(1, A.shape[0] + 1), fontsize=7)
    ax.tick_params(length=0)


def _draw_metrics(ax: plt.Axes, alphas: np.ndarray, s_stat: np.ndarray, s_cur: np.ndarray) -> None:
    ax.plot(alphas, s_stat, marker="o", color="#1f77b4", label="S_stat")
    ax.plot(alphas, s_cur, marker="s", color="#d62728", label="S_cur")
    ax.set_xscale("log")
    ax.set_xlabel("alpha")
    ax.set_ylabel("nonlocal Frobenius norm")
    ax.set_title("E. Continuous metrics", fontsize=10)
    ax.grid(True, color="#dddddd", linewidth=0.8)
    ax.legend(frameon=False, fontsize=8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def _draw_threshold_graph(ax: plt.Axes, R: np.ndarray, alpha: float, tau: float) -> None:
    n = R.shape[0]
    adjacency = _threshold_adjacency(R, tau)
    max_weight = max(float(np.max(np.abs(R[adjacency]))), tau) if np.any(adjacency) else tau

    ax.set_title(f"alpha={alpha:g}", fontsize=9)
    ax.set_xlim(-0.6, n - 0.4)
    ax.set_ylim(-0.55, 1.8)
    ax.axis("off")

    for i in range(n):
        for j in range(i + 1, n):
            if not adjacency[i, j]:
                continue
            distance = j - i
            weight = abs(float(R[i, j]))
            linewidth = 0.8 + 2.8 * weight / max_weight
            color = "#d62728" if distance > 1 else "#666666"
            alpha_line = 0.86 if distance > 1 else 0.45
            t = np.linspace(0.0, 1.0, 80)
            x = (1.0 - t) * i + t * j
            y = 0.10 + 0.18 * distance * np.sin(np.pi * t)
            ax.plot(x, y, color=color, linewidth=linewidth, alpha=alpha_line)

    node_x = np.arange(n)
    ax.scatter(node_x, np.zeros(n), s=95, color="#f6f6f6", edgecolor="#222222", zorder=3)
    for i in range(n):
        ax.text(i, 0.0, str(i + 1), ha="center", va="center", fontsize=7, zorder=4)
    ax.text(
        0.0,
        -0.34,
        "red: nonlocal thresholded edges",
        ha="left",
        va="center",
        fontsize=7,
        color="#444444",
    )


def _build_main_figure(payload: dict[str, object], tau: float) -> None:
    alphas = payload["alphas"]
    A = payload["A"]
    R = payload["R"]
    Omega = payload["Omega"]
    s_stat = payload["S_stat"]
    s_cur = payload["S_cur"]

    omega_limit = float(np.max(np.abs(Omega)))
    r_limit = float(np.max(np.abs(R)))

    fig = plt.figure(figsize=(12.4, 11.0), constrained_layout=True)
    grid = fig.add_gridspec(4, 3, height_ratios=[1.0, 1.15, 1.15, 1.1])

    ax_support = fig.add_subplot(grid[0, 0])
    _draw_support(ax_support, A[0])

    ax_metrics = fig.add_subplot(grid[0, 1:])
    _draw_metrics(ax_metrics, alphas, s_stat, s_cur)

    omega_axes = [fig.add_subplot(grid[1, i]) for i in range(3)]
    r_axes = [fig.add_subplot(grid[2, i]) for i in range(3)]
    graph_axes = [fig.add_subplot(grid[3, i]) for i in range(3)]

    omega_image = None
    r_image = None
    for idx, alpha in enumerate(alphas):
        omega_image = _draw_matrix(
            omega_axes[idx],
            Omega[idx],
            f"B. partial v, alpha={alpha:g}",
            "coolwarm",
            omega_limit,
        )
        r_image = _draw_matrix(
            r_axes[idx],
            R[idx],
            f"C. R, alpha={alpha:g}",
            "coolwarm",
            r_limit,
        )
        _draw_threshold_graph(graph_axes[idx], R[idx], float(alpha), tau)

    r_axes[0].set_ylabel("C. partial-correlation matrix R\nrow index i")
    omega_axes[0].set_ylabel("B. current-Jacobian matrix partial v\nrow index i")
    graph_axes[0].set_ylabel(f"D. thresholded conditional graph\ntau={tau:.2f}")

    fig.colorbar(omega_image, ax=omega_axes, shrink=0.74, label="Omega = partial v")
    fig.colorbar(r_image, ax=r_axes, shrink=0.74, label="partial correlation R")
    fig.suptitle(
        "Fixed direct coupling, changing current geometry, changing conditional dependence",
        fontsize=13,
    )

    fig.savefig(FIGURE_PNG, dpi=220)
    fig.savefig(FIGURE_PDF)
    plt.close(fig)


def _build_stability_figure(payload: dict[str, object]) -> np.ndarray:
    alphas = payload["alphas"]
    thresholds = payload["thresholds"]
    edge_counts = payload["edge_counts"]
    edge_count_table = np.array(
        [
            [edge_counts[(float(alpha), float(tau))] for tau in thresholds]
            for alpha in alphas
        ],
        dtype=int,
    )

    fig, ax = plt.subplots(figsize=(6.2, 3.8), constrained_layout=True)
    for idx, alpha in enumerate(alphas):
        ax.plot(
            thresholds,
            edge_count_table[idx],
            marker="o",
            linewidth=1.8,
            label=f"alpha={alpha:g}",
        )
    ax.set_xlabel("tau")
    ax.set_ylabel("thresholded nonlocal edges")
    ax.set_title("Threshold stability for nonlocal conditional edges")
    ax.grid(True, color="#dddddd", linewidth=0.8)
    ax.legend(frameon=False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.savefig(STABILITY_PNG, dpi=220)
    fig.savefig(STABILITY_PDF)
    plt.close(fig)

    return edge_count_table


def _write_source_outputs(
    payload: dict[str, object],
    tau: float,
    edge_count_table: np.ndarray,
) -> None:
    alphas = payload["alphas"]
    R = payload["R"]
    graph_adjacency = np.stack([_threshold_adjacency(R_i, tau) for R_i in R])

    np.savez_compressed(
        SOURCE_NPZ,
        alphas=alphas,
        thresholds=payload["thresholds"],
        selected_threshold=np.array(tau),
        A=payload["A"],
        Omega=payload["Omega"],
        R=R,
        S_stat=payload["S_stat"],
        S_cur=payload["S_cur"],
        thresholded_graph_adjacency=graph_adjacency,
        thresholded_nonlocal_edge_counts=edge_count_table,
    )

    metadata = {
        "phase": "Phase 4 main figure from Phase 3 development sweep",
        "source_arrays": str(STAGE3_ARRAYS.relative_to(REPO_ROOT)),
        "source_summary": str(STAGE3_SUMMARY.relative_to(REPO_ROOT)),
        "source_edge_counts": str(STAGE3_EDGE_COUNTS.relative_to(REPO_ROOT)),
        "model_or_grid_changed": False,
        "grid": {
            "n": [8],
            "g": [1.0],
            "alpha": [float(alpha) for alpha in alphas],
        },
        "threshold_grid": [float(tau_i) for tau_i in payload["thresholds"]],
        "selected_graph_threshold": tau,
        "selected_graph_threshold_rule": "middle value of the pre-existing threshold grid",
        "color_scales": {
            "Omega": {
                "scale": "symmetric about zero",
                "limit": float(np.max(np.abs(payload["Omega"]))),
            },
            "R": {
                "scale": "symmetric about zero",
                "limit": float(np.max(np.abs(payload["R"]))),
            },
        },
        "outputs": {
            "main_png": str(FIGURE_PNG.relative_to(REPO_ROOT)),
            "main_pdf": str(FIGURE_PDF.relative_to(REPO_ROOT)),
            "threshold_stability_png": str(STABILITY_PNG.relative_to(REPO_ROOT)),
            "threshold_stability_pdf": str(STABILITY_PDF.relative_to(REPO_ROOT)),
            "caption": str(CAPTION_MD.relative_to(REPO_ROOT)),
            "source_npz": str(SOURCE_NPZ.relative_to(REPO_ROOT)),
        },
    }
    SOURCE_JSON.write_text(json.dumps(metadata, indent=2) + "\n")


def _write_caption(payload: dict[str, object], tau: float) -> None:
    omega_limit = float(np.max(np.abs(payload["Omega"])))
    r_limit = float(np.max(np.abs(payload["R"])))
    s_stat = payload["S_stat"]
    s_cur = payload["S_cur"]

    CAPTION_MD.write_text(
        "# Main Figure Caption Draft\n\n"
        "Main figure. Fixed direct-coupling support with changing stationary "
        "current geometry and conditional-dependence organization in the Phase 3 "
        "development OU cascade. The figure uses only the saved development sweep "
        "outputs for `n=8`, `g=1.0`, and `alpha in {1, 5, 20}`; no new simulation "
        "grid or model variant is introduced. Panel A shows the fixed nonzero "
        "support of the drift matrix `A`. Panel B shows the current-velocity "
        "Jacobian `Omega = partial v = A + DQ` for each alpha. Panel C shows the "
        "Gaussian partial-correlation matrix `R`. Panel D shows thresholded "
        f"conditional-dependence graphs at `tau={tau:.2f}`, chosen as the middle "
        "value of the pre-existing threshold grid. Gray edges are nearest-neighbor "
        "thresholded edges and red edges are nonlocal thresholded edges. Panel E "
        "plots the continuous nonlocal norms `S_stat` and `S_cur` across alpha, "
        "which provide the quantitative support for the visual changes.\n\n"
        "Color scales are fixed across alpha within each matrix family and are "
        f"symmetric about zero: `Omega` uses `[-{omega_limit:.6g}, {omega_limit:.6g}]`, "
        f"and `R` uses `[-{r_limit:.6g}, {r_limit:.6g}]`. The continuous metrics "
        f"increase over the development sweep: `S_stat` goes from {s_stat[0]:.12g} "
        f"to {s_stat[-1]:.12g}, and `S_cur` goes from {s_cur[0]:.12g} "
        f"to {s_cur[-1]:.12g}. Threshold-stability for nonlocal conditional edges "
        "is shown in the accompanying Phase 4 threshold-stability figure.\n"
    )


def main() -> None:
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    payload = _load_stage3_outputs()
    tau = _selected_threshold(payload["thresholds"])

    _build_main_figure(payload, tau)
    edge_count_table = _build_stability_figure(payload)
    _write_source_outputs(payload, tau, edge_count_table)
    _write_caption(payload, tau)

    print("Phase 4 main figure set")
    print("source: saved Phase 3 development sweep outputs")
    print("model_or_grid_changed: False")
    print(f"selected graph threshold: {tau:.2f}")
    print(f"main figure png: {FIGURE_PNG.relative_to(REPO_ROOT)}")
    print(f"main figure pdf: {FIGURE_PDF.relative_to(REPO_ROOT)}")
    print(f"threshold stability png: {STABILITY_PNG.relative_to(REPO_ROOT)}")
    print(f"threshold stability pdf: {STABILITY_PDF.relative_to(REPO_ROOT)}")
    print(f"source data: {SOURCE_NPZ.relative_to(REPO_ROOT)}")
    print(f"source metadata: {SOURCE_JSON.relative_to(REPO_ROOT)}")
    print(f"caption draft: {CAPTION_MD.relative_to(REPO_ROOT)}")
    print("PASS")


if __name__ == "__main__":
    main()

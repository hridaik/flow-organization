"""Metric helpers for conditional dependence and current geometry."""

from __future__ import annotations

import numpy as np


def partial_correlation(Q: np.ndarray) -> np.ndarray:
    """Return the Gaussian partial-correlation matrix with a zero diagonal."""
    Q = np.asarray(Q, dtype=float)
    if Q.ndim != 2 or Q.shape[0] != Q.shape[1]:
        raise ValueError("Q must be a square matrix")
    if not np.all(np.isfinite(Q)):
        raise ValueError("Q must contain only finite values")
    diag = np.diag(Q)
    if np.any(diag <= 0.0):
        raise ValueError("Q diagonal entries must be positive")

    denom = np.sqrt(np.outer(diag, diag))
    R = -Q / denom
    np.fill_diagonal(R, 0.0)
    return R


def nonlocal_mask(n: int, radius: int = 1) -> np.ndarray:
    """Return a mask for pairs farther than radius along the chain."""
    if n < 1:
        raise ValueError("n must be positive")
    if radius < 0:
        raise ValueError("radius must be nonnegative")

    indices = np.arange(n)
    return np.abs(indices[:, None] - indices[None, :]) > radius


def offlocal_norm(M: np.ndarray, mask: np.ndarray) -> float:
    """Return the Frobenius norm of M restricted to mask."""
    M = np.asarray(M, dtype=float)
    mask = np.asarray(mask, dtype=bool)
    if M.shape != mask.shape:
        raise ValueError("M and mask must have matching shapes")
    if M.ndim != 2:
        raise ValueError("M must be a matrix")
    return float(np.linalg.norm(np.where(mask, M, 0.0), ord="fro"))


def summary_metrics(R: np.ndarray, Omega: np.ndarray, mask: np.ndarray) -> dict[str, float]:
    """Return continuous nonlocal stationary/current summary metrics."""
    return {
        "S_stat": offlocal_norm(R, mask),
        "S_cur": offlocal_norm(Omega, mask),
    }


def contiguous_tripartition_windows(
    n: int,
    blanket_widths: tuple[int, ...] = (1, 2),
) -> list[dict[str, object]]:
    """Return chain-geometry candidate windows for Phase 5.

    Each window has nonempty left ``mu``, contiguous middle ``b``, and nonempty
    right ``eta`` blocks. The rule is independent of any observed result.
    """
    if n < 3:
        raise ValueError("n must be at least 3")

    windows: list[dict[str, object]] = []
    for width in blanket_widths:
        if width < 1:
            raise ValueError("blanket widths must be positive")
        for start in range(1, n - width):
            mu = tuple(range(0, start))
            b = tuple(range(start, start + width))
            eta = tuple(range(start + width, n))
            if not mu or not eta:
                continue
            label = f"b={b[0] + 1}" if width == 1 else f"b={b[0] + 1}-{b[-1] + 1}"
            windows.append(
                {
                    "window_id": len(windows),
                    "label": label,
                    "blanket_width": width,
                    "mu": mu,
                    "b": b,
                    "eta": eta,
                }
            )
    return windows


def blanket_index(Q: np.ndarray, mu: tuple[int, ...], eta: tuple[int, ...]) -> float:
    """Return BI(mu, eta | b) = ||Q_mu,eta||_F^2."""
    Q = np.asarray(Q, dtype=float)
    block = Q[np.ix_(mu, eta)]
    return float(np.linalg.norm(block, ord="fro") ** 2)


def normalized_blanket_index(
    R: np.ndarray,
    mu: tuple[int, ...],
    eta: tuple[int, ...],
) -> float:
    """Return nBI = ||R_mu,eta||_F^2 / (|mu| |eta|)."""
    if not mu or not eta:
        raise ValueError("mu and eta must be nonempty")
    R = np.asarray(R, dtype=float)
    block = R[np.ix_(mu, eta)]
    return float(np.linalg.norm(block, ord="fro") ** 2 / (len(mu) * len(eta)))


def multi_membership_counts(R: np.ndarray, tau: float) -> np.ndarray:
    """Return m_j(alpha,tau), the count of neighborhoods containing node j."""
    R = np.asarray(R, dtype=float)
    if R.ndim != 2 or R.shape[0] != R.shape[1]:
        raise ValueError("R must be a square matrix")
    if tau < 0.0:
        raise ValueError("tau must be nonnegative")

    adjacency = np.abs(R) > tau
    np.fill_diagonal(adjacency, False)
    return adjacency.sum(axis=0).astype(int)


def overlap_fraction(R: np.ndarray, tau: float) -> float:
    """Return Overlap(alpha,tau) = n^{-1} sum_j 1[m_j >= 2]."""
    counts = multi_membership_counts(R, tau)
    return float(np.mean(counts >= 2))


__all__ = [
    "blanket_index",
    "contiguous_tripartition_windows",
    "multi_membership_counts",
    "nonlocal_mask",
    "normalized_blanket_index",
    "offlocal_norm",
    "overlap_fraction",
    "partial_correlation",
    "summary_metrics",
]

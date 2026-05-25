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


__all__ = [
    "nonlocal_mask",
    "offlocal_norm",
    "partial_correlation",
    "summary_metrics",
]

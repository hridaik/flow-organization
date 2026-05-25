"""OU model construction and linear-algebra helpers."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.linalg import solve_continuous_lyapunov

THREE_NODE_ENDPOINT_VALUE = 4.0 / 109.0
THREE_NODE_TOL = 1e-10


@dataclass(frozen=True)
class ThreeNodeCheck:
    """Numerical diagnostics for the Phase 1 analytic OU check."""

    A: np.ndarray
    D: np.ndarray
    Sigma: np.ndarray
    expected_Sigma: np.ndarray
    Q: np.ndarray
    Omega: np.ndarray
    lyapunov_residual_fro: float
    sigma_min_eig: float
    q_symmetry_fro: float
    q_endpoint: float
    omega_endpoint: float


def _as_square_matrix(matrix: np.ndarray, name: str) -> np.ndarray:
    arr = np.asarray(matrix, dtype=float)
    if arr.ndim != 2 or arr.shape[0] != arr.shape[1]:
        raise ValueError(f"{name} must be a square matrix")
    if not np.all(np.isfinite(arr)):
        raise ValueError(f"{name} must contain only finite values")
    return arr


def make_feedforward_A(n: int, g: float) -> np.ndarray:
    """Return the fixed feedforward cascade drift matrix."""
    if n < 2:
        raise ValueError("n must be at least 2")
    if not np.isfinite(g):
        raise ValueError("g must be finite")

    A = -np.eye(n)
    for i in range(n - 1):
        A[i, i + 1] = float(g)
    return A


def make_drive_D(n: int, alpha: float) -> np.ndarray:
    """Return D_alpha = diag(1, ..., 1, alpha)."""
    if n < 2:
        raise ValueError("n must be at least 2")
    if not np.isfinite(alpha) or alpha <= 0.0:
        raise ValueError("alpha must be finite and positive")

    diag = np.ones(n)
    diag[-1] = float(alpha)
    return np.diag(diag)


def lyapunov_residual(A: np.ndarray, Sigma: np.ndarray, D: np.ndarray) -> np.ndarray:
    """Return A Sigma + Sigma A^T + 2D for the OU covariance equation."""
    A = _as_square_matrix(A, "A")
    Sigma = _as_square_matrix(Sigma, "Sigma")
    D = _as_square_matrix(D, "D")
    if A.shape != Sigma.shape or A.shape != D.shape:
        raise ValueError("A, Sigma, and D must have matching shapes")
    return A @ Sigma + Sigma @ A.T + 2.0 * D


def stationary_covariance(A: np.ndarray, D: np.ndarray) -> np.ndarray:
    """Solve A Sigma + Sigma A^T = -2D for the stationary covariance."""
    A = _as_square_matrix(A, "A")
    D = _as_square_matrix(D, "D")
    if A.shape != D.shape:
        raise ValueError("A and D must have matching shapes")
    if not np.allclose(D, D.T, rtol=0.0, atol=1e-12):
        raise ValueError("D must be symmetric")
    if np.linalg.eigvalsh(D).min() <= 0.0:
        raise ValueError("D must be positive definite")
    if np.max(np.real(np.linalg.eigvals(A))) >= 0.0:
        raise ValueError("A must be stable: all eigenvalues need negative real part")
    return solve_continuous_lyapunov(A, -2.0 * D)


def precision(Sigma: np.ndarray) -> np.ndarray:
    """Return Q = Sigma^{-1} for a positive-definite covariance matrix."""
    Sigma = _as_square_matrix(Sigma, "Sigma")
    if not np.allclose(Sigma, Sigma.T, rtol=0.0, atol=1e-12):
        raise ValueError("Sigma must be symmetric within tolerance")
    if np.linalg.eigvalsh(Sigma).min() <= 0.0:
        raise ValueError("Sigma must be positive definite")
    return np.linalg.solve(Sigma, np.eye(Sigma.shape[0]))


def current_jacobian(A: np.ndarray, D: np.ndarray, Q: np.ndarray) -> np.ndarray:
    """Return partial v = A + DQ for a Gaussian OU system."""
    A = _as_square_matrix(A, "A")
    D = _as_square_matrix(D, "D")
    Q = _as_square_matrix(Q, "Q")
    if A.shape != D.shape or A.shape != Q.shape:
        raise ValueError("A, D, and Q must have matching shapes")
    return A + D @ Q


def three_node_A() -> np.ndarray:
    """Return the fixed three-node feedforward drift matrix from Phase 1."""
    return np.array(
        [
            [-1.0, 1.0, 0.0],
            [0.0, -1.0, 1.0],
            [0.0, 0.0, -1.0],
        ]
    )


def three_node_D() -> np.ndarray:
    """Return the Phase 1 diffusion matrix, D=I."""
    return np.eye(3)


def three_node_expected_covariance() -> np.ndarray:
    """Return the exact covariance specified in task.md."""
    return np.array(
        [
            [15.0 / 8.0, 7.0 / 8.0, 1.0 / 4.0],
            [7.0 / 8.0, 3.0 / 2.0, 1.0 / 2.0],
            [1.0 / 4.0, 1.0 / 2.0, 1.0],
        ]
    )


def compute_three_node_check() -> ThreeNodeCheck:
    """Compute the Phase 1 three-node OU diagnostics."""
    A = three_node_A()
    D = three_node_D()
    expected_Sigma = three_node_expected_covariance()
    Sigma = stationary_covariance(A, D)
    Q = precision(Sigma)
    Omega = current_jacobian(A, D, Q)
    residual = lyapunov_residual(A, Sigma, D)

    return ThreeNodeCheck(
        A=A,
        D=D,
        Sigma=Sigma,
        expected_Sigma=expected_Sigma,
        Q=Q,
        Omega=Omega,
        lyapunov_residual_fro=float(np.linalg.norm(residual, ord="fro")),
        sigma_min_eig=float(np.linalg.eigvalsh(Sigma).min()),
        q_symmetry_fro=float(np.linalg.norm(Q - Q.T, ord="fro")),
        q_endpoint=float(Q[0, 2]),
        omega_endpoint=float(Omega[0, 2]),
    )


def assert_three_node_check(check: ThreeNodeCheck, tol: float = THREE_NODE_TOL) -> None:
    """Assert the exact Phase 1 pass conditions."""
    if check.lyapunov_residual_fro >= tol:
        raise AssertionError(
            f"Lyapunov residual too large: {check.lyapunov_residual_fro:.3e}"
        )
    if not np.allclose(check.Sigma, check.expected_Sigma, rtol=0.0, atol=tol):
        raise AssertionError("Computed covariance does not match the exact matrix")
    if check.sigma_min_eig <= 0.0:
        raise AssertionError(f"Sigma is not positive definite: min eig {check.sigma_min_eig}")
    if check.q_symmetry_fro >= tol:
        raise AssertionError(f"Q symmetry residual too large: {check.q_symmetry_fro:.3e}")
    if not np.isclose(check.q_endpoint, THREE_NODE_ENDPOINT_VALUE, rtol=0.0, atol=tol):
        raise AssertionError(
            f"Q[0,2]={check.q_endpoint:.12g}, expected {THREE_NODE_ENDPOINT_VALUE:.12g}"
        )
    if not np.isclose(check.omega_endpoint, THREE_NODE_ENDPOINT_VALUE, rtol=0.0, atol=tol):
        raise AssertionError(
            "Omega[0,2]="
            f"{check.omega_endpoint:.12g}, expected {THREE_NODE_ENDPOINT_VALUE:.12g}"
        )


__all__ = [
    "THREE_NODE_ENDPOINT_VALUE",
    "THREE_NODE_TOL",
    "ThreeNodeCheck",
    "assert_three_node_check",
    "compute_three_node_check",
    "current_jacobian",
    "lyapunov_residual",
    "make_drive_D",
    "make_feedforward_A",
    "precision",
    "stationary_covariance",
    "three_node_A",
    "three_node_D",
    "three_node_expected_covariance",
]

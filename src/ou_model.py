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
    Sigma = solve_continuous_lyapunov(A, -2.0 * D)
    Q = np.linalg.inv(Sigma)
    Omega = A + D @ Q
    residual = A @ Sigma + Sigma @ A.T + 2.0 * D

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
    "three_node_A",
    "three_node_D",
    "three_node_expected_covariance",
]

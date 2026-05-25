"""Run the Phase 2 OU cascade engine diagnostic for n=8, g=1, alpha=1."""

from pathlib import Path
import sys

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

N = 8
G = 1.0
ALPHA = 1.0
TOL = 1e-10


def main() -> None:
    A = make_feedforward_A(N, G)
    D = make_drive_D(N, ALPHA)
    Sigma = stationary_covariance(A, D)
    Q = precision(Sigma)
    R = partial_correlation(Q)
    Omega = current_jacobian(A, D, Q)
    residual = lyapunov_residual(A, Sigma, D)
    mask = nonlocal_mask(N, radius=1)
    scores = summary_metrics(R, Omega, mask)

    lyapunov_residual_fro = float(np.linalg.norm(residual, ord="fro"))
    sigma_min_eig = float(np.linalg.eigvalsh(Sigma).min())
    q_symmetry_fro = float(np.linalg.norm(Q - Q.T, ord="fro"))
    r_symmetry_fro = float(np.linalg.norm(R - R.T, ord="fro"))
    omega_identity_residual = float(np.linalg.norm(Omega - (A + D @ Q), ord="fro"))
    a_support_nonzeros = int(np.count_nonzero(np.abs(A) > 0.0))
    nonlocal_pairs = int(mask.sum())

    if lyapunov_residual_fro >= TOL:
        raise AssertionError(f"Lyapunov residual too large: {lyapunov_residual_fro:.3e}")
    if sigma_min_eig <= 0.0:
        raise AssertionError(f"Sigma is not positive definite: min eig {sigma_min_eig}")
    if q_symmetry_fro >= TOL:
        raise AssertionError(f"Q symmetry residual too large: {q_symmetry_fro:.3e}")
    if r_symmetry_fro >= TOL:
        raise AssertionError(f"R symmetry residual too large: {r_symmetry_fro:.3e}")
    if omega_identity_residual >= TOL:
        raise AssertionError(
            f"Omega identity residual too large: {omega_identity_residual:.3e}"
        )
    if not np.all(np.isfinite(R)):
        raise AssertionError("Partial correlations are not finite")

    print("Phase 2 OU cascade engine diagnostic")
    print(f"n: {N}")
    print(f"g: {G:.12g}")
    print(f"alpha: {ALPHA:.12g}")
    print(f"A support nonzeros: {a_support_nonzeros}")
    print(f"Lyapunov residual Frobenius norm: {lyapunov_residual_fro:.3e}")
    print(f"Sigma min eigenvalue: {sigma_min_eig:.12g}")
    print(f"Q symmetry residual Frobenius norm: {q_symmetry_fro:.3e}")
    print(f"R symmetry residual Frobenius norm: {r_symmetry_fro:.3e}")
    print(f"Omega identity residual Frobenius norm: {omega_identity_residual:.3e}")
    print(f"Nonlocal ordered pairs: {nonlocal_pairs}")
    print(f"S_stat: {scores['S_stat']:.12g}")
    print(f"S_cur: {scores['S_cur']:.12g}")
    print("PASS")


if __name__ == "__main__":
    main()

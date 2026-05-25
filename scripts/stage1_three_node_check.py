"""Run the Phase 1 three-node analytic OU check."""

from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.ou_model import assert_three_node_check, compute_three_node_check


def main() -> None:
    check = compute_three_node_check()
    assert_three_node_check(check)

    print("Phase 1 three-node OU analytic check")
    print(f"Lyapunov residual Frobenius norm: {check.lyapunov_residual_fro:.3e}")
    print(f"Sigma min eigenvalue: {check.sigma_min_eig:.12g}")
    print(f"Q symmetry residual Frobenius norm: {check.q_symmetry_fro:.3e}")
    print(f"Q[0,2]: {check.q_endpoint:.12g}")
    print(f"Omega[0,2]: {check.omega_endpoint:.12g}")
    print("PASS")


if __name__ == "__main__":
    main()

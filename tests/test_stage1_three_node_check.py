"""Tests for the Phase 1 three-node analytic OU check."""

import unittest

import numpy as np

from src.ou_model import (
    THREE_NODE_ENDPOINT_VALUE,
    THREE_NODE_TOL,
    assert_three_node_check,
    compute_three_node_check,
    three_node_A,
    three_node_D,
    three_node_expected_covariance,
)


class ThreeNodeAnalyticCheckTest(unittest.TestCase):
    def setUp(self) -> None:
        self.check = compute_three_node_check()

    def test_fixed_phase1_matrices(self) -> None:
        np.testing.assert_allclose(
            three_node_A(),
            np.array(
                [
                    [-1.0, 1.0, 0.0],
                    [0.0, -1.0, 1.0],
                    [0.0, 0.0, -1.0],
                ]
            ),
            rtol=0.0,
            atol=0.0,
        )
        np.testing.assert_allclose(three_node_D(), np.eye(3), rtol=0.0, atol=0.0)

    def test_covariance_matches_exact_matrix(self) -> None:
        np.testing.assert_allclose(
            self.check.Sigma,
            three_node_expected_covariance(),
            rtol=0.0,
            atol=THREE_NODE_TOL,
        )

    def test_phase1_pass_conditions(self) -> None:
        assert_three_node_check(self.check)
        self.assertLess(self.check.lyapunov_residual_fro, THREE_NODE_TOL)
        self.assertGreater(self.check.sigma_min_eig, 0.0)
        self.assertLess(self.check.q_symmetry_fro, THREE_NODE_TOL)
        self.assertAlmostEqual(
            self.check.q_endpoint,
            THREE_NODE_ENDPOINT_VALUE,
            delta=THREE_NODE_TOL,
        )
        self.assertAlmostEqual(
            self.check.omega_endpoint,
            THREE_NODE_ENDPOINT_VALUE,
            delta=THREE_NODE_TOL,
        )

    def test_current_endpoint_not_direct_coupling(self) -> None:
        self.assertEqual(self.check.A[0, 2], 0.0)
        self.assertAlmostEqual(
            self.check.Omega[0, 2],
            THREE_NODE_ENDPOINT_VALUE,
            delta=THREE_NODE_TOL,
        )


if __name__ == "__main__":
    unittest.main()

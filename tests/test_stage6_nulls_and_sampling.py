"""Tests for Phase 6 null-control helpers."""

import unittest

import numpy as np

from scripts.stage6_nulls_and_sampling import (
    H_REVERSIBLE,
    N,
    make_symmetric_shift_A,
)
from src.ou_model import current_jacobian, precision, stationary_covariance


class Phase6NullControlTest(unittest.TestCase):
    def test_reversible_symmetric_control_has_zero_current(self) -> None:
        A = make_symmetric_shift_A(N, H_REVERSIBLE)
        D = np.eye(N)
        Sigma = stationary_covariance(A, D)
        Q = precision(Sigma)
        Omega = current_jacobian(A, D, Q)
        np.testing.assert_allclose(Q, -A, rtol=0.0, atol=1e-10)
        self.assertLess(np.linalg.norm(Omega, ord="fro"), 1e-10)

    def test_h_must_be_less_than_half(self) -> None:
        with self.assertRaises(ValueError):
            make_symmetric_shift_A(N, 0.5)


if __name__ == "__main__":
    unittest.main()

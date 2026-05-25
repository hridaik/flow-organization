"""Tests for the Phase 2 OU cascade engine."""

import unittest

import numpy as np

from src.metrics import nonlocal_mask, offlocal_norm, partial_correlation, summary_metrics
from src.ou_model import (
    current_jacobian,
    lyapunov_residual,
    make_drive_D,
    make_feedforward_A,
    precision,
    stationary_covariance,
)


class OUCascadeEngineTest(unittest.TestCase):
    def setUp(self) -> None:
        self.n = 8
        self.g = 1.0
        self.alpha = 1.0
        self.tol = 1e-10
        self.A = make_feedforward_A(self.n, self.g)
        self.D = make_drive_D(self.n, self.alpha)
        self.Sigma = stationary_covariance(self.A, self.D)
        self.Q = precision(self.Sigma)
        self.R = partial_correlation(self.Q)
        self.Omega = current_jacobian(self.A, self.D, self.Q)
        self.mask = nonlocal_mask(self.n, radius=1)

    def test_feedforward_A_generator(self) -> None:
        self.assertEqual(self.A.shape, (self.n, self.n))
        np.testing.assert_allclose(np.diag(self.A), -np.ones(self.n))
        np.testing.assert_allclose(
            np.diag(self.A, k=1),
            self.g * np.ones(self.n - 1),
        )
        lower_and_non_nearest = np.tril(self.A, k=-1)
        np.testing.assert_allclose(lower_and_non_nearest, np.zeros_like(self.A))
        self.assertEqual(np.count_nonzero(self.A), 2 * self.n - 1)

    def test_drive_D_generator(self) -> None:
        self.assertEqual(self.D.shape, (self.n, self.n))
        np.testing.assert_allclose(np.diag(self.D)[:-1], np.ones(self.n - 1))
        self.assertEqual(self.D[-1, -1], self.alpha)
        np.testing.assert_allclose(self.D, np.eye(self.n))

    def test_stationary_covariance_precision_and_residual(self) -> None:
        residual_fro = np.linalg.norm(
            lyapunov_residual(self.A, self.Sigma, self.D),
            ord="fro",
        )
        self.assertLess(residual_fro, self.tol)
        self.assertGreater(np.linalg.eigvalsh(self.Sigma).min(), 0.0)
        np.testing.assert_allclose(self.Sigma, self.Sigma.T, rtol=0.0, atol=self.tol)
        np.testing.assert_allclose(
            self.Q @ self.Sigma,
            np.eye(self.n),
            rtol=0.0,
            atol=self.tol,
        )
        np.testing.assert_allclose(self.Q, self.Q.T, rtol=0.0, atol=self.tol)

    def test_partial_correlation_properties(self) -> None:
        self.assertTrue(np.all(np.isfinite(self.R)))
        np.testing.assert_allclose(np.diag(self.R), np.zeros(self.n), rtol=0.0, atol=0.0)
        np.testing.assert_allclose(self.R, self.R.T, rtol=0.0, atol=self.tol)

    def test_current_jacobian_identity(self) -> None:
        np.testing.assert_allclose(
            self.Omega,
            self.A + self.D @ self.Q,
            rtol=0.0,
            atol=self.tol,
        )

    def test_nonlocal_mask_and_summary_metrics(self) -> None:
        self.assertEqual(self.mask.shape, (self.n, self.n))
        self.assertFalse(np.any(np.diag(self.mask)))
        self.assertFalse(np.any(np.diag(self.mask, k=1)))
        self.assertFalse(np.any(np.diag(self.mask, k=-1)))
        self.assertTrue(self.mask[0, 2])
        self.assertEqual(int(self.mask.sum()), (self.n - 1) * (self.n - 2))

        scores = summary_metrics(self.R, self.Omega, self.mask)
        self.assertEqual(scores["S_stat"], offlocal_norm(self.R, self.mask))
        self.assertEqual(scores["S_cur"], offlocal_norm(self.Omega, self.mask))
        self.assertGreaterEqual(scores["S_stat"], 0.0)
        self.assertGreaterEqual(scores["S_cur"], 0.0)


if __name__ == "__main__":
    unittest.main()

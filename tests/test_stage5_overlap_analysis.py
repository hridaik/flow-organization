"""Tests for Phase 5 blanket and overlap metrics."""

import unittest

import numpy as np

from src.metrics import (
    blanket_index,
    contiguous_tripartition_windows,
    multi_membership_counts,
    normalized_blanket_index,
    overlap_fraction,
)


class OverlapBlanketMetricsTest(unittest.TestCase):
    def test_contiguous_windows_are_chain_geometry_only(self) -> None:
        windows = contiguous_tripartition_windows(8, (1, 2))
        self.assertEqual(len(windows), 11)
        self.assertEqual(windows[0]["mu"], (0,))
        self.assertEqual(windows[0]["b"], (1,))
        self.assertEqual(windows[0]["eta"], (2, 3, 4, 5, 6, 7))
        self.assertEqual(windows[-1]["mu"], (0, 1, 2, 3, 4))
        self.assertEqual(windows[-1]["b"], (5, 6))
        self.assertEqual(windows[-1]["eta"], (7,))

    def test_bi_and_nbi_definitions(self) -> None:
        Q = np.array(
            [
                [1.0, 0.0, 2.0],
                [0.0, 1.0, 0.0],
                [3.0, 0.0, 1.0],
            ]
        )
        R = np.array(
            [
                [0.0, 0.0, 0.5],
                [0.0, 0.0, 0.0],
                [0.25, 0.0, 0.0],
            ]
        )
        self.assertEqual(blanket_index(Q, (0, 1), (2,)), 4.0)
        self.assertEqual(normalized_blanket_index(R, (0, 1), (2,)), 0.125)

    def test_multi_membership_and_overlap_fraction(self) -> None:
        R = np.array(
            [
                [0.0, 0.3, 0.4, 0.0],
                [0.3, 0.0, 0.5, 0.0],
                [0.4, 0.5, 0.0, 0.2],
                [0.0, 0.0, 0.2, 0.0],
            ]
        )
        np.testing.assert_array_equal(multi_membership_counts(R, 0.25), [2, 2, 2, 0])
        self.assertEqual(overlap_fraction(R, 0.25), 0.75)


if __name__ == "__main__":
    unittest.main()

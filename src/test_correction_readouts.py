from __future__ import annotations

import unittest

import numpy as np

from correction_readouts import ExtraTreesProbe, GatedExtraTreesProbe, StandardizedKNNProbe


class CorrectionReadoutTests(unittest.TestCase):
    def setUp(self) -> None:
        self.x = np.asarray([[0.0], [1.0], [2.0], [3.0]], dtype=np.float32)
        self.y = np.asarray(
            [[0.0, 0.0], [0.1, 0.1], [1.0, 1.0], [1.2, 1.2]],
            dtype=np.float32,
        )

    def test_one_neighbor_interpolates_training_outcomes(self) -> None:
        probe = StandardizedKNNProbe(neighbors=1, standardize=False).fit(
            self.x, self.y
        )
        np.testing.assert_allclose(probe.predict(self.x), self.y, atol=1e-6)

    def test_standardized_knn_returns_multioutput_shape(self) -> None:
        probe = StandardizedKNNProbe(neighbors=5, standardize=True).fit(
            self.x, self.y
        )
        prediction = probe.predict(np.asarray([[1.5], [2.5]], dtype=np.float32))
        self.assertEqual(prediction.shape, (2, 2))
        self.assertTrue(np.isfinite(prediction).all())

    def test_extra_trees_is_deterministic_and_multioutput(self) -> None:
        first = ExtraTreesProbe(estimators=16, min_samples_leaf=1).fit(self.x, self.y)
        second = ExtraTreesProbe(estimators=16, min_samples_leaf=1).fit(self.x, self.y)
        np.testing.assert_allclose(first.predict(self.x), second.predict(self.x))

    def test_gated_extra_trees_handles_single_effect_class(self) -> None:
        probe = GatedExtraTreesProbe(
            estimators=16, min_samples_leaf=1, effect_threshold=2.0
        ).fit(self.x, self.y)
        prediction = probe.predict(self.x)
        np.testing.assert_allclose(prediction, np.zeros_like(self.y), atol=1e-7)


if __name__ == "__main__":
    unittest.main()

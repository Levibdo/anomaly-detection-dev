import math
import unittest
from collections import Counter
from datetime import timedelta, timezone
from anomaly_detection.synthetic import (
    ANOMALY_TYPES, FEATURE_NAMES, generate_dataset,
)


class SyntheticTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dataset = generate_dataset()

    def test_sizes(self):
        self.assertEqual(tuple(map(len, (self.dataset.train, self.dataset.calibration, self.dataset.test))), (1200, 400, 800))

    def test_reproducibility(self):
        self.assertEqual(self.dataset, generate_dataset())
        self.assertNotEqual(self.dataset, generate_dataset(42))

    def test_chronological_disjoint(self):
        rows = self.dataset.train + self.dataset.calibration + self.dataset.test
        self.assertEqual(len({r.timestamp for r in rows}), 2400)
        self.assertTrue(all(b.timestamp - a.timestamp == timedelta(minutes=1) for a, b in zip(rows, rows[1:])))
        self.assertTrue(all(r.timestamp.tzinfo == timezone.utc for r in rows))

    def test_normal_only_fit_and_calibration(self):
        self.assertFalse(any(r.is_anomaly for r in self.dataset.train + self.dataset.calibration))

    def test_balanced_injection_types(self):
        self.assertEqual(Counter(r.anomaly_type for r in self.dataset.test if r.is_anomaly), {kind: 15 for kind in ANOMALY_TYPES})

    def test_feature_contract(self):
        rows = self.dataset.train + self.dataset.calibration + self.dataset.test
        self.assertTrue(all(len(r.features) == len(FEATURE_NAMES) for r in rows))
        self.assertTrue(all(v is None or math.isfinite(v) for r in rows for v in r.features))
        self.assertTrue(any(v is None for r in rows for v in r.features))
        self.assertTrue(all(any(r.features[j] is not None for r in self.dataset.train) for j in range(len(FEATURE_NAMES))))

    def test_seed_validation(self):
        for invalid in ("123", True, 1.5, None):
            with self.subTest(invalid=invalid), self.assertRaises(TypeError):
                generate_dataset(invalid)


if __name__ == "__main__":
    unittest.main()

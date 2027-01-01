import unittest
from math import isfinite
from random import Random

from anomaly_detection.detector import IsolationDetector
from anomaly_detection.synthetic import generate_dataset


class DetectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = Random(123)
        cls.train = tuple(tuple(rng.gauss(0, 1) for _ in range(4)) for _ in range(300))
        cls.calibration = tuple(tuple(rng.gauss(0, 1) for _ in range(4)) for _ in range(100))
        cls.detector = IsolationDetector.fit(cls.train, cls.calibration)

    def test_reproducible_fit_and_score(self):
        duplicate = IsolationDetector.fit(self.train, self.calibration)
        self.assertEqual(self.detector.threshold, duplicate.threshold)
        self.assertEqual(self.detector.score(self.calibration), duplicate.score(self.calibration))

    def test_high_score_means_unusual(self):
        normal, extreme = self.detector.score([(0, 0, 0, 0), (20, 20, 20, 20)])
        self.assertGreater(extreme, normal)
        self.assertEqual(self.detector.predict([(20, 20, 20, 20)]), (True,))

    def test_calibration_does_not_change_model(self):
        alternative = IsolationDetector.fit(self.train, [(20, 20, 20, 20)])
        self.assertEqual(self.detector.preprocessing, alternative.preprocessing)
        self.assertEqual(self.detector.score(self.calibration), alternative.score(self.calibration))
        self.assertNotEqual(self.detector.threshold, alternative.threshold)

    def test_missing_and_invalid(self):
        self.assertTrue(isfinite(self.detector.score([(None, None, None, None)])[0]))
        for rows in ([], [(0, 0)], [(float("inf"), 0, 0, 0)]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                self.detector.score(rows)

    def test_normal_partition_calibration(self):
        data = generate_dataset()
        model = IsolationDetector.fit((r.features for r in data.train), (r.features for r in data.calibration))
        self.assertLessEqual(sum(model.predict(r.features for r in data.calibration)), 20)

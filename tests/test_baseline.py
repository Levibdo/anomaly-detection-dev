import unittest
from math import nan, inf
from anomaly_detection.baseline import StatisticalBaseline, calibrated_threshold, flags
from anomaly_detection.synthetic import generate_dataset


class BaselineTests(unittest.TestCase):
    def test_nearest_rank(self):
        self.assertEqual(calibrated_threshold(range(1, 101)), 95)
        self.assertEqual(calibrated_threshold([7]), 7)

    def test_ties(self):
        self.assertEqual(flags([1., 2., 3.], 2.), (False, False, True))
        self.assertEqual(flags([1.] * 10, calibrated_threshold([1.] * 10)), (False,) * 10)

    def test_invalid_scores(self):
        for scores in ([], [nan], [inf], [True]):
            with self.assertRaises(ValueError):
                calibrated_threshold(scores)
        with self.assertRaises(ValueError):
            flags([nan], 0.)
        with self.assertRaises(ValueError):
            flags([0.], inf)

    def test_max_absolute_score(self):
        baseline = StatisticalBaseline.fit([(0, 0, 0, 0)], [(0, 0, 0, 0), (1, 1, 1, 1)])
        self.assertEqual(baseline.score([(None, -3, 2, 0)]), (3.,))
        self.assertEqual(baseline.predict([(None, -3, 2, 0), (1, 1, 1, 1)]), (True, False))

    def test_calibration_does_not_change_preprocessing(self):
        ds = generate_dataset()
        train = [r.features for r in ds.train]
        calibration = [r.features for r in ds.calibration]
        a = StatisticalBaseline.fit(train, calibration)
        b = StatisticalBaseline.fit(train, [(100., 100., 100., 100.)])
        self.assertEqual(a.preprocessing, b.preprocessing)
        self.assertNotEqual(a.threshold, b.threshold)
        self.assertEqual(a, StatisticalBaseline.fit(train, calibration))
        self.assertLessEqual(sum(a.predict(calibration)), 20)

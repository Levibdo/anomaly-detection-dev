import unittest
from math import nan, inf
from anomaly_detection.preprocessing import RobustPreprocessor
from anomaly_detection.synthetic import generate_dataset


class PreprocessingTests(unittest.TestCase):
    def test_fit_observed_medians_and_mad(self):
        model = RobustPreprocessor.fit([(1, 2, 2, 3), (3, 2, 4, 7), (5, None, 6, 11)])
        self.assertEqual(model.centers, (3, 2, 4, 7))
        for actual, expected in zip(model.scales, (2.9652, 1, 2.9652, 5.9304)):
            self.assertAlmostEqual(actual, expected)
        self.assertEqual(model.transform([(None, None, None, None)]), ((0., 0., 0., 0.),))

    def test_frozen_transform(self):
        ds = generate_dataset()
        model = RobustPreprocessor.fit(r.features for r in ds.train)
        learned = (model.centers, model.scales)
        model.transform(r.features for r in ds.calibration)
        model.transform([(99999, -99999, None, 0)])
        self.assertEqual((model.centers, model.scales), learned)

    def test_no_observed_training_feature(self):
        with self.assertRaises(ValueError):
            RobustPreprocessor.fit([(None, 0, 0, 0)])

    def test_invalid_input(self):
        model = RobustPreprocessor.fit([(0, 0, 0, 0)])
        for rows in ([], [(0, 0)], [(nan, 0, 0, 0)], [(inf, 0, 0, 0)], [(True, 0, 0, 0)], [("0", 0, 0, 0)]):
            with self.subTest(rows=rows):
                with self.assertRaises(ValueError):
                    RobustPreprocessor.fit(rows)
                with self.assertRaises(ValueError):
                    model.transform(rows)

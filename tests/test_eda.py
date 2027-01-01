import unittest
from anomaly_detection.eda import describe, normal_summary


class EdaTests(unittest.TestCase):
    def test_missing_and_pairwise(self):
        result = describe([(1, 1, None, 0), (2, 2, 3, 0), (3, None, 4, 0)])
        self.assertEqual(result["channels"]["sensor_b"]["missing"], 1)
        pairs = result["pairwise_complete_correlations"]
        self.assertAlmostEqual(pairs["sensor_a:sensor_b"]["pearson"], 1.)
        self.assertIsNone(pairs["sensor_a:sensor_d"]["pearson"])
        self.assertEqual(pairs["sensor_a:sensor_b"]["count"], 2)

    def test_no_holdout_summary(self):
        result = normal_summary()
        self.assertEqual(set(result), {"train", "calibration"})
        self.assertEqual(result["train"]["observations"], 1200)
        self.assertEqual(result["calibration"]["observations"], 400)
        self.assertEqual(result, normal_summary())

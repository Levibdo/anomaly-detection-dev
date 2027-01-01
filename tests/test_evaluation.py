import unittest
from sklearn.metrics import average_precision_score
from anomaly_detection.evaluation import measure


class EvaluationTests(unittest.TestCase):
    def test_counts_and_metrics(self):
        m = measure([True, True, False, False], [0.9, 0.3, 0.8, 0.1], 0.5)
        self.assertEqual((m["tp"], m["fp"], m["fn"], m["tn"]), (1, 1, 1, 1))
        for key in ("precision", "recall", "f1", "false_positive_rate", "prevalence"):
            self.assertEqual(m[key], 0.5)
        self.assertAlmostEqual(m["average_precision"], (1 + 2/3)/2)

    def test_ties_and_ap_independent_reference(self):
        labels = [True, False, False, True, True, False]
        scores = [0.4, 0.4, 0.3, 0.3, 0.9, 0.2]
        result = measure(labels, scores, 0.4)
        self.assertEqual(result["alerts"], 1)
        self.assertAlmostEqual(result["average_precision"], average_precision_score(labels, scores))

    def test_undefined_metrics(self):
        m = measure([False, False], [0.1, 0.2], 0.5)
        for key in ("precision", "recall", "f1", "average_precision"):
            self.assertIsNone(m[key])
        self.assertEqual(m["false_positive_rate"], 0.)
        self.assertIsNone(measure([True], [0.1], 0.5)["false_positive_rate"])

    def test_invalid(self):
        for labels, scores, threshold in [([], [], 0.), ([True], [], 0.), ([1], [1.], 0.), ([True], [float("nan")], 0.), ([True], [1.], float("inf"))]:
            with self.subTest(labels=labels, scores=scores), self.assertRaises(ValueError):
                measure(labels, scores, threshold)

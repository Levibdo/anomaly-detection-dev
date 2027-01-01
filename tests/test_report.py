import json
import tempfile
import unittest
from pathlib import Path
from sklearn.metrics import average_precision_score
from anomaly_detection.evaluation import evaluate
from anomaly_detection.report import render_html, write_report


class HoldoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = evaluate()

    def test_exact_frozen_observations_and_counts(self):
        self.assertEqual(self.result["partitions"], {"train": 1200, "calibration": 400, "test": 800})
        self.assertEqual(len(self.result["observations"]), 800)
        labels = [r["injection_type"] is not None for r in self.result["observations"]]
        self.assertEqual(sum(labels), 60)
        for name, model in self.result["models"].items():
            self.assertEqual(model["tp"] + model["fn"], 60)
            self.assertEqual(model["fp"] + model["tn"], 740)
            self.assertEqual(model["tp"] + model["fp"], model["alerts"])
            self.assertEqual(sum(v["detected"] for v in model["recall_by_type"].values()), model["tp"])
            self.assertLessEqual(model["calibration_alerts"], 20)
            self.assertAlmostEqual(model["average_precision"], average_precision_score(labels, [r[name]["score"] for r in self.result["observations"]]))

    def test_deterministic_evaluation(self):
        self.assertEqual(self.result, evaluate())

    def test_offline_report_and_overwrite_protection(self):
        html = render_html(self.result)
        self.assertIn("Model comparison", html)
        self.assertIn("Recall by injected pattern", html)
        self.assertEqual(html.count("<svg "), 2)
        self.assertNotIn("<script", html)
        self.assertNotIn("https://", html)
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "generated"
            write_report(output, self.result)
            self.assertEqual(json.loads((output / "evaluation.json").read_text()), self.result)
            self.assertEqual((output / "index.html").read_text(), html)
            with self.assertRaises(FileExistsError):
                write_report(output, self.result)

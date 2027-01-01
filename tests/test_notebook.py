import contextlib
import io
import json
import unittest
from pathlib import Path


class NotebookCellsTests(unittest.TestCase):
    def test_initial_notebook_code_cells(self):
        path = Path(__file__).resolve().parents[1] / "notebooks" / "analysis.ipynb"
        notebook = json.loads(path.read_text(encoding="utf-8"))
        namespace = {}
        with contextlib.redirect_stdout(io.StringIO()) as captured:
            for cell in notebook["cells"]:
                if cell["cell_type"] == "code":
                    self.assertEqual(cell["outputs"], [])
                    self.assertIsNone(cell["execution_count"])
                    exec(compile("".join(cell["source"]), cell["id"], "exec"), namespace)
        self.assertIn("Calibration flags: 20 / 400", captured.getvalue())

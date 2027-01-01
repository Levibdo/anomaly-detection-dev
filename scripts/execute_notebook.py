"""Execute this repository's trusted, cleared notebook in its own venv kernel."""
import argparse
import os
from pathlib import Path
import sys

import nbformat
from jupyter_client.kernelspec import KernelSpecManager
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
KERNEL = "p09-anomaly"
SOURCE = ROOT / "notebooks" / "analysis.ipynb"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="New executed notebook path outside the source notebook")
    args = parser.parse_args()
    destination = args.output.absolute()
    if destination.exists() or destination.resolve() == SOURCE:
        raise SystemExit("Refusing to overwrite an existing notebook")
    if sys.prefix == sys.base_prefix:
        raise SystemExit("Run in the isolated notebook virtual environment")
    spec = KernelSpecManager().get_kernel_spec(KERNEL)
    if os.path.abspath(spec.argv[0]) != os.path.abspath(sys.executable):
        raise SystemExit("Kernel interpreter does not match this virtual environment")
    notebook = nbformat.read(SOURCE, as_version=4)
    # Execute only the repository's own source; no external or arbitrary notebook paths.
    executed = NotebookClient(
        notebook, timeout=120, kernel_name=KERNEL,
        resources={"metadata": {"path": str(ROOT)}},
        allow_errors=False,
    ).execute()
    cells = [c for c in executed.cells if c.cell_type == "code"]
    assert cells and all(c.execution_count is not None for c in cells)
    outputs = [o for c in cells for o in c.outputs]
    assert not any(o.output_type == "error" for o in outputs)
    html = [o.get("data", {}).get("text/html", "") for o in outputs]
    assert any("Model comparison" in h and h.count("<svg ") == 2 for h in html)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("x", encoding="utf-8") as out:
        nbformat.write(executed, out)
    print(f"Kernel verification passed: {len(cells)} code cells; report HTML with two score charts")


if __name__ == "__main__":
    main()

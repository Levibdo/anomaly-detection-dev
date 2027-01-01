# Notebook

`analysis.ipynb` uses the importable modules for normal train/calibration EDA, frozen detector fitting and held-out evaluation. Outputs are intentionally cleared in source control. The optional IPython display renders the same offline HTML as the CLI.

From the repository root on Linux x86_64 CPython 3.12, create a separate environment (if the directory does not already exist):

```sh
python3 -m venv .venv-notebook
.venv-notebook/bin/python -m pip install --only-binary=:all: --require-hashes -r requirements-notebook.lock
.venv-notebook/bin/python -m pip check
.venv-notebook/bin/python -m ipykernel install --prefix "$PWD/.venv-notebook" --name p09-anomaly
JUPYTER_PATH="$PWD/.venv-notebook/share/jupyter" .venv-notebook/bin/python scripts/execute_notebook.py --output reports/executed.ipynb
```

Use a fresh output path: the script refuses to overwrite. It verifies the kernel belongs to the executing venv and runs only the repository notebook. The VS Code notebook editor can select the isolated Python interpreter to inspect the interactive output. The kernel communicates locally; no server or external data is needed. Do not commit executed notebook outputs or expose a notebook server to a network.

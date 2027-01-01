# Owner-local validation — Linux Mint 22.2

Reproduction checklist (verified by owner on Linux Mint 22.2). Use only the artificial generator, not employer files.

1. Clone this repository in your own working directory, or inspect an existing clone (git status -sb, git rev-parse HEAD) before changing it. Do not reset, delete or overwrite existing work.
2. Check Python 3.12, x86_64 and free disk space. Create a new venv only if .venv is absent. No global installs.
3. Install `requirements.lock` using `.venv/bin/python -m pip install --only-binary=:all: --require-hashes -r requirements.lock`; run pip check.
4. Run `.venv/bin/python -m unittest discover -s tests -v`. Confirm 31 tests (or later approved count).
5. Generate report using `.venv/bin/python -m anomaly_detection.report --output reports/demo`. Use a fresh output directory, never overwrite an existing report. Open reports/demo/index.html in the browser using a local file URI.
6. Verify 800 test records, 60 injections, both model tables, four injection types, both score charts/timeline markers, threshold lines and false positives. Compare the confusion counts to docs/results.md (baseline TP=48 FP=36 FN=12 TN=704; Isolation Forest TP=24 FP=30 FN=36 TN=710). Compare exact results within numerical tolerance across the locked platform.
7. Open notebooks/analysis.ipynb in a locally isolated notebook kernel with the same locked runtime. Follow the separately locked kernel setup and headless command in notebooks/README.md; select .venv-notebook in VS Code for interactive review. Do not install globally or expose a notebook server to a network. Verify execution top to bottom and report charts. Do not commit notebook outputs.
8. Capture safe synthetic-only screenshots and summaries outside the repository. Check git status. Do not commit, push or publish. See release-readiness.md for the verified results and remaining limitations.

# Anomaly Detection

Reproducible educational portfolio project. **Current scope: synthetic data, train-only preprocessing, statistical baseline, Isolation Forest and offline comparison report.** Frozen holdout evaluation and owner-local Linux Mint verification are complete.

The project flags unusual multivariate observations in a simulated industrial sensor stream for human investigation. It does not diagnose equipment, control a process, or certify product quality. No company or real plant data is used.

## Reproduce the experiment

CPython 3.12 on Linux x86_64. Exact binary dependencies are locked and installed in an isolated virtual environment. From the repository root:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: --require-hashes -r requirements.lock
.venv/bin/python -m pip check
.venv/bin/python -m unittest discover -s tests -v
```

The generator returns in-memory observations; it does not read or write external files. Use `generate_dataset()` from `anomaly_detection.synthetic` for the deterministic split.

Run normal-partition exploratory analysis without reading holdout metrics:

```sh
.venv/bin/python -m anomaly_detection.eda
```

Generate an offline evaluation report in a new folder:

```sh
.venv/bin/python -m anomaly_detection.report --output reports/demo
```
Open `reports/demo/index.html` directly in your browser. The output directory must not already exist. No server or external data is required. The source notebook in `notebooks/analysis.ipynb` calls these same modules. Run in a Python 3.12 notebook kernel with the locked packages; the isolated headless kernel was verified on Linux Mint. A headless direct-cell test runs without Jupyter. For an actual isolated notebook kernel, see [notebook instructions](notebooks/README.md). Read [results and limitations](docs/results.md).

See [evaluation freeze](docs/evaluation-freeze.md) and [third-party packages](docs/third-party.md).

## Design

- [Requirements and evaluation protocol](docs/requirements.md)
- [Architecture](docs/architecture.md)
- [Development sequence](docs/development-plan.md)

## Key findings

On the fixed 800-observation synthetic holdout (60 injected anomalies), the statistical baseline detected 48 injections and raised 36 false positives (F1 66.67%); Isolation Forest detected 24 and raised 30 false positives (F1 42.11%). The simpler method performed better on this particular simulation; both had difficulty detecting correlation breaks. Do not generalize the result to real sensor streams.

## Validation and roadmap

- [Linux Mint reproduction checklist](docs/local-validation.md)
- [Portfolio summary and limitations](docs/portfolio-summary.md)
- Future research: independent holdout for multivariate correlation breaks, missingness stress tests and distribution shift. No real-data or live deployment is in scope.
- Tests and audits: GitHub Actions uses isolated Python environments, pinned actions and hashed wheels. See [validation and release notes](docs/release-readiness.md) for evidence and limits.

## License

Project source and documentation: [MIT](LICENSE). Dependencies retain their own licenses; see [third-party notices](docs/third-party.md). No dependency binaries, generated notebooks, reports or datasets are distributed. Synthetic parameters are arbitrary and must not be interpreted as operational specifications.

Developed with AI-assisted implementation and owner-led local validation. This is not a claim of unaided implementation or production readiness.

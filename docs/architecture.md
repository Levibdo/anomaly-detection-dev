# Architecture

```text
seed + synthetic protocol
       |
       +-- normal training ----> fit imputer + two detectors
       +-- normal calibration -> score using frozen fits -> thresholds
       +-- labeled holdout ----> score/flag -> compare to labels -> metrics/plots
```

Data contract: immutable Observation with UTC timestamp, four float-or-None values, and optional injected anomaly type. Dataset has immutable ordered train, calibration and test tuples. Only the feature tuple is passed to future model functions; neither timestamps nor labels enter feature preprocessing. The generator uses partition-specific seeds and uniform sampling without replacement for injected event positions, with separate RNG for missingness. It generates no artifacts or external requests.

Module layout: `synthetic.py` (implemented) for generator and split contract; `preprocessing.py`, `eda.py`, `baseline.py` and initial notebook (implemented); `detector.py` (implemented); `evaluation.py`, `report.py` (implemented); tests in `tests/`. The notebook will call importable modules rather than duplicate the implementation. Model fitting and score scaling must not use test rows. No serialized untrusted models or arbitrary input files in the MVP.

The foundation uses the standard library; the detector uses five exact binary runtime dependency pins in requirements.lock, audited in CI. A local venv is required. Notebook frontend installation is separate. CI is read-only, pinned actions, no secrets, no uploaded data. Generated outputs are excluded from version control. Public releases contain reviewed source and documentation only, separate from private development history.

## Preprocessing and statistical baseline

For each feature, compute the median and 1.4826 times the median absolute deviation of observed training readings only. Impute missing readings with that median, yielding standardized zero. A zero MAD substitutes scale 1.0 in these dimensionless synthetic channels; a wholly missing training feature is rejected. No missingness indicator is added. All-missing observations become zero standardized vectors and may be missed; this is a disclosed limitation, not proof of normality. Scores are max absolute standardized deviation. The calibration threshold is the nearest-rank 95th percentile (rank ceil(0.95*n)), and a score must be strictly greater to flag. Ties reduce the calibration alert rate. Thresholds are not evidence of physical limits.

EDA uses pairwise-complete Pearson correlations, reporting sample counts and null when undefined. It only shows normal train/calibration. The comparison now evaluates the frozen holdout only after both models and thresholds are fitted; see results.md.

Isolation Forest uses the same preprocessing procedure and its own calibration threshold; see evaluation-freeze.md for fixed parameters.

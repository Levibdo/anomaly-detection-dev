# Project 09 — Anomaly detection MVP

## Problem and intended use

A reviewer of a time-ordered sensor stream may miss unusual combinations or outliers when inspecting many observations manually. Compare an interpretable statistical baseline with an unsupervised multivariate detector to prioritize a review queue. This is a simulation and a data-science demonstration, not a production monitor, fault diagnosis, process controller or quality decision tool.

## Data protocol (version 1)

Only seeded artificial data, generated from scratch. Feature names and scales are illustrative; there is no real organization, equipment, material, process or operational limit represented. Use four dimensionless channels (sensor_a through sensor_d), minute-spaced UTC timestamps starting 2025-01-01, correlated normal signals with mild periodic variation and independent small noise; include missing readings. Four types of injected test anomalies: high single-channel spike, low single-channel spike, multichannel correlation break and joint shift. Labels identify injection, not demonstrated physical causes. Use a fixed default seed and independent random streams for partitions.

Chronological disjoint partitions: 1,200 training rows (normal), 400 calibration rows (normal), 800 final test rows (60 anomalies, 15 of each kind). This is a deliberately simplified normal-only training/calibration assumption. Missingness is synthetic and independent of labels, at one percent per reading. The timestamp and label/type are excluded from feature transformations and fitting. All preprocessing (median imputation, robust center/scale) fits training rows only. Missing values are never replaced using later observations. Empty or non-finite input after preprocessing must receive a documented explicit error or finite output, not silently disappear. Calibration scores determine both thresholds independently with a predeclared 95th percentile; do not refit or tune on final test features/labels. Freeze the configuration and record it before final evaluation; if a change is motivated by final results, mark the new test as exploratory and generate a distinct holdout.

## Required deliverables

- RF01: deterministic synthetic dataset, schema and disjoint chronological split.
- RF02: exploratory notebook with descriptive and missingness summaries; training/calibration only before freezing configuration.
- RF03: median/MAD-based normalized maximum-deviation score (explicit zero-scale behavior), fitted on training data.
- RF04: Isolation Forest on the same processed features; fixed random state, documented hyperparameters preselected before final test, consistent score direction.
- RF05: independent thresholds calibrated on normal calibration data; explicit strict comparison and tie behavior.
- RF06: held-out comparison with precision, recall, F1, PR-AUC (average precision), false-positive rate, confusion counts, and per-injection-type recall; handle undefined denominators explicitly.
- RF07: reproducible summary and charts of alert timing and false positives; report prevalence and number of observations, not a claim of real-world accuracy.
- RF08: automated tests (determinism, input validation, no leakage, numerical behavior, metric edge cases and end-to-end notebook/report) and CI.
- RF09: isolated local execution in Python venv (Docker optional, if scoped later); no service, credentials, network or external data required for inference.
- RF10: documentation and local demonstration; separate technical quality assessment (>=85/100, no critical defects) and autonomy; explicit authorization before public release and license.

Do not select a preferred detector based on a promised target. Evaluate the fixed methods and disclose sensitivity, false positive burden, class imbalance, concept drift, missingness, synthetic-to-real generalization, and optimistic normal-only training assumption. A detectable injection is not necessarily a dangerous situation, and an unflagged reading is not an assurance of safety.

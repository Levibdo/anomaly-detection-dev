# Evaluation freeze — protocol v1

This configuration was selected and committed with model code before scoring or metric computation on the final test partition. CI approved the frozen configuration before evaluation.

- Dataset: synthetic protocol v1, seed 20261231, chronological 1200/400/800 train/calibration/test partitions. Training and calibration are normal-only by construction. Test has 60 injected anomalies, 15 per type.
- Train-only preprocessing: median imputation, observed median and 1.4826*MAD scaling, zero MAD fallback 1.0. Same features and fitting procedure for both methods.
- Baseline: maximum absolute robust standardized feature value.
- Isolation Forest: scikit-learn 1.8.0, random_state=42, n_estimators=200, max_samples=min(256, number of training rows), max_features=1.0, contamination=auto, bootstrap=False, n_jobs=1. Score is negative score_samples, so larger is more anomalous. Model's own predict/decision_function is not used.
- Both thresholds: separate nearest-rank 95th percentile of 400 normal calibration scores, alert only strictly greater than threshold. No hyperparameter search, label-based tuning, test normalization or recalibration.
- Evaluation: calculate confusion counts, precision, recall, F1, false-positive rate, average precision (step-wise precision-recall summary), prevalence, alert count and recall per injection type. Report zero denominators as null/undefined. Report the default holdout as one synthetic experiment, not a real industrial estimate.
- Fit once on training, use calibration only for thresholds, then compute holdout scores and label comparison. Only labels from test flow into metrics. If any post-result change affects detector, threshold, generation or preprocessing, do not claim the same holdout is untouched; describe the change and use a new independently generated holdout for confirmation.
- No model serialization, external sources, real data, operational control or production decisions.

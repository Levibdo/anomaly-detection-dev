# Frozen holdout results — protocol v1

The evaluation configuration was frozen in the private development repository before the first holdout evaluation, following successful CI and dependency audit. No parameter, generator, imputation or threshold was changed based on these results.

Default seed 20261231; 800 test observations, 60 injections (7.5%), 740 without injection.

| Metric | Statistical baseline | Isolation Forest |
|---|---:|---:|
| True positives | 48 | 24 |
| False positives | 36 | 30 |
| False negatives | 12 | 36 |
| True negatives | 704 | 710 |
| Precision | 57.14% | 44.44% |
| Recall | 80.00% | 40.00% |
| F1 | 66.67% | 42.11% |
| False-positive rate (740 negatives) | 4.86% | 4.05% |
| Average precision | 81.50% | 49.97% |
| Alerts in 400 normal calibration samples | 20 | 20 |

## Injection types (15 per type)

| Pattern | Statistical baseline | Isolation Forest |
|---|---:|---:|
| High spike | 15/15 | 2/15 |
| Low spike | 15/15 | 7/15 |
| Correlation break | 5/15 | 1/15 |
| Joint shift | 13/15 | 14/15 |

The baseline performed better on this fixed synthetic holdout for recall, precision, F1 and average precision. Isolation Forest made six fewer false alerts and detected one more joint shift, but missed many more injected spikes. A plausible explanation is the baseline's maximum univariate deviation score aligns closely with the deliberately injected spikes. This is not a causal finding or proof that statistical models always outperform ML. Correlation breaks were poorly detected by both methods.

The 95th-percentile thresholds were selected using normal calibration only; they did not guarantee the same false-positive rate in the holdout. An alert does not imply a true equipment fault. Missing readings, imputation, small synthetic class counts, distribution drift and the intentionally clean training/calibration assumption all limit generalization. Do not tune on this test set and reuse it as an independent test.

## Reproduce

From the repository root in the locked Python environment: `python -m anomaly_detection.report --output reports/demo`. The directory must be new. Open `reports/demo/index.html` directly in a browser (no server needed). JSON includes the synthetic observations, score and alerts; generated artifacts are ignored by Git. The notebook calls the same modules; complete code cells and a separately locked headless notebook kernel are tested in CI; isolated kernel execution and the offline report visual review were verified on Linux Mint.

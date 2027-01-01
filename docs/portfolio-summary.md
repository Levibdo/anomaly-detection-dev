# Portfolio presentation — project summary

## Project description (EN)

Anomaly Detection — reproducible Python experiment comparing a robust median/MAD baseline and Isolation Forest on synthetic multivariate sensor observations. Uses chronological train/calibration/test partitions, train-only preprocessing, frozen thresholds, metrics and offline HTML/JSON reporting. Includes a Jupyter notebook, automated tests and CI. No production system, real plant data or claim of operational effectiveness.

## Descrição para currículo (PT-BR)

Desenvolvimento assistido por IA de experimento reproduzível em Python para detecção de anomalias em séries temporais sintéticas. Comparação entre baseline estatístico robusto e Isolation Forest, com prevenção de vazamento de dados, avaliação em conjunto de teste separado, relatórios HTML/JSON, notebook Jupyter e integração contínua.

## Talking points for interview

- Problem: reduce the effort of manually reviewing unusual multivariate observations; alerts support human investigation.
- Method: training-only median imputation and MAD scaling, independent normal calibration, fixed test set. Neither detector was tuned using test labels.
- Result: on 800 synthetic observations containing 60 injected anomalies, the baseline detected 48 (80% recall, 66.67% F1); Isolation Forest detected 24 (40% recall, 42.11% F1). The latter had six fewer false positives. This fixed simulation does not rank the methods universally.
- Limitations: synthetic-to-real transfer, normal-only training, missing readings, low detection of correlation breaks, drift and manual review of false positives. No equipment diagnosis, operational certification or quality approval.
- Development process: AI-assisted implementation and remote validation; owner-local execution completed; independent technical autonomy assessment remains separate. Do not represent generated code as unaided work.

## Acceptance evidence map

RF01–RF05: synthetic protocol, EDA, preprocessing, detectors and evaluation freeze. RF06–RF07: frozen comparison, results and report. RF08: tests, notebook and CI evidence. RF09: isolated setup reproduced on Mint. RF10: documentation and local visual evidence reviewed; technical quality accepted, MIT source license authorized; autonomy remains separate.

Source-only publication was authorized; no LinkedIn post is implied.

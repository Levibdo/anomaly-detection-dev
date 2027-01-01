# Validation and release notes — v0.1.0

The development snapshot was reproduced on Linux Mint 22.2, CPython 3.12.3 x86_64: hash-locked runtime and separate notebook environments, pip check, 31/31 automated tests, five notebook code cells executed without error, offline report and both score timelines visually reviewed, Git integrity and ignored generated files confirmed. The private-development CI also passed both jobs (runtime and notebook), including Chromium smoke and vulnerability scans with no known findings at scan time. The public repository runs independent CI.

The kernel warning noted unencrypted TCP. The default KernelManager IP was verified as 127.0.0.1. This is a local-only synthetic demonstration, not verification for production networking; do not expose a notebook server. The visual review used the offline HTML file, not an externally hosted service. No real data, user screenshots, generated reports or executed notebooks, credentials, private Git history, or dependency binaries are in the distribution.

The mentor technical review scored 93/100 under the portfolio quality rubric (threshold 85); this is not model accuracy or evidence of unaided technical autonomy. The owner performed local reproduction and visual checks. See results.md for confusion counts, metrics, and scientific limitations; no model, generator, threshold, preprocessing or locked dependencies were changed after the holdout assessment.

MIT license applies to project source; dependencies are installed separately and governed by their own licenses. See third-party.md. Future research: new independent holdout and correlation-break/missingness/drift stress tests. This is a source-only release, not an operational monitor.

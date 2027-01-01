# Third-party packages

Runtime dependencies are installed by the user from PyPI, not redistributed as binaries. Exact Linux x86_64 CPython 3.12 wheel hashes were collected from the official PyPI index, and are enforced with pip's require-hashes. A different platform is outside the verified lock.

| Package | Version | Upstream license |
|---|---|---|
| NumPy | 2.3.5 | BSD-3-Clause |
| SciPy | 1.17.0 | BSD-3-Clause |
| scikit-learn | 1.8.0 | BSD-3-Clause |
| joblib | 1.5.3 | BSD-3-Clause |
| threadpoolctl | 3.6.0 | BSD-3-Clause |

The scientific wheels also contain bundled components with their own notices (including OpenBLAS, LAPACK and GCC runtimes with GPL runtime exception and LGPL components); consult installed distribution license files. No wheels, shared libraries, serialized models or copied dependency code will be published. CI checks installed license file presence and audits known vulnerabilities separately. The project source is MIT-licensed; dependencies retain their own terms.

## Optional notebook environment

The full 42-package Python 3.12 Linux x86_64 notebook dependency set is recorded in requirements-notebook.lock (includes the five model packages). Wheel hashes were collected from the official PyPI index. A separate venv installs it and executes only the repository notebook; it does not start a web server. CI records license metadata/file presence and audits this set independently of the minimal runtime. Do not redistribute notebook dependency wheels or binaries.

### License metadata follow-up

Installed distributions of the exact locked versions were inspected for the three packages whose license expression/classifier was absent in the prior CI inventory. Their legacy License metadata and license text agree:

| Package | Version | License text |
|---|---|---|
| asttokens | 3.0.2 | Apache-2.0 |
| psutil | 7.2.2 | BSD-3-Clause |
| tzdata | 2026.6 | Apache-2.0 (Python package; consult upstream notices for the timezone database) |

CI checks the corresponding installed license text markers on hash-verified wheels. This is a source-only distribution review, not a comprehensive legal opinion or authorization to redistribute dependency binaries. The project source license is MIT.

GitHub Actions are pinned to official release commits: checkout v7.0.1 (3d3c42e5aac5ba805825da76410c181273ba90b1) and setup-python v7.1.0 (6d4fd22b20465ccc0f7354476588e8df7c9ca0e0). Both action manifests declare Node.js 24. Permissions and runtime package locks remain unchanged.

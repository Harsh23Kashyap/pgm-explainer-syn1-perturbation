# Environment

Setup on a fresh macOS or Linux machine with uv installed:

```
cd environment
uv sync --frozen
cd ..
OMP_NUM_THREADS=4 environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests
```

`uv sync --frozen` installs exactly what uv.lock pins (Python 3.12, numpy 2.1.3, scipy 1.14.1, networkx 3.4.2, torch 2.5.1 CPU, pytest 8.3.4). No credentials, network services or GPU are needed. The runners import the `prt` toolkit from ../../toolkit for seal checks and write-once outputs.

- Baseline on the development slice: `environment/.venv/bin/python scripts/run_baseline.py <attempt-name>`
- Sealed extension: `environment/.venv/bin/python scripts/run_extension.py` (refuses to start if the seal in results/freeze.json does not match, and refuses to overwrite results/extension/extension.json).

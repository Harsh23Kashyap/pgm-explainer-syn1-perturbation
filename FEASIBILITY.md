# Feasibility

- Machine: Apple M4 Pro laptop, CPU only, OMP_NUM_THREADS=4.
- Tools: uv 0.11.31, CPython 3.12.13 (uv-managed). Pinned packages (environment/pyproject.toml, resolved into environment/uv.lock, 31 packages): numpy 2.1.3, scipy 1.14.1, networkx 3.4.2, torch 2.5.1, pytest 8.3.4.
- Install commands used: `cd environment && UV_CACHE_DIR=<shared cache>/uv uv lock && uv sync` (lock 0.8 s, sync 13 s from the shared wheel cache).
- Lockfile sha256: environment/uv.lock ebacf3c28d7e5c2e87d14059bd7fed2421f9112df1562f52b18f8e58131ee336.
- Pinned inputs: paper PDF arXiv 2010.05788 v1, sha256 fbb0de5bc31559470aa109160fdd5745bd71eea5df9a24693d1a9ee84e6b3156. Authors' code read only at commit 715402aa9a014403815f518c4c7d9258eb49bbe9 (no license, kept in private/, nothing copied). No dataset download: Syn 1 is generated from a seed in src/pgmx.py.
- Preflight: 7 of 7 unit tests pass (`environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests`, 3.0 s). Development baseline attempt 2 took 5.9 s wall time including start-up (receipt results/receipts/baseline-2-seed0.json.gz); attempt 1 took 31.8 s wall time, most of it first-run imports.
- Extension cost estimate: 3 seeds of 400 targets, 2 perturbation arms each. From the slice timing (3.5 s for 100 targets), expected under 2 minutes in total. Estimate, unrun.
- Disk: environment/.venv is the only large item; results are a few MB.

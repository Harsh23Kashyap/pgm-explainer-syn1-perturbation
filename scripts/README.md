# scripts

- `run_baseline.py <attempt-name>`: development-slice baseline (seed 0, targets 300 to 399).
- `run_extension.py`: the sealed extension on seeds 1 to 3; checks the seal first and refuses to overwrite results/extension/extension.json.
- `analyze_extension.py`: the primary endpoint, intervals and checks, written to results/extension/analysis.json.

Run each with `environment/.venv/bin/python` from the package folder.

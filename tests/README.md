# tests

`test_pgmx.py` (8 tests) covers the Syn 1 generator and its ground truth, the mean no-op on constant features, the chi-square test on a constant column, explanation size, the extension's seal and overwrite refusals, and the analysis on a synthetic record. Run from the package folder:

```
OMP_NUM_THREADS=4 environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests
```

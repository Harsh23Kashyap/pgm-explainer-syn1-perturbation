# validate

- `validate_extension.py`: written from PROTOCOL.md and the Syn 1 metric without importing src/ or scripts/. Recomputes hits, per-seed accuracy, the difference, the bootstrap, discordant targets and the mechanism check from results/extension/extension.json, and plants 8 corruptions that it must reject. Writes results/extension-validation.json once.
- `compare_rerun.py`: compares results/rerun/ with results/extension/ under the protocol tolerance (0.01) and writes results/rerun.json once.

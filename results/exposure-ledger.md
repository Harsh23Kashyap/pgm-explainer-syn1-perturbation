# Exposure ledger

What was looked at before the seal, so the evaluation cohort stays untouched.

- 2026-12-02, seed 0 graph and model, targets 300 to 399: baseline attempt 1 (results/baseline/) and attempt 2 (results/baseline-2/), arms binary, mean and random. Also four quick GCN-only fits on seed 0 to pick the training setting (lr 0.001 or 0.01, 1000 or 3000 epochs, symmetric, L2-normalized sum and plain sum aggregation); test accuracy ranged from 0.386 to 0.900 on 70 nodes, no explainer was run in those fits and no output was kept beyond this note.
- 2026-12-02, seed 0: discriminating-power calculation from results/baseline-2/baseline.json (per-motif paired difference, 20 motifs).
- Seeds 1, 2 and 3 (the evaluation cohort): never generated, trained or explained before the seal.

# Baseline fidelity

Written on 2026-12-02 before the baseline ran. The Verdict section was added after the run.

## Reported

- Vu and Thai, NeurIPS 2020 (arXiv 2010.05788), Table 2, Syn 1 row: explanation accuracy 0.965 for PGM-Explainer, 0.947 for SHAP, 0.925 for GNNExplainer (original paper's number) and 0.729 for GNNExplainer (the authors' rerun).
- Table 1, Syn 1: GNN accuracy 97.9 percent, 800 perturbation samples.
- Accuracy is the number of explanation nodes inside the target's house motif divided by 5 times the number of explained targets (released evaluate_explanations.py, evaluate_syn_explanation; top-k with k = 5).

## Ours

- No released outputs, logs or Syn 1 checkpoint exist upstream (the repository holds a Syn 6 checkpoint only), so this is a small fresh run, not a replay.
- Development slice: graph and model seed 0, explained targets are nodes 300 to 399 (20 of the 80 motifs, 100 of the 400 house nodes). The perturbation samples still cover the 3-hop neighbourhoods of these targets, as in the released explain_range.
- Graph, GCN and explainer are reimplemented in src/pgmx.py from the paper and the read-only code. Differences from the paper: symmetric-normalized GCN with 1304 parameters (the paper's model has 1102 to 1548), no batch norm, no weight decay; chi-square from scipy chi2_contingency instead of pgmpy; ties in p-value broken by node order.
- Perturbation: random 0/1 features ("binary", the released code's mode 0), 800 samples, p = 0.5 per node, prediction threshold 0.1.
- Comparison: SHAP and GNNExplainer are not rerun (time box). The ordering checked here is PGM-Explainer above a random explainer that returns the target plus 4 random 3-hop neighbours. The full Table 2 ordering is unrun.

## Tolerance

- GCN test accuracy at least 0.90 (reported 0.979; a weaker model is acceptable if the explainer result holds).
- PGM-Explainer (binary) accuracy on the slice within 0.05 of 0.965, that is 0.915 or higher.
- PGM-Explainer accuracy above the random explainer by at least 0.20.
- If accuracy is below 0.915 the baseline is a discrepancy: it is recorded, and the extension is still sealed only if the binary arm beats the random arm by 0.20.

## Verdict

Two attempts on the development slice (seed 0, targets 300 to 399, 100 targets), both kept with receipts in results/receipts/.

- Attempt 1 (results/baseline/, symmetric-normalized GCN, lr 0.001, 1000 epochs): GCN test accuracy 0.686 on 70 test nodes, outside tolerance. Explainer accuracy: binary 0.916, mean 0.382, random 0.396. Rejected because the GCN missed its tolerance.
- Attempt 2 (results/baseline-2/, sum aggregation over A + I, lr 0.01, 1000 epochs): GCN train accuracy 0.971 on 560 nodes, test accuracy 0.900 on 70 nodes (63 of 70), inside tolerance. Explainer accuracy: binary 0.852, mean 0.382, random 0.396. 3.5 seconds of compute.
- Decision: discrepancy. Binary-perturbation PGM-Explainer scores 0.852, 0.113 below the reported 0.965 and outside the 0.05 tolerance. The ordering against the random explainer holds (0.852 against 0.396, a gap of 0.456, above the 0.20 floor), so by the rule stated above the extension is still sealed, on the attempt 2 configuration. No further tuning was done, to avoid fitting the baseline to the reported number. Likely contributors, untested: the model differs from the paper's GNNExplainer GCN (no batch norm, different aggregation and learning rate), and Syn 1 is regenerated from a different random graph.
- The SHAP and GNNExplainer rows of Table 2 were not rerun; the full Table 2 ordering is unrun.

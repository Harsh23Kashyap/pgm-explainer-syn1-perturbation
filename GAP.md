# Gap

## Demonstrated

PGM-Explainer (Vu and Thai, NeurIPS 2020, arXiv 2010.05788) explains a GNN prediction by perturbing node features in the target's L-hop neighbourhood, recording which nodes were perturbed and whose predictions changed, and keeping the nodes whose combined variable depends on the target's (chi-square, p < 0.05), with a Bayesian network fitted on top. On Syn 1 (BA-Shapes: 300-node Barabasi-Albert graph, 80 house motifs, constant node features) it reports explanation accuracy 0.965 against 0.947 for SHAP and 0.925 (original) or 0.729 (rerun) for GNNExplainer (Table 2), with 800 perturbation samples (Table 1). The guarantees in Theorems 1 to 3 are asymptotic and assume a perfect map exists.

## Reproducible here

Syn 1 is generated from a seed, the GCN has about 1.3k parameters and the explainer needs about 800 forward passes, so a full run takes seconds on a laptop CPU. Our reimplementation scored 0.852 on a 100-target development slice (BASELINE_FIDELITY.md, outside the 0.05 tolerance), with the ordering against a random explainer intact (0.852 against 0.396). SHAP and GNNExplainer were not rerun.

## Weakness

Section 3.1 of the paper says a perturbed node's features are set to the mean over all nodes. The released code (pgm_explainer.py, perturb_features_on_node, mode 0) instead draws random 0/1 features. On Syn 1 every node has the same constant feature vector, so the mean equals the original features and the described perturbation changes nothing: no prediction can move, every "prediction changed" bit is 0, and the chi-square test has no signal. If that holds, the reported Syn 1 accuracy depends on the code's perturbation, not the one in the text. The paper does not state which was used for Table 2.

## Prior work

The paper itself (Section 4.2) notes it could not reproduce GNNExplainer's numbers with default code. I did not search for later work on the perturbation choice (quick depth). The closest related point in the reading is the GNNExplainer paper's own Syn 1 setup (Ying et al., NeurIPS 2019, arXiv 1903.03894), which uses the same constant features; it explains through a learned edge mask, not feature perturbation, so the issue does not arise there.

## Outcomes

- Useful: mean perturbation scores at the random-explainer level (within 0.05 of it) while random 0/1 perturbation stays far above it (difference of 0.30 or more). This would show the text's method cannot produce the Table 2 Syn 1 result and the code's choice is what carries it.
- Tie: the two perturbations score within 0.05 of each other. The text and code would then be interchangeable here, and the mechanism argument would be wrong.
- Failure: the binary arm itself falls near the random level on fresh seeds, which would mean our reimplementation does not reproduce the method well enough to test anything.

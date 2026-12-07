# Paper selection

Speed-first selection (Harsh, 1 Dec): at most 2 candidates, take the first that passes the feasibility gate.

## Candidate 1: PGM-Explainer: Probabilistic Graphical Model Explanations for Graph Neural Networks

- Venue and year: NeurIPS 2020. arXiv 2010.05788 v1 (12 Oct 2020).
- Authors: Minh N. Vu (University of Florida) and My T. Thai (University of Florida), as printed on page 1 of the arXiv PDF. Thai is the second and last of 2 authors.
- Open access: https://arxiv.org/abs/2010.05788
- Code: https://github.com/vunhatminh/PGMExplainer (commit 715402aa9a014403815f518c4c7d9258eb49bbe9). No LICENSE file at the repository root (LICENSE, LICENSE.md and LICENSE.txt all return HTTP 404, checked 2026-12-02). The clone stays in private/ and is read only; public code must reimplement the mechanism.
- Data: the synthetic node classification datasets come from the GNNExplainer generator, https://github.com/RexYing/gnn-model-explainer, Apache License 2.0 (LICENSE file read 2026-12-02). Syn 1 (BA-Shapes) is a 300-node Barabasi-Albert graph with 80 five-node house motifs, 700 nodes in total (paper Table 4). It is generated from a seed, so no download is needed.
- Feasibility gate:
  - Authorship: pass (verified on the arXiv PDF).
  - Access: pass (arXiv PDF, sha256 fbb0de5bc31559470aa109160fdd5745bd71eea5df9a24693d1a9ee84e6b3156).
  - Artifact: partial. The code exists but carries no license, so the explainer has to be reimplemented. Reimplementing it means writing a perturbation loop, chi-square tests and a top-k cut, about 150 lines of numpy and PyTorch. pgmpy is on pip if the structure-learning step is wanted.
  - Data: pass (synthetic, generator under Apache 2.0).
  - Compute fit: pass, estimated. A 3-layer GCN with about 1.1k to 1.5k parameters on a 700-node graph, 1000 training epochs (paper Section 4.1), then 800 perturbation samples (Table 1, Syn 1). The upstream explain_range shares those samples across all 400 motif targets, so explaining costs about 800 forward passes plus 400 rounds of chi-square tests. My conservative estimate is under 10 minutes per run on an Apple CPU, which leaves room for the clean rerun inside 30 minutes. This is an estimate, unrun.
  - Scale: Syn 1 runs at the paper's own full scale (700 nodes, 400 explained targets), so the effect can show without any shrinking.
  - Result: PASS.
- Substance scores: scientific value 22/30, centrality 22/25, headroom 14/20, scale invariance 13/15, application and fit 7/10. Total 78/100.
  - Headroom notes: the paper says perturbed node features are set to the mean over all nodes (Section 3.1), but the released node code perturbs with random 0/1 features (pgm_explainer.py, perturb_features_on_node, mode 0). The paper also reports that its own GNNExplainer rerun scored below the original numbers (Table 2, for example 0.925 reported against 0.729 rerun on Syn 1). Both are concrete, checkable points.

## Candidate 2: not examined

Candidate 1 passed the gate, so per the speed-first rule no second paper was surveyed.

## Chosen paper

Chosen paper: PGM-Explainer (Vu and Thai, NeurIPS 2020, arXiv 2010.05788). It won because it is the first candidate to pass the gate. The primary result to reproduce is the Syn 1 row of Table 2: explanation accuracy 0.965 for PGM-Explainer, with SHAP at 0.947 and GNNExplainer at 0.925 (original) and 0.729 (the authors' rerun). It is a small PyTorch GCN on a public synthetic graph with an explanation-accuracy count, which fits the explainable-AI preference for this professor.

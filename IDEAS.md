# Ideas

## Candidates

1. Mean against random 0/1 perturbation on Syn 1. The paper's text and its code disagree, and constant features make the text's choice a no-op. Cost: one extra arm on the same pipeline.
2. Sample count sensitivity: accuracy at 100, 200, 400 and 800 perturbation samples. Table 1 fixes 800 for Syn 1 with no curve, and the chi-square test's power depends on it.
3. Top-k by p-value against the paper's no-top setting (p < 0.05 cut), to see how much of the accuracy comes from fixing k at the motif size, which uses ground-truth knowledge.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is GNNExplainer (Ying et al., NeurIPS 2019, https://arxiv.org/abs/1903.03894), which defines Syn 1 and uses a mask-based explainer, so it does not test feature perturbation choices. Whether later work already reports the mean-perturbation no-op is unknown.

## Chosen hypothesis

Candidate 1. Mechanism: on Syn 1 the mean over nodes equals every node's feature vector, so mean perturbation leaves the input unchanged, the fraction of samples with a changed prediction is exactly 0, and the chi-square p-values carry no information about the motif. Prediction: mean-perturbation accuracy is within 0.05 of a random explainer (target plus 4 random 3-hop neighbours), and random 0/1 perturbation exceeds mean perturbation by at least 0.30. A tie (difference under 0.05) or a mean arm well above random would refute it. On the development slice the values were 0.852 (binary), 0.382 (mean) and 0.396 (random).

# Findings

Paper: Vu and Thai, PGM-Explainer, NeurIPS 2020 (arXiv 2010.05788). Question: on Syn 1, does the explanation accuracy depend on the perturbation used in the released code (random 0/1 features) rather than the one described in Section 3.1 of the paper (features set to the mean over nodes)?

## Primary result

On 1200 targets (seeds 1 to 3, 400 house nodes each, 240 motifs), random 0/1 perturbation scored 0.822 explanation accuracy and mean perturbation scored 0.441. The difference D = 0.381, 95 percent cluster bootstrap interval 0.339 to 0.414 (half-width 0.038, precision floor 0.05). The preregistered target, D at least 0.30 with a lower bound above 0.20, is met. 996 of 1200 targets had different hit counts between the two arms (floor 30).

Per seed, binary accuracy was 0.845, 0.781 and 0.841; mean accuracy was 0.444, 0.444 and 0.4355.

## Control

The random explainer (the target plus 4 nodes drawn from its 3-hop neighbourhood) scored 0.454 pooled (0.4505, 0.4555, 0.456 per seed). Mean perturbation minus random explainer = -0.013, interval -0.025 to -0.001, inside the 0.05 equivalence margin. With mean perturbation the explainer performs like the random explainer here.

Mechanism check: in the mean arm the fraction of changed predictions was 0.0 on 3 of 3 seeds. Syn 1 gives every node the same constant feature vector, so the column mean equals the original input and no perturbation changes anything.

## How this differs from the paper

We read this as a difference in setup. The released code uses random 0/1 perturbation on Syn 1, and in our runs that setting gives the high accuracy. The mean perturbation described in Section 3.1, applied to Syn 1's constant features, leaves the input unchanged. In our runs, the method as described in the text scored at the random-explainer level on this dataset.

## What failed

The baseline did not reproduce the reported number. On the development slice (seed 0, 100 targets) binary accuracy was 0.852 against the reported 0.965, outside the 0.05 tolerance; on the evaluation seeds it was 0.822 pooled. The first baseline attempt was rejected because its GCN reached 0.686 test accuracy (tolerance 0.90). Likely contributors, untested: our GCN differs from the paper's model (no batch norm, sum aggregation, different learning rate), and Syn 1 is regenerated from a new random graph. The ordering of binary perturbation far above the random explainer holds.

## Checks

- A separate validator, written without importing the experiment code, recomputed accuracy, D and the bootstrap from the raw explanations: 64 of 64 checks pass, and 8 of 8 planted corruptions were rejected.
- A clean rerun in the same locked environment matched with 0 differences; 18 of 18 exact checks (hits, explanations, GCN fits) were identical.
- GCN test accuracy per seed was 0.957, 0.857 and 0.843, all at least the 0.80 floor.

## Limits

- Syn 1 only, with constant features. On datasets with varying features mean perturbation is not a no-op, and this study says nothing about them.
- Graph, GCN and explainer are reimplemented from the paper and the read-only released code; the chi-square test is scipy's, not pgmpy's.
- 3 seeds; seed-to-seed spread is measured on 3 points only.
- Same machine for the run and the rerun.

## Unrun

- SHAP and GNNExplainer reruns for the full Table 2 ordering.
- Syn 2 to Syn 6.
- A rerun on another machine (protocol tolerance 0.03).
- Tests of why the binary arm sits below 0.965 (for example batch norm or the paper's GCN).

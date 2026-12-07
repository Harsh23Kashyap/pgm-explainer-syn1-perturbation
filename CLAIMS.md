# Claims

Every sentence and number intended for the site or the email, with its evidence label and source.

## C1

On 1200 targets in Syn 1, PGM-Explainer with random 0/1 perturbation scored 0.822 explanation accuracy and with mean perturbation 0.441.

- Label: clean rerun
- Evidence: results/extension/analysis.json#/accuracy/binary, results/extension/analysis.json#/accuracy/mean, results/rerun.json#/matched
- Display values: 1200, 1, 0, 0.822, 0.441

## C2

The difference is 0.381, with a 95 percent interval of 0.339 to 0.414.

- Label: separately implemented local validation
- Evidence: results/extension/analysis.json#/D_binary_minus_mean, results/extension-validation.json#/recomputed/D_binary_minus_mean
- Display values: 0.381, 95, 0.339, 0.414

## C3

A random explainer scored 0.454, and mean perturbation minus random was -0.013 (interval -0.025 to -0.001).

- Label: separately implemented local validation
- Evidence: results/extension/analysis.json#/accuracy/random, results/extension/analysis.json#/mean_minus_random, results/extension-validation.json#/recomputed/mean_minus_random
- Display values: 0.454, -0.013, -0.025, -0.001

## C4

With mean perturbation no prediction changed on any of the 3 seeds, because every Syn 1 node has the same constant features.

- Label: actual local execution
- Evidence: results/extension/analysis.json#/mechanism_mean_changed
- Display values: 3, 1

## C5

996 of 1200 targets had different hit counts between the two perturbations.

- Label: actual local execution
- Evidence: results/extension/analysis.json#/discordant_targets
- Display values: 996, 1200

## C6

Our binary accuracy of 0.822 is below the reported 0.965; on the development slice it was 0.852 on 100 targets.

- Label: actual local execution
- Evidence: results/extension/analysis.json#/accuracy/binary, results/baseline-2/baseline.json#/arms, BASELINE_FIDELITY.md
- Display values: 0.822, 0.965, 0.852, 100

## C7

A separate validator passed 64 of 64 checks and rejected 8 of 8 planted corruptions; a clean rerun matched with 0 differences.

- Label: clean rerun
- Evidence: results/extension-validation.json#/passed, results/rerun.json#/differences
- Display values: 64, 8, 0

## C8

GCN test accuracy was 0.957, 0.857 and 0.843 on seeds 1 to 3.

- Label: actual local execution
- Evidence: results/extension/analysis.json#/gcn_test_acc
- Display values: 0.957, 0.857, 0.843, 1, 3

## C9

This is a difference in setup: the released code perturbs with random 0/1 features, while Section 3.1 describes mean perturbation, which leaves Syn 1 unchanged.

- Label: actual local execution
- Evidence: results/extension/analysis.json#/mechanism_mean_changed, PROTOCOL.md
- Display values: 3.1, 1, 0

## C10

SHAP and GNNExplainer were not rerun, and Syn 2 to Syn 6 are untested.

- Label: unrun
- Evidence: PROTOCOL.md
- Display values: 2, 6


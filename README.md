# Mean against random 0/1 perturbation in PGM-Explainer on Syn 1

[Open the interactive study](https://harsh23kashyap.github.io/pgm-explainer-syn1-perturbation/)

An independent study of "PGM-Explainer: Probabilistic Graphical Model Explanations for Graph Neural Networks" (Minh N. Vu and My T. Thai, NeurIPS 2020, arXiv 2010.05788); not affiliated with or endorsed by its authors.

Built by Harsh Kashyap.

## Question

On Syn 1, does PGM-Explainer's explanation accuracy depend on the perturbation used in the released code (random 0/1 features) rather than the one described in Section 3.1 of the paper (features set to the mean over nodes)?

## Finding

On 1200 targets (seeds 1 to 3, 400 house nodes each, 240 motifs), random 0/1 perturbation scored 0.822 explanation accuracy and mean perturbation scored 0.441. The difference is 0.381, with a 95 percent cluster bootstrap interval of 0.339 to 0.414. The preregistered target (difference at least 0.30, lower bound above 0.20) is met. 996 of 1200 targets had different hit counts between the two perturbations.

Control: a random explainer (the target plus 4 nodes drawn from its 3-hop neighbourhood) scored 0.454. Mean perturbation minus random explainer was -0.013 (interval -0.025 to -0.001), inside the 0.05 equivalence margin. In the mean arm no prediction changed on any of the 3 seeds, because every Syn 1 node has the same constant feature vector.

We read this as a difference in setup between the text of Section 3.1 and the released code. It applies to Syn 1's constant features and says nothing about datasets with varying features.

## What was reproduced, extended and built

- Reproduced (with a stated discrepancy): the Syn 1 explanation accuracy of PGM-Explainer. The paper reports 0.965. Our reimplementation reached 0.852 on the development slice (seed 0, 100 targets), outside the 0.05 tolerance, and 0.822 pooled on the evaluation seeds. See BASELINE_FIDELITY.md.
- Extended and measured: the mean perturbation of Section 3.1 against the released code's random 0/1 perturbation, under the sealed protocol in PROTOCOL.md (results/freeze.json).
- Built: a static site with a house inspector over the saved explanations (3 seeds, 400 targets each), showing both perturbations side by side, a next-differing-target control, finite playback and a JSON export with its own checker.

## Install and run

Python (uv, CPU only, no credentials):

```
cd environment && uv sync --frozen && cd ..
OMP_NUM_THREADS=4 environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests
```

- Seal check: `PYTHONPATH=../../toolkit python3 -B -m prt check-seal .`
- Sealed extension run (refuses to overwrite results/extension/): `environment/.venv/bin/python scripts/run_extension.py`, then `environment/.venv/bin/python scripts/analyze_extension.py`
- Validator (separate code, no import of src/): `environment/.venv/bin/python validate/validate_extension.py` writes results/extension-validation.json once and refuses to overwrite it.
- Rerun comparison: `environment/.venv/bin/python validate/compare_rerun.py` compares results/rerun/ with results/extension/ and writes results/rerun.json once.

Site (Node 20 or later):

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`SITE_BASE` sets the path the site is served under (default `./`). The preview binds 127.0.0.1.

## Evidence labels

- 0.822, 0.441 and the 1200-target denominator: clean rerun (same machine, 0 differences).
- The difference 0.381 and its interval, and the random-explainer control: separately implemented local validation (64 of 64 checks pass, 8 of 8 planted corruptions rejected).
- Mechanism check, discordant targets, GCN test accuracy (0.957, 0.857, 0.843): actual local execution.
- SHAP and GNNExplainer reruns, Syn 2 to Syn 6, a second-machine rerun: unrun.

## Limits

- Syn 1 only, with constant features.
- Graph, GCN and explainer are reimplemented; the chi-square test is scipy's, not pgmpy's.
- 3 seeds, so the seed-to-seed spread rests on 3 points.
- The run and the rerun used the same machine.
- Our binary accuracy (0.822) is below the reported 0.965; likely contributors (model details, a regenerated graph) are untested.

## Licenses and credits

Our code is under the MIT License (LICENSE). The Syn 1 construction follows GNNExplainer (Apache License 2.0). The authors' released code has no license file; it was read to check the code path behind Table 2 and nothing from it is copied here. Details in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.

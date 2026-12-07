# Substance

## What an expert learns

On Syn 1, PGM-Explainer's accuracy comes from the released code's random 0/1 perturbation (0.822 on 1200 targets), while the mean perturbation described in Section 3.1 changes no prediction and scores 0.441, close to a random explainer at 0.454.

## Strongest objection

Syn 1 has constant features by construction, so the mean-perturbation result is close to a tautology and says nothing about datasets with varying features, where the paper's description may work as written. Our binary arm also sits at 0.822 rather than the reported 0.965, so the reimplementation is not a full reproduction.

## Auditor verdict

Accept. All 10 claims trace to saved outputs or the protocol, the primary difference of 0.381 (0.339 to 0.414) was recomputed by a separate validator (64 of 64 checks) and matched by a clean rerun with 0 differences. The finding is narrow: it holds for Syn 1 only, and the objection above stands as a stated limit, not a defect. The reproduction gap (0.822 against 0.965) is reported on the site, in FINDINGS.md and in the email.

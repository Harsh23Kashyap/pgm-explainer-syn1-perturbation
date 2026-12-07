# UI spec: PGM-Explainer perturbation check

## Audience and job

Readers who know graph neural networks and want to check one thing in a few minutes: does PGM-Explainer's Syn 1 accuracy depend on which perturbation is used? The page lets them read the question and the paper's result, see what we reproduced and how far off we were, then open one house motif from our run and compare the two perturbations on its own nodes.

## Direction

- Product: an independent check of a GNN explainer on a synthetic graph where the right answer is known.
- Character: exact, patient, a little dry.
- World: a building inspector's sheet. Syn 1 is houses attached to a base graph, and the explainer's job is to name the 5 nodes of the house a target node sits in. An inspector ticks which rooms were found.
- Moment: the house glyph in the application, drawn from the real explanation nodes.
- Signature: the five-node house mark (roof, two eaves, two base corners), filled where the explanation found the node and outlined where it missed. It is used once in the header as a static mark and in the inspector.

## Type pairing

Gill Sans headings, Palatino text, Menlo for node ids and figures. All three are system fonts on macOS with fallbacks (Optima/Segoe UI, Book Antiqua/Georgia, ui-monospace). No web fonts are fetched.

## Palette and contrast

Neutral ramp tinted slightly toward grey-violet, one accent `#5a5a8a` (slate violet) for found nodes and the primary action. Second data colour for the mean arm is a warm grey `#8a7f72`, used only in the chart and the inspector's second column. Light: text `#24222b` on `#f6f5f2`, muted `#55525e`. Dark: text `#e9e7ee` on `#1c1b21`, accent `#b3b3dc`. Every pair is listed in palette.json and checked by the QA contrast step.

## Spacing

4px grid; steps 8, 16, 24, 32, 48. Content column 68ch for prose; the inspector uses `.stack-grid` so the two arm cards stack at enlarged text.

## Layout archetype

Inspection sheet split: first screen has the question and the paper's finding on the left and our measured result with its control on the right; then the chart, then the inspector, then disclosures (paper, reproduction, extension, methods and limits, evidence, sources and licences).

## Signature visualisation

House glyph per arm: 5 house positions; each node of the selected target's explanation is placed on its house position if it lies inside the house, or in a "outside the house" tray if not. Found positions are filled with the accent, missed ones outlined.

## Measured chart

One horizontal dot chart of pooled explanation accuracy: paper-reported binary 0.965, our binary 0.822, our mean 0.441, random explainer 0.454, axis 0 to 1. Values come from claims C1, C3 and C6.

## Control states

Buttons and selects: 44px minimum, 2px focus outline in the accent with 2px offset, hover is a surface step, disabled at reduced opacity with `aria-disabled`. Selected arm and seed use `aria-pressed`.

## Motion

One user-started walk through the 80 houses of the selected seed (Play, Pause), finite, 600 ms a step, paused on hidden tabs; under reduced motion the Play button is hidden and the inspector stays static.

## Copy tone

Plain statements with denominators. The first screen states the question and the paper's result; the difference in setup is in the extension section, stated as setup, not as a fault.

## References used

1. Building inspection checklists (ticked rooms per house): the inspector layout and the found/missed marks.
2. Edward Tufte's dot plots: the single measured chart as dots on one axis with direct labels, no bars.
3. The paper's own Figure on Syn 1 house motifs: the five-node house shape used for the glyph.
4. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e): quiet chrome, one accent, sentence-case labels, no glows.

## Not used

The /ui floating toolbar and WYSIWYG editor are left out: this is a static study page whose storage, controls and tab order are specified by the package standard and checked by QA.

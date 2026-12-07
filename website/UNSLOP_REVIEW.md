# Unslop review

Method: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), references/signs.md checked group by group against 3 QA screenshots (desktop home, tablet at 200% text, phone at 250% text).

## Direction

- Product: an independent check of PGM-Explainer on Syn 1, where the right explanation is known.
- Character: exact, patient, a little dry.
- World: a building inspector's sheet; Syn 1 is houses attached to a base graph.
- Moment: the house glyph in the inspector, drawn from the saved explanation nodes.
- Signature: the five-node house mark, filled where found and outlined where missed.

## Signs found and fixed

- Hero figure 0.822 broke across two lines at 250% text on a phone: size now scales with the viewport (2rem to 3rem) and the figure does not wrap.
- Node ids in the house glyph were set at 7px inside the SVG, hard to read on desktop: raised to 8px, still inside each node circle.
- Earlier QA run: the chart's fixed three-column rows and the seed fieldset's default min-content width pushed the page sideways at 200% and 250% text; the chart rows now stack label over track, and the control column can shrink.

## Signs checked and absent

- Surfaces and colour: no gradients, glows, blobs or glass; one accent (#5a5a8a) used for found nodes, the selected seed and the two primary actions; the mean arm uses a warm grey only in the chart and its card.
- Type: headings at weight 500, sentence case, no tracked uppercase labels, figures in one monospace format.
- Icons: no emoji; one line-drawn house mark.
- Copy: no greetings, exclamation marks or hype; every figure carries its denominator.
- Components: one chart with four dots on one axis, no sparklines, no badges.
- Motion: only the user-started playback; buttons change surface on hover and scale down slightly on press.

## Left as is

- The status line "Saved results loaded" stays visible as small muted text, since it is the live region that announces loading and errors.

# Data and licenses

## Data

- Syn 1 (BA-Shapes) is generated locally by src/pgmx.py make_syn1(seed): a 300-node Barabasi-Albert basis, 80 house motifs, 1 percent extra random edges, constant 10-dimensional features. No dataset is downloaded. The construction follows GNNExplainer (https://github.com/RexYing/gnn-model-explainer, Apache License 2.0) as cited in the paper's Section 4.1.
- Saved outputs in results/ (explanations, analyses, validation and rerun records) are produced by this package's code and released under the MIT License with it.

## Paper

- arXiv 2010.05788 v1, arXiv non-exclusive distribution license. The PDF is not redistributed here; the paper is cited and linked (https://arxiv.org/abs/2010.05788).

## Code

- Our code (src/, scripts/, tests/, validate/, website/ sources): MIT License, see LICENSE.
- Authors' released code (https://github.com/vunhatminh/PGMExplainer, commit 715402aa9a014403815f518c4c7d9258eb49bbe9): no license file. Read only, kept in private/, not copied into any public file.
- Python dependencies pinned in environment/uv.lock (numpy, scipy, networkx, torch, pytest) keep their own licenses and are installed, not vendored.
- Website build tools (vite, typescript) keep their own licenses in website/node_modules and are not shipped in website/dist.

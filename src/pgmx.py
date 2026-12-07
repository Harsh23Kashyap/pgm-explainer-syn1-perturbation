"""Syn 1 (BA-Shapes), a 3-layer GCN and a PGM-Explainer node explainer, written from the paper's description.

Graph construction follows the GNNExplainer Syn 1 recipe (Apache 2.0): 300-node Barabasi-Albert basis (m=5),
80 five-node houses attached at evenly spaced basis nodes, 1% extra random edges, constant 10-dim features.
"""
import numpy as np
import networkx as nx
import torch
from scipy.stats import chi2_contingency

N_BASIS, N_SHAPES, SHAPE = 300, 80, 5
HOUSE_EDGES = [(0, 1), (1, 2), (2, 3), (3, 0), (4, 0), (4, 1)]
HOUSE_ROLES = [1, 1, 2, 2, 3]


def make_syn1(seed, feat_dim=10):
    rng = np.random.default_rng(seed)
    g = nx.barabasi_albert_graph(N_BASIS, 5, seed=int(rng.integers(2**31)))
    labels = [0] * N_BASIS
    spacing = N_BASIS // N_SHAPES
    for s in range(N_SHAPES):
        start = N_BASIS + SHAPE * s
        g.add_edges_from((start + a, start + b) for a, b in HOUSE_EDGES)
        g.add_edge(start, s * spacing)
        labels += HOUSE_ROLES
    n = g.number_of_nodes()
    extra = int(round(0.01 * g.number_of_edges()))
    while extra:
        u, v = (int(x) for x in rng.integers(n, size=2))
        if u != v and not g.has_edge(u, v):
            g.add_edge(u, v)
            extra -= 1
    adj = nx.to_numpy_array(g, nodelist=range(n), dtype=np.float32)
    x = np.ones((n, feat_dim), dtype=np.float32)
    return adj, x, np.asarray(labels)


def ground_truth(node):
    base = node - (node - N_BASIS) % SHAPE
    return list(range(base, base + SHAPE))


AGG = "sum"


def norm_adj(adj, agg=None):
    """'sum': A + I, unnormalized, keeps degree information that constant features need. 'sym': D^-1/2 (A + I) D^-1/2."""
    a = adj + np.eye(adj.shape[0], dtype=np.float32)
    if (agg or AGG) == "sum":
        return torch.tensor(a)
    d = 1.0 / np.sqrt(a.sum(1))
    return torch.tensor(a * d[:, None] * d[None, :])


class GCN(torch.nn.Module):
    """Three graph convolutions, layer outputs concatenated, then a linear head (1304 parameters at 10/20/4)."""

    def __init__(self, d_in=10, hidden=20, n_cls=4):
        super().__init__()
        self.convs = torch.nn.ModuleList([torch.nn.Linear(d_in, hidden), torch.nn.Linear(hidden, hidden),
                                          torch.nn.Linear(hidden, hidden)])
        self.head = torch.nn.Linear(3 * hidden, n_cls)

    def forward(self, x, a):
        outs = []
        for conv in self.convs:
            x = torch.relu(a @ conv(x))
            outs.append(x)
        return self.head(torch.cat(outs, 1))


def train_gcn(adj, x, y, seed, epochs=1000, lr=0.01):
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    perm = rng.permutation(len(y))
    n_tr, n_va = int(0.8 * len(y)), int(0.1 * len(y))
    tr, te = perm[:n_tr], perm[n_tr + n_va:]
    model = GCN(x.shape[1], 20, int(y.max()) + 1)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    a, xt, yt = norm_adj(adj), torch.tensor(x), torch.tensor(y)
    for _ in range(epochs):
        opt.zero_grad()
        loss = torch.nn.functional.cross_entropy(model(xt, a)[tr], yt[tr])
        loss.backward()
        opt.step()
    model.eval()
    with torch.no_grad():
        pred = model(xt, a).argmax(1).numpy()
    return model, {"train_acc": float((pred[tr] == y[tr]).mean()), "test_acc": float((pred[te] == y[te]).mean()),
                   "n_test": int(len(te))}


def hop_neighbors(adj, node, hops):
    reach = np.zeros(adj.shape[0], dtype=bool)
    reach[node] = True
    frontier = reach.copy()
    for _ in range(hops):
        frontier = (adj[frontier].sum(0) > 0) & ~reach
        reach |= frontier
    return np.nonzero(reach)[0]


def perturb_rows(x, rows, mode, rng):
    """mode 'binary': random 0/1 features (released code, mode 0); mode 'mean': column mean over nodes (paper 3.1)."""
    out = x.copy()
    if mode == "binary":
        out[rows] = rng.integers(0, 2, size=(len(rows), x.shape[1])).astype(x.dtype)
    elif mode == "mean":
        out[rows] = x.mean(0)
    else:
        raise ValueError(mode)
    return out


def chi2_p(u, v):
    table = np.zeros((4, 4))
    np.add.at(table, (u, v), 1)
    table = table[table.sum(1) > 0][:, table.sum(0) > 0]
    if min(table.shape) < 2:
        return 1.0
    return float(chi2_contingency(table)[1])


def explain_range(model, adj, x, targets, n_samples, mode, seed, k=SHAPE, hops=3, pred_threshold=0.1):
    """Shared perturbation samples for every target, chi-square dependence with the target, top-k by p-value."""
    rng = np.random.default_rng(seed)
    a, xt = norm_adj(adj), torch.tensor(x)
    neigh = {t: hop_neighbors(adj, t, hops) for t in targets}
    nodes = np.unique(np.concatenate(list(neigh.values())))
    with torch.no_grad():
        soft = torch.softmax(model(xt, a), 1).numpy()
    cls = soft.argmax(1)
    s_mat = rng.integers(0, 2, size=(n_samples, len(nodes)))
    i_mat = np.zeros_like(s_mat)
    for r in range(n_samples):
        xp = perturb_rows(x, nodes[s_mat[r] == 1], mode, rng)
        with torch.no_grad():
            sp = torch.softmax(model(torch.tensor(xp), a), 1).numpy()
        i_mat[r] = (sp[nodes, cls[nodes]] + pred_threshold < soft[nodes, cls[nodes]]).astype(int)
    combined = s_mat * 2 + i_mat
    col = {int(v): j for j, v in enumerate(nodes)}
    explanations, changed = {}, float(i_mat.mean())
    for t in targets:
        cand = neigh[t]
        p = np.array([0.0 if v == t else chi2_p(combined[:, col[int(v)]], combined[:, col[int(t)]]) for v in cand])
        order = np.argsort(p, kind="stable")
        explanations[int(t)] = [int(v) for v in cand[order[:k]]]
    return explanations, {"fraction_prediction_changed": changed, "n_perturbed_nodes": int(len(nodes))}


def random_explain(adj, targets, seed, k=SHAPE, hops=3):
    rng = np.random.default_rng(seed)
    out = {}
    for t in targets:
        others = [int(v) for v in hop_neighbors(adj, t, hops) if v != t]
        out[int(t)] = [int(t)] + [int(v) for v in rng.choice(others, size=min(k - 1, len(others)), replace=False)]
    return out


def per_target_hits(explanations):
    return {t: sum(v in set(ground_truth(t)) for v in ex) for t, ex in explanations.items()}


def accuracy(explanations):
    hits = per_target_hits(explanations)
    return sum(hits.values()) / (SHAPE * len(hits))

import json
import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import pgmx  # noqa: E402


def test_syn1_shape_and_labels():
    adj, x, y = pgmx.make_syn1(0)
    assert adj.shape == (700, 700) and x.shape == (700, 10)
    assert (adj == adj.T).all() and np.diag(adj).sum() == 0
    assert (y[:300] == 0).all() and list(y[300:305]) == [1, 1, 2, 2, 3]


def test_ground_truth_is_own_house():
    assert pgmx.ground_truth(300) == [300, 301, 302, 303, 304]
    assert pgmx.ground_truth(699) == [695, 696, 697, 698, 699]


def test_mean_perturbation_is_noop_on_constant_features():
    x = np.ones((6, 10), dtype=np.float32)
    rng = np.random.default_rng(0)
    assert np.array_equal(pgmx.perturb_rows(x, np.array([1, 3]), "mean", rng), x)
    assert not np.array_equal(pgmx.perturb_rows(x, np.arange(6), "binary", rng), x)


def test_chi2_constant_column_is_independent():
    u = np.zeros(50, dtype=int)
    v = np.random.default_rng(0).integers(0, 4, 50)
    assert pgmx.chi2_p(u, v) == 1.0
    assert pgmx.chi2_p(v, v) < 1e-6


def test_explanations_have_k_nodes_and_include_target():
    adj, x, y = pgmx.make_syn1(0)
    model, _ = pgmx.train_gcn(adj, x, y, seed=0, epochs=5)
    ex, info = pgmx.explain_range(model, adj, x, [300, 301], 20, "mean", seed=0)
    assert info["fraction_prediction_changed"] == 0.0
    for t, nodes in ex.items():
        assert len(nodes) == 5 and t in nodes


def test_extension_refuses_without_valid_seal(tmp_path, monkeypatch):
    import run_extension
    monkeypatch.setattr(run_extension.integrity, "check_seal", lambda pkg: ["changed: PROTOCOL.md"])
    with pytest.raises(SystemExit, match="seal check failed"):
        run_extension.main(str(tmp_path))


def test_extension_refuses_to_overwrite(tmp_path, monkeypatch):
    import run_extension
    monkeypatch.setattr(run_extension.integrity, "check_seal", lambda pkg: [])
    (tmp_path / "extension.json").write_text(json.dumps({}))
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        run_extension.main(str(tmp_path))


def test_analysis_on_synthetic_record():
    import analyze_extension
    hits_a = {str(t): 5 for t in range(300, 700)}
    hits_b = {str(t): 2 for t in range(300, 700)}
    seed = {"gcn": {"test_acc": 0.9}, "arms": {"binary": {"hits": hits_a, "accuracy": 1.0},
                                                  "mean": {"hits": hits_b, "accuracy": 0.4, "fraction_prediction_changed": 0.0},
                                                  "random": {"hits": hits_b, "accuracy": 0.4}}}
    res = analyze_extension.analyze({"seeds": [seed, seed]})
    assert abs(res["D_binary_minus_mean"]["estimate"] - 0.6) < 1e-9
    assert res["mean_minus_random"]["ci95"] == [0.0, 0.0]
    assert res["discordant_targets"] == 800

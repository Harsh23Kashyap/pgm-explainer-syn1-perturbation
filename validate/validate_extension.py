"""Independent validator for results/extension/extension.json.

Written from PROTOCOL.md and the paper's Syn 1 metric only (hits inside the target's own house over 5 per
target). Does not import any producer code. Ground truth: house nodes are 300 to 699, house h holds
nodes 300 + 5h to 304 + 5h.
"""
import copy
import hashlib
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = "results/extension/extension.json"
REPORTED = "results/extension/analysis.json"
OUT = "results/extension-validation.json"
SEEDS = [1, 2, 3]
TARGETS = list(range(300, 700))
K = 5
N_NODES = 700
TOL = 1e-9
CI_TOL = 0.01


def sha256(path):
    with open(os.path.join(PKG, path), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def house(t):
    b = 300 + 5 * ((t - 300) // 5)
    return set(range(b, b + 5))


def motif_sums(hits):
    return np.array([sum(hits[t] for t in range(b, b + 5)) for b in range(300, 700, 5)], dtype=float)


def cluster_bootstrap(per_seed, reps=10000, rng_seed=2026):
    # PROTOCOL.md: resample seeds with replacement, then motifs within each drawn seed; percentile 95 percent
    rng = np.random.default_rng(rng_seed)
    stats = np.empty(reps)
    n = len(per_seed)
    for r in range(reps):
        picked = rng.integers(n, size=n)
        parts = []
        for i in picked:
            d = per_seed[i]
            parts.append(d[rng.integers(len(d), size=len(d))])
        stats[r] = np.concatenate(parts).mean() / (5 * K)
    return float(np.percentile(stats, 2.5)), float(np.percentile(stats, 97.5))


def validate(record, reported, with_bootstrap=True):
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    seeds = record.get("seeds", [])
    check("seed identities", [s.get("seed") for s in seeds] == SEEDS, str([s.get("seed") for s in seeds]))
    check("target range", record.get("targets") == [300, 699], str(record.get("targets")))
    check("n_samples is 800", record.get("n_samples") == 800, str(record.get("n_samples")))

    hits_by = {"binary": [], "mean": [], "random": []}
    acc_by = {"binary": [], "mean": [], "random": []}
    for s in seeds:
        sd = s.get("seed")
        for arm in ("binary", "mean", "random"):
            a = s["arms"][arm]
            hits = {int(t): v for t, v in a["hits"].items()}
            check(f"seed {sd} {arm}: hits keyed by the 400 targets in order",
                  list(hits) == TARGETS, f"{len(hits)} keys")
            if arm != "random":
                ex = {int(t): v for t, v in a["explanations"].items()}
                order_ok = list(ex) == TARGETS
                shape_ok = all(len(v) == K and len(set(v)) == K and v[0] == t and all(0 <= n < N_NODES for n in v)
                               for t, v in ex.items())
                check(f"seed {sd} {arm}: explanations keyed in order, 5 distinct nodes, target first",
                      order_ok and shape_ok, "")
                rec_hits = {t: len(set(v) & house(t)) for t, v in ex.items()}
                bad = [t for t in TARGETS if rec_hits.get(t) != hits.get(t)]
                check(f"seed {sd} {arm}: hits recomputed from explanations", not bad, f"{len(bad)} of 400 differ")
                hits = rec_hits if not bad else hits
                check(f"seed {sd} {arm}: n_perturbed_nodes 700", a.get("n_perturbed_nodes") == N_NODES,
                      str(a.get("n_perturbed_nodes")))
            check(f"seed {sd} {arm}: hits within 1 to 5", all(1 <= hits[t] <= K for t in hits if t in hits), "")
            acc = sum(hits[t] for t in TARGETS if t in hits) / (K * len(TARGETS))
            check(f"seed {sd} {arm}: accuracy recomputed", abs(acc - a["accuracy"]) < TOL,
                  f"recomputed {acc:.6f}, stored {a['accuracy']}")
            hits_by[arm].append(hits)
            acc_by[arm].append(acc)
        mc = s["arms"]["mean"]["fraction_prediction_changed"]
        check(f"seed {sd}: mechanism, mean-arm changed fraction is 0", mc == 0.0, str(mc))
        check(f"seed {sd}: GCN test accuracy at least 0.80 on 70 test nodes",
              s["gcn"]["test_acc"] >= 0.80 and s["gcn"]["n_test"] == 70,
              f"{s['gcn']['test_acc']:.4f} of {s['gcn']['n_test']}")

    recomputed = {"accuracy": acc_by}
    pairs = {"D_binary_minus_mean": ("binary", "mean"), "mean_minus_random": ("mean", "random")}
    for name, (a, b) in pairs.items():
        per_seed = [motif_sums(ha) - motif_sums(hb) for ha, hb in zip(hits_by[a], hits_by[b])]
        est = float(np.concatenate(per_seed).mean() / (5 * K)) if per_seed else float("nan")
        pooled = (sum(sum(h.values()) for h in hits_by[a]) - sum(sum(h.values()) for h in hits_by[b])) / (K * 1200)
        check(f"{name}: motif mean equals pooled target difference", abs(est - pooled) < TOL, f"{est:.6f} vs {pooled:.6f}")
        check(f"{name}: estimate matches analysis.json", abs(est - reported[name]["estimate"]) < TOL,
              f"recomputed {est:.6f}, reported {reported[name]['estimate']:.6f}")
        entry = {"estimate": est}
        if with_bootstrap:
            lo, hi = cluster_bootstrap(per_seed)
            rlo, rhi = reported[name]["ci95"]
            check(f"{name}: bootstrap interval matches analysis.json within {CI_TOL}",
                  abs(lo - rlo) <= CI_TOL and abs(hi - rhi) <= CI_TOL, f"recomputed [{lo:.4f}, {hi:.4f}]")
            entry["ci95"] = [lo, hi]
        recomputed[name] = entry
    disc = sum(int(hb[t] != hm[t]) for hb, hm in zip(hits_by["binary"], hits_by["mean"]) for t in TARGETS if t in hb)
    check("discordant targets match analysis.json and floor 30", disc == reported["discordant_targets"] and disc >= 30,
          f"{disc} of 1200")
    for arm in acc_by:
        check(f"per-seed {arm} accuracy matches analysis.json",
              all(abs(x - y) < TOL for x, y in zip(acc_by[arm], reported["accuracy"][arm])), str(acc_by[arm]))
    recomputed["discordant_targets"] = disc
    recomputed["primary_endpoint"] = recomputed["D_binary_minus_mean"]["estimate"]
    return checks, recomputed


def corruptions(record):
    out = []
    r = copy.deepcopy(record)  # reorder: swap two seeds
    r["seeds"][0], r["seeds"][1] = r["seeds"][1], r["seeds"][0]
    out.append(("reorder: swap seeds 1 and 2", r))
    r = copy.deepcopy(record)  # reorder targets within an arm
    h = r["seeds"][0]["arms"]["binary"]["explanations"]
    keys = list(h)
    keys[0], keys[7] = keys[7], keys[0]
    r["seeds"][0]["arms"]["binary"]["explanations"] = {k: h[k] for k in keys}
    out.append(("reorder: swap two targets' explanations order", r))
    r = copy.deepcopy(record)
    r["seeds"][0]["arms"]["binary"]["accuracy"] += 0.01
    out.append(("score change: binary accuracy plus 0.01", r))
    r = copy.deepcopy(record)
    t = next(k for k, v in r["seeds"][1]["arms"]["mean"]["hits"].items() if v < 5)
    r["seeds"][1]["arms"]["mean"]["hits"][t] += 1
    out.append(("score change: one mean-arm hit plus 1", r))
    r = copy.deepcopy(record)
    ex = r["seeds"][2]["arms"]["binary"]["explanations"]
    t = next(k for k, v in ex.items() if any(n not in house(int(k)) for n in v[1:]) is False)
    ex[t] = ex[t][:4] + [0]
    out.append(("membership change: replace a motif node in one explanation", r))
    r = copy.deepcopy(record)
    del r["seeds"][2]["arms"]["random"]["hits"]["699"]
    out.append(("membership change: drop one target", r))
    r = copy.deepcopy(record)
    a = r["seeds"][0]["arms"]
    a["binary"], a["mean"] = a["mean"], a["binary"]
    out.append(("label flip: swap binary and mean arms in seed 1", r))
    r = copy.deepcopy(record)
    r["seeds"][1]["arms"]["mean"]["fraction_prediction_changed"] = 0.02
    out.append(("mechanism change: mean-arm changed fraction 0.02", r))
    return out


def main():
    with open(os.path.join(PKG, RAW)) as f:
        record = json.load(f)
    with open(os.path.join(PKG, REPORTED)) as f:
        reported = json.load(f)
    checks, recomputed = validate(record, reported)
    passed = all(c["ok"] for c in checks)
    tests = []
    for name, bad in corruptions(record):
        try:
            cks, _ = validate(bad, reported, with_bootstrap=False)
            rejected = not all(c["ok"] for c in cks)
        except (KeyError, IndexError, TypeError, ValueError):
            rejected = True
        tests.append({"name": name, "rejected": rejected})
    result = {"validator": "validate/validate_extension.py",
              "inputs": {RAW: sha256(RAW), REPORTED: sha256(REPORTED)},
              "passed": passed and all(t["rejected"] for t in tests),
              "checks": checks, "corruption_tests": tests, "recomputed": recomputed}
    path = os.path.join(PKG, OUT)
    with open(path, "x") as f:
        json.dump(result, f, indent=1)
    print(f"passed={result['passed']} checks {sum(c['ok'] for c in checks)} of {len(checks)} ok, "
          f"corruptions rejected {sum(t['rejected'] for t in tests)} of {len(tests)}, D={recomputed['primary_endpoint']:.4f}")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())

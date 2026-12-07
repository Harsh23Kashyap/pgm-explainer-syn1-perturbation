"""Per-motif accuracy is motif hits over 25 (5 targets times k = 5). Primary endpoint D = acc(binary) - acc(mean) with a seed-then-motif cluster bootstrap (PROTOCOL.md, Analysis plan)."""
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402


def motif_hits(hits):
    return np.array([sum(hits[str(t)] for t in range(b, b + 5)) for b in range(300, 700, 5)], dtype=float)


def bootstrap(per_seed, reps=10000, rng_seed=2026):
    rng = np.random.default_rng(rng_seed)
    out = np.empty(reps)
    for r in range(reps):
        draws = [per_seed[i] for i in rng.integers(len(per_seed), size=len(per_seed))]
        out[r] = np.mean(np.concatenate([d[rng.integers(len(d), size=len(d))] for d in draws])) / 25
    return float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))


def analyze(record):
    seeds = record["seeds"]
    diff = lambda a, b: [motif_hits(s["arms"][a]["hits"]) - motif_hits(s["arms"][b]["hits"]) for s in seeds]
    result = {}
    for name, (a, b) in {"D_binary_minus_mean": ("binary", "mean"), "mean_minus_random": ("mean", "random")}.items():
        d = diff(a, b)
        lo, hi = bootstrap(d)
        result[name] = {"estimate": float(np.mean(np.concatenate(d)) / 25), "ci95": [lo, hi]}
    result["discordant_targets"] = sum(int(s["arms"]["binary"]["hits"][t] != s["arms"]["mean"]["hits"][t])
                                       for s in seeds for t in s["arms"]["binary"]["hits"])
    result["mechanism_mean_changed"] = [s["arms"]["mean"]["fraction_prediction_changed"] for s in seeds]
    result["gcn_test_acc"] = [s["gcn"]["test_acc"] for s in seeds]
    result["accuracy"] = {m: [s["arms"][m]["accuracy"] for s in seeds] for m in ("binary", "mean", "random")}
    return result


def main():
    if integrity.check_seal(PKG):
        sys.exit("seal check failed")
    with open(os.path.join(PKG, "results", "extension", "extension.json")) as f:
        record = json.load(f)
    with integrity.open_new(os.path.join(PKG, "results", "extension", "analysis.json")) as f:
        json.dump(analyze(record), f, indent=1)


if __name__ == "__main__":
    main()

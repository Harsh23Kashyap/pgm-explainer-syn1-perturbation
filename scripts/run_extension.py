"""Sealed extension runner: seeds 1, 2, 3, all 400 house nodes, binary vs mean perturbation vs random control."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import pgmx  # noqa: E402
from prt import integrity  # noqa: E402

SEEDS = (1, 2, 3)
TARGETS = list(range(300, 700))
N_SAMPLES = 800


def run_seed(seed):
    adj, x, y = pgmx.make_syn1(seed)
    model, fit = pgmx.train_gcn(adj, x, y, seed=seed)
    out = {"seed": seed, "gcn": fit, "arms": {}}
    for mode in ("binary", "mean"):
        ex, info = pgmx.explain_range(model, adj, x, TARGETS, N_SAMPLES, mode, seed=seed)
        out["arms"][mode] = {"accuracy": pgmx.accuracy(ex), "hits": pgmx.per_target_hits(ex), "explanations": ex, **info}
    rnd = pgmx.random_explain(adj, TARGETS, seed=seed)
    out["arms"]["random"] = {"accuracy": pgmx.accuracy(rnd), "hits": pgmx.per_target_hits(rnd)}
    return out


def main(out_dir=os.path.join(PKG, "results", "extension")):
    problems = integrity.check_seal(PKG)
    if problems:
        sys.exit(f"seal check failed: {problems}")
    final = os.path.join(out_dir, "extension.json")
    if os.path.exists(final):
        sys.exit(f"{final} exists; refusing to overwrite")
    os.makedirs(out_dir, exist_ok=True)
    progress = os.path.join(out_dir, "progress.jsonl")
    records = []
    for seed in SEEDS:
        t0 = time.time()
        rec = run_seed(seed)
        rec["seconds"] = round(time.time() - t0, 2)
        records.append(rec)
        integrity.append_progress(progress, {"seed": seed, "seconds": rec["seconds"], "gcn": rec["gcn"],
                                             **{m: a["accuracy"] for m, a in rec["arms"].items()}})
    with integrity.open_new(final) as f:
        json.dump({"seeds": records, "n_samples": N_SAMPLES, "targets": [TARGETS[0], TARGETS[-1]]}, f)


if __name__ == "__main__":
    main()

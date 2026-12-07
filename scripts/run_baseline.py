"""Development-slice baseline: seed 0, targets 300..399, binary and mean perturbation plus a random control."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import pgmx  # noqa: E402
from prt import integrity  # noqa: E402


def main():
    attempt = sys.argv[1] if len(sys.argv) > 1 else "baseline"
    OUT = os.path.join(PKG, "results", attempt)
    if os.path.exists(os.path.join(OUT, "baseline.json")):
        sys.exit(f"results/{attempt}/baseline.json exists; refusing to overwrite")
    os.makedirs(OUT, exist_ok=True)
    progress = os.path.join(OUT, "progress.jsonl")
    t0 = time.time()
    adj, x, y = pgmx.make_syn1(0)
    model, fit = pgmx.train_gcn(adj, x, y, seed=0)
    integrity.append_progress(progress, {"step": "train", "seconds": round(time.time() - t0, 2), **fit})
    targets = list(range(300, 400))
    record = {"attempt": attempt, "agg": pgmx.AGG, "seed": 0, "targets": [300, 399], "n_targets": len(targets), "gcn": fit, "n_samples": 800, "arms": {}}
    for mode in ("binary", "mean"):
        t1 = time.time()
        ex, info = pgmx.explain_range(model, adj, x, targets, 800, mode, seed=0)
        record["arms"][mode] = {"accuracy": pgmx.accuracy(ex), "hits": pgmx.per_target_hits(ex),
                                "seconds": round(time.time() - t1, 2), **info}
        integrity.append_progress(progress, {"step": mode, **{k: v for k, v in record["arms"][mode].items() if k != "hits"}})
    rnd = pgmx.random_explain(adj, targets, seed=0)
    record["arms"]["random"] = {"accuracy": pgmx.accuracy(rnd), "hits": pgmx.per_target_hits(rnd)}
    record["seconds_total"] = round(time.time() - t0, 2)
    with integrity.open_new(os.path.join(OUT, "baseline.json")) as f:
        json.dump(record, f, indent=1)
    print(json.dumps({k: (v["accuracy"] if isinstance(v, dict) and "accuracy" in v else v)
                      for k, v in record["arms"].items()}), fit, record["seconds_total"])


if __name__ == "__main__":
    main()

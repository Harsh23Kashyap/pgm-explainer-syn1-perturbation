"""Compare the clean rerun (results/rerun/) with the sealed run (results/extension/) by PROTOCOL.md Rerun tolerance.

Same machine: D and each arm's accuracy within 0.01. Hits and explanations are also compared exactly and
reported, but only the protocol's tolerance fields decide the match. Writes results/rerun.json (exclusive).
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOL = 0.01


def load(p):
    with open(os.path.join(PKG, p)) as f:
        return json.load(f)


def main():
    a, b = load("results/extension/analysis.json"), load("results/rerun/analysis.json")
    ra, rb = load("results/extension/extension.json"), load("results/rerun/extension.json")
    diffs, compared = [], []
    for key in ("D_binary_minus_mean", "mean_minus_random"):
        compared.append(f"analysis.{key}.estimate")
        d = abs(a[key]["estimate"] - b[key]["estimate"])
        if key == "D_binary_minus_mean" and d > TOL:
            diffs.append({"field": compared[-1], "sealed": a[key]["estimate"], "rerun": b[key]["estimate"]})
    for arm in ("binary", "mean", "random"):
        for i, (x, y) in enumerate(zip(a["accuracy"][arm], b["accuracy"][arm])):
            compared.append(f"analysis.accuracy.{arm}[{i}]")
            if abs(x - y) > TOL:
                diffs.append({"field": compared[-1], "sealed": x, "rerun": y})
    exact = {}
    for sa, sb in zip(ra["seeds"], rb["seeds"]):
        for arm in ("binary", "mean", "random"):
            exact[f"seed {sa['seed']} {arm} hits identical"] = sa["arms"][arm]["hits"] == sb["arms"][arm]["hits"]
            if arm != "random":
                exact[f"seed {sa['seed']} {arm} explanations identical"] = \
                    sa["arms"][arm]["explanations"] == sb["arms"][arm]["explanations"]
        exact[f"seed {sa['seed']} gcn identical"] = sa["gcn"] == sb["gcn"]
    rec = {"label": "clean rerun",
           "environment": "same locked uv environment (environment/uv.lock), no rebuild; python -B -I, "
                          "PYTHONDONTWRITEBYTECODE=1, XDG_CACHE_HOME and TORCH_HOME pointed at an empty temp dir, "
                          "minimal env; new output directory results/rerun/",
           "commands": ["cd ../../toolkit && python3 -m prt heavy -- "
                        "environment/.venv/bin/python -B -I -c <exec results/rerun/rerun_driver.py>",
                        "python3 validate/compare_rerun.py"],
           "compared": compared,
           "excluded_fields": ["seconds", "ci95 (same rng seed, compared informally via estimates)"],
           "tolerances": {"D_binary_minus_mean": TOL, "per-seed arm accuracy": TOL},
           "exact_checks": exact,
           "matched": not diffs, "differences": diffs}
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print(f"matched={rec['matched']} differences={len(diffs)} exact identical {sum(exact.values())} of {len(exact)}")


if __name__ == "__main__":
    sys.exit(main())

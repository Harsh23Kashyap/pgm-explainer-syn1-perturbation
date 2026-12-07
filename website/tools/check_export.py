"""Check an exported case file against the site's data.json: provenance, claim ids, and the case recomputed from saved explanations.

Usage: python3 website/tools/check_export.py <export.json> [data.json]
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def fail(msg):
    print("FAIL", msg)
    sys.exit(1)


def main():
    if len(sys.argv) < 2:
        fail("usage: check_export.py <export.json> [data.json]")
    exp = json.load(open(sys.argv[1]))
    data_path = sys.argv[2] if len(sys.argv) > 2 else next(
        (p for p in (os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")) if os.path.exists(p)), None)
    if not data_path:
        fail("no data.json found; build the site first")
    data = json.load(open(data_path))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        fail("data.json does not match its own data_sha256")
    for key in ("schema", "package_version", "data_sha256", "claim_ids", "exported_at", "case", "comparison"):
        if key not in exp:
            fail(f"export lacks {key}")
    if exp["data_sha256"] != data["data_sha256"] or exp["package_version"] != data["package_version"]:
        fail("export was made from different data")
    ids = {c["id"] for c in data["claims"]}
    if not exp["claim_ids"] or not set(exp["claim_ids"]) <= ids:
        fail(f"unknown claim ids {sorted(set(exp['claim_ids']) - ids)}")
    if exp.get("source_sha256") != data["source_sha256"]:
        fail("source hash differs")
    case = exp["case"]
    seed = next((s for s in data["cases"] if s["seed"] == case["seed"]), None)
    if seed is None or str(case["target"]) not in seed["targets"]:
        fail("seed or target not in the data")
    rule = data["house_rule"]
    t = case["target"]
    base = rule["first_node"] + rule["size"] * ((t - rule["first_node"]) // rule["size"])
    house = list(range(base, base + rule["size"]))
    if case["house_nodes"] != house:
        fail("house nodes do not match the house rule")
    saved = seed["targets"][str(t)]
    for arm in ("binary", "mean"):
        if case[arm] != saved[arm]:
            fail(f"{arm} case differs from the saved explanation")
        hits = sum(1 for n in case[arm]["explanation"] if n in house)
        if hits != case[arm]["hits"]:
            fail(f"{arm} hits {case[arm]['hits']} do not match {hits} recomputed from the explanation")
    if exp["comparison"]["binary_minus_mean_hits"] != case["binary"]["hits"] - case["mean"]["hits"]:
        fail("comparison does not match the two hit counts")
    print(f"PASS export: seed {case['seed']} node {t}, binary {case['binary']['hits']} and mean {case['mean']['hits']} of {rule['size']}, claims {', '.join(exp['claim_ids'])}")


if __name__ == "__main__":
    main()

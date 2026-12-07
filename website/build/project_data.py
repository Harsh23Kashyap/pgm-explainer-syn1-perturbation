"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
ARMS = ("binary", "mean")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    return json.load(open(os.path.join(PKG, rel)))


def project():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    assert load("results/rerun.json")["matched"] is True, "clean rerun did not match"
    claims = load("claims.json")["claims"]
    raw = load("results/extension/extension.json")
    lo, hi = raw["targets"]
    cases = []
    for s in raw["seeds"]:
        rows = {}
        for t in range(lo, hi + 1):
            k = str(t)
            rows[k] = {arm: {"explanation": s["arms"][arm]["explanations"][k], "hits": s["arms"][arm]["hits"][k]} for arm in ARMS}
        cases.append({"seed": s["seed"], "targets": rows})
    return {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "house_rule": {"first_node": lo, "last_node": hi, "size": 5},
        "cases": cases,
        "source": "results/extension/extension.json",
        "source_sha256": sha256(os.path.join(PKG, "results/extension/extension.json")),
    }


def main():
    data = project()
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()

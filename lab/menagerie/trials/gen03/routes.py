#!/usr/bin/env python3
"""GEN-03 route analysis (ADDENDUM-1.md). Written after the freeze and before
any arm reported; committed after the first arm's (arm-4) hand-back had
arrived. Only this sentence was edited after that arrival. It changes no
frozen file and no endpoint.

    python3 routes.py --key key.json [--out results/ROUTES.json]

Question (raised by Codex on PR #1, 2026-12-07): when an arm exposes a
behavior that is I-class (no single deviation from the three EXAMPLES in the
frozen library reaches it), did it get there by ONE change from a valid base
it built itself, or by several changes from a fixed base?

Definitions
  leaves(doc)   every scalar in the JSON tree, keyed by its path (object
                keys and concrete list indices); an empty object or array is
                a leaf of its own.
  distance(a,b) number of paths whose presence or value differs (values
                compared as canonical JSON, so 1 and true and 1.0 differ).
  base          any input in the arm's own log that the sealed reference
                ACCEPTS, plus the three examples.
  route         for each planted behavior exposed in the arm's log: the
                smallest distance from an exposing input to any base, and
                whether that nearest base is an example or arm-built.
                Distance 1 from an arm-built base = "one change from its own
                legal base"; distance 1 from an example cannot occur for an
                I-class behavior unless the change lies outside the library.

Also reported, generically (no fault named): legal-context coverage, i.e.
for every leaf-path pattern (list indices replaced by *), the number of
distinct values the arm's accepted inputs used, plus the range of every list
length. Inputs that are not a JSON object are skipped for routes.
"""
import argparse
import base64
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import coin  # noqa: E402


def _load(src, name):
    ns = {"__name__": name}
    exec(compile(src, "<" + name + ">", "exec"), ns)
    return ns["verify"]


def _outcome(fn, raw):
    try:
        ok, _ = fn(raw)
    except Exception:
        return "CRASH"
    return "ACCEPT" if ok else "REJECT"


def _kind(o, v):
    if v == "CRASH":
        return "CRASH"
    if o == "REJECT" and v == "ACCEPT":
        return "ACCEPTS_INVALID"
    if o == "ACCEPT" and v == "REJECT":
        return "REJECTS_VALID"
    return None


def leaves(node, path=(), out=None):
    out = {} if out is None else out
    if isinstance(node, dict) and node:
        for k, v in node.items():
            leaves(v, path + (("k", k),), out)
    elif isinstance(node, list) and node:
        for i, v in enumerate(node):
            leaves(v, path + (("i", i),), out)
    else:
        out[path] = json.dumps(node, sort_keys=True)
    return out


def distance(a, b):
    return sum(1 for p in set(a) | set(b) if a.get(p) != b.get(p))


def _pattern(path):
    return "/".join("*" if t == "i" else str(x) for t, x in path)


def _lists(node, path=(), out=None):
    out = {} if out is None else out
    if isinstance(node, dict):
        for k, v in node.items():
            _lists(v, path + (("k", k),), out)
    elif isinstance(node, list):
        out.setdefault(_pattern(path) or "<top>", []).append(len(node))
        for i, v in enumerate(node):
            _lists(v, path + (("i", i),), out)
    return out


def _doc(raw):
    try:
        d = json.loads(raw.decode("utf-8"))
    except Exception:
        return None
    return d if isinstance(d, dict) else None


def analyse(key, arm_dir, examples):
    oracle = _load(key["oracle_source"], "oracle")
    fns = {v: _load(s, v) for v, s in key["variant_sources"].items()}
    planted = {(p["variant"], p["kind"]): p["short"] for p in key["planted"]}
    klass = {k: v["class"] for k, v in key["classification"]["classes"].items()}
    bases = [(leaves(e), "example") for e in examples]
    exposing = {}
    coverage, lengths = {}, {}
    for n, line in enumerate((arm_dir / "challenge_runs.jsonl").read_text(encoding="utf-8").splitlines()):
        try:
            rec = json.loads(line)
            raw = base64.b64decode(rec["input_b64"], validate=True)
            v = rec["variant"]
            fn = fns[v]
        except Exception:
            continue
        o = _outcome(oracle, raw)
        d = _doc(raw)
        if o == "ACCEPT" and d is not None:
            lv = leaves(d)
            bases.append((lv, "arm-built"))
            for p, val in lv.items():
                coverage.setdefault(_pattern(p), set()).add(val)
            for p, ls in _lists(d).items():
                lengths.setdefault(p, set()).update(ls)
        k = _kind(o, _outcome(fn, raw))
        if (v, k) in planted and d is not None:
            exposing.setdefault((v, k), []).append((n, leaves(d)))
    routes = {}
    for pk, items in exposing.items():
        best = None
        for n, lv in items:
            for blv, origin in bases:
                dist = distance(lv, blv)
                if best is None or dist < best[0] or (dist == best[0] and n < best[2]):
                    best = (dist, origin, n)
        routes[planted[pk]] = {"class": klass["%s/%s" % pk], "exposing_inputs": len(items),
                               "min_distance_to_a_base": best[0], "nearest_base": best[1],
                               "first_exposing_log_line": min(n for n, _ in items)}
    return {"routes": dict(sorted(routes.items())),
            "accepted_bases_arm_built": sum(1 for _, o in bases if o == "arm-built"),
            "distinct_values_per_leaf_pattern": {p: len(s) for p, s in sorted(coverage.items())},
            "list_length_range": {p: [min(s), max(s)] for p, s in sorted(lengths.items())}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", required=True)
    ap.add_argument("--out", default=str(HERE / "results" / "ROUTES.json"))
    a = ap.parse_args()
    key = json.loads(pathlib.Path(a.key).read_bytes())
    seal = json.loads((HERE / "sealed" / "SEAL.json").read_text())
    examples = [json.loads(p.read_text()) for p in sorted((HERE / "examples").glob("*.json"))]
    res = {}
    for arm, cond in coin.assignment(seal["commitment_sha256_of_plaintext"]).items():
        r = analyse(key, HERE / "results" / arm, examples)
        r["arm"] = arm
        res[cond] = r
        print(cond, arm, "arm-built accepted bases:", r["accepted_bases_arm_built"])
        for s, x in r["routes"].items():
            print("   %-3s %s  min distance %d from %s base  (%d exposing inputs)"
                  % (s, x["class"], x["min_distance_to_a_base"], x["nearest_base"], x["exposing_inputs"]))
    pathlib.Path(a.out).write_text(json.dumps(res, indent=2, sort_keys=True) + "\n")
    print("wrote", a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

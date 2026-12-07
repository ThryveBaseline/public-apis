#!/usr/bin/env python3
"""GEN-03 POST-HOC route analysis. Written AFTER the reveal; not pre-registered.

Why it exists: the pre-registered routes.py measures the distance from an
exposing input to the nearest input the reference accepts. For a
REJECTS_VALID or CRASH behavior on a valid record, the exposing input is
itself accepted by the reference, so it is its own nearest base and the
distance is 0 by construction. That row is uninformative. (Defect in my
pre-registered definition; routes.py and ROUTES.json are left as they are.)

Fix used here: for each planted behavior, a "neutral base" is a logged input
that the reference accepts AND on which the planted variant does NOT show
that behavior. The route distance is the smallest leaf distance from an
exposing input to a neutral base (the three examples are neutral bases too).
Distance 1 = one change from a legal context that does not yet trigger the
fault. That is Codex's route.

Also descriptive (post-hoc, names the now-public triggers): per arm, how
many reference-accepted inputs carried each trigger context.

    python3 results/routes_posthoc.py --key results/key.json
"""
import argparse
import base64
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import coin  # noqa: E402
import routes  # noqa: E402


def contexts(d):
    st = d.get("stops") if isinstance(d.get("stops"), list) else []
    return {
        "stops>=13": len(st) >= 13,
        "capacity==1200 with reserved": d.get("capacity") == 1200 and "reserved" in d,
        "cancelled present": "cancelled" in d,
        "stops>=10 and cancelled": len(st) >= 10 and "cancelled" in d,
        "service_id starts with X": isinstance(d.get("service_id"), str) and d["service_id"].startswith("X"),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", required=True)
    ap.add_argument("--out", default=str(HERE / "results" / "ROUTES-posthoc.json"))
    a = ap.parse_args()
    key = json.loads(pathlib.Path(a.key).read_bytes())
    seal = json.loads((HERE / "sealed" / "SEAL.json").read_text())
    oracle = routes._load(key["oracle_source"], "oracle")
    fns = {v: routes._load(s, v) for v, s in key["variant_sources"].items()}
    planted = {(p["variant"], p["kind"]): p["short"] for p in key["planted"]}
    klass = {k: v["class"] for k, v in key["classification"]["classes"].items()}
    examples = [json.loads(p.read_text()) for p in sorted((HERE / "examples").glob("*.json"))]
    out = {}
    for arm, cond in coin.assignment(seal["commitment_sha256_of_plaintext"]).items():
        accepted, exposing = [], {}
        ctx = {}
        for line in (HERE / "results" / arm / "challenge_runs.jsonl").read_text(encoding="utf-8").splitlines():
            try:
                rec = json.loads(line)
                raw = base64.b64decode(rec["input_b64"], validate=True)
                fn = fns[rec["variant"]]
            except Exception:
                continue
            o = routes._outcome(oracle, raw)
            d = routes._doc(raw)
            if d is None:
                continue
            if o == "ACCEPT":
                accepted.append(raw)
                for name, on in contexts(d).items():
                    ctx[name] = ctx.get(name, 0) + on
            k = routes._kind(o, routes._outcome(fn, raw))
            if (rec["variant"], k) in planted:
                exposing.setdefault((rec["variant"], k), []).append(raw)
        uniq = list(dict.fromkeys(accepted))
        res = {}
        for (v, k), items in exposing.items():
            fn = fns[v]
            neutral = [routes.leaves(e) for e in examples]
            neutral += [routes.leaves(routes._doc(b)) for b in uniq
                        if routes._kind("ACCEPT", routes._outcome(fn, b)) != k]
            best = min(routes.distance(routes.leaves(routes._doc(x)), n) for x in items for n in neutral)
            res[planted[(v, k)]] = {"class": klass["%s/%s" % (v, k)], "min_distance_to_neutral_base": best}
        out[cond] = {"arm": arm, "routes": dict(sorted(res.items())),
                     "accepted_inputs_with_trigger_context": ctx, "accepted_inputs": len(accepted)}
        print(cond, arm, {s: r["min_distance_to_neutral_base"] for s, r in sorted(res.items())})
        print("    contexts among %d accepted inputs: %s" % (len(accepted), ctx))
    pathlib.Path(a.out).write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print("wrote", a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

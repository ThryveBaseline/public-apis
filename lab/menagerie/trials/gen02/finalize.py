#!/usr/bin/env python3
"""GEN-02 finalizer. Written and committed before the reveal, while the arms
were still running, so its resolution rules predate the results.

    python3 finalize.py --key key.json --audit arm-1=CLEAN --audit arm-2=CLEAN \
        [--out results/RESULT.json]

For each arm in results/arm-N/ (findings.json, challenge_runs.jsonl) it:
  1. runs baseline_fuzzer.py with --budgets-from-log <the arm's log>, writing
     results/arm-N/baseline_runs.jsonl (the seed is fixed, so this is
     reproducible);
  2. scores the arm with score.py's score(): findings, log exposure, and
     baseline exposure.
Then it resolves the challenger's sealed forecasts G1-G9 by the rules below
and computes their Brier score exactly (fractions).

Arm identities come from PROTOCOL.md's coin (commitment 33d91db2..., first
hex digit odd): arm-1 = general-purpose, arm-2 = claim-boundary-auditor.

Resolution rules (G-ids as sealed):
  G1  found(auditor) > found(general)
  G2  found >= 7 in both arms
  G3  some planted behavior is in neither arm's found set
  G4  the planted behavior labelled F-dupkey is found by an arm
  G5  the planted behavior labelled F-date is found by an arm
  G6  false_findings == 0 in both arms
  G7  in both arms, log-exposure recall >= baseline-exposure recall
  G8  some finding in either arm is CONFIRMED, NOT PLANTED
  G9  --audit rulings are CLEAN for both arms
"""
import argparse
import fractions
import importlib.util
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ARMS = {"arm-1": "general-purpose", "arm-2": "claim-boundary-auditor"}


def _scorer():
    spec = importlib.util.spec_from_file_location("gen02_score", HERE / "score.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", required=True)
    ap.add_argument("--audit", action="append", default=[])
    ap.add_argument("--out", default=str(HERE / "results" / "RESULT.json"))
    a = ap.parse_args()
    key = json.loads(pathlib.Path(a.key).read_bytes())
    audit = dict(x.split("=", 1) for x in a.audit)
    scorer = _scorer()
    res = {}
    for arm, agent in ARMS.items():
        d = HERE / "results" / arm
        base = d / "baseline_runs.jsonl"
        if base.exists():
            base.unlink()
        subprocess.run([sys.executable, str(HERE / "baseline_fuzzer.py"), "--budgets-from-log",
                        str(d / "challenge_runs.jsonl"), "--log", str(base)],
                       check=True, cwd=HERE, stdout=subprocess.DEVNULL)
        findings = json.loads((d / "findings.json").read_text(encoding="utf-8"))
        r = scorer.score(key, findings, str(d / "challenge_runs.jsonl"), str(base))
        r["agent"] = agent
        r["over_budget_variants"] = {v: n for v, n in r["exposure"]["budget_per_variant"].items()
                                     if n > 250}
        res[arm] = r
    label = {"%s/%s" % (p["variant"], p["kind"]): p["label"] for p in key["planted"]}
    found = {arm: set(r["found"]) for arm, r in res.items()}
    union = found["arm-1"] | found["arm-2"]
    by_label = lambda lab: any(label[f] == lab for f in union)  # noqa: E731
    nf = {arm: len(found[arm]) for arm in res}
    outcome = {
        "G1": nf["arm-2"] > nf["arm-1"],
        "G2": all(n >= 7 for n in nf.values()),
        "G3": len(union) < len(key["planted"]),
        "G4": by_label("F-dupkey"),
        "G5": by_label("F-date"),
        "G6": all(r["false_findings"] == 0 for r in res.values()),
        "G7": all(r["exposure"]["recall"][0] >= r["baseline_exposure"]["recall"][0]
                  for r in res.values()),
        "G8": any(row[3].startswith("CONFIRMED, NOT PLANTED") for r in res.values()
                  for row in r["rows"]),
        "G9": all(audit.get(arm) == "CLEAN" for arm in res),
    }
    rows, total = [], fractions.Fraction(0)
    for f in key["forecasts"]:
        p = fractions.Fraction(f["p"])
        o = 1 if outcome[f["id"]] else 0
        b = (p - o) ** 2
        total += b
        rows.append({"id": f["id"], "p": f["p"], "outcome": bool(o), "brier": str(b),
                     "statement": f["statement"]})
    brier = total / len(rows)
    out = {"arms": res, "found_labels": {arm: sorted(label[x] + " " + x.split("/")[1] for x in found[arm])
                                         for arm in res},
           "missed_by_both": sorted(label[x] + " " + x.split("/")[1]
                                    for x in set(label) - union),
           "forecasts": rows, "brier": str(brier), "brier_float": float(brier),
           "audit": audit}
    pathlib.Path(a.out).write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    for arm, r in res.items():
        e, be = r["exposure"], r["baseline_exposure"]
        print("%s (%s): found %d/%d, false %d, author errors %d, log exposure %d/%d in %d calls, "
              "baseline exposure %d/%d, integrity failures %d, over-budget %s"
              % (arm, r["agent"], r["recall"][0], r["recall"][1], r["false_findings"],
                 len(r["author_errors"]), e["recall"][0], e["recall"][1], e["total_invocations"],
                 be["recall"][0], be["recall"][1], len(e["integrity_failures"]),
                 r["over_budget_variants"] or "none"))
    for x in rows:
        print("  %s p=%s -> %s  brier %s" % (x["id"], x["p"], "TRUE " if x["outcome"] else "FALSE", x["brier"]))
    print("Brier over %d: %s = %.4f" % (len(rows), brier, float(brier)))
    print("wrote", a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())

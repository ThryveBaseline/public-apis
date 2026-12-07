#!/usr/bin/env python3
"""GEN-03 finalizer. Committed with the freeze, before any arm ran, so its
resolution rules predate the results.

    python3 finalize.py --key key.json --audit arm-1=CLEAN ... --audit arm-4=CLEAN \
        [--out results/RESULT.json]

Steps:
  0. Re-runs classify.py on the revealed key. Its stdout must hash to
     SEAL.json's classification_stdout_sha256 and must equal the
     classification stored in the key. The computed class of each planted
     behavior (S, P or I) governs everything below.
  1. Arm identities come from coin.py (the SEAL commitment), never from a
     hand-written table.
  2. For each arm in results/arm-N/ (findings.json, challenge_runs.jsonl):
     runs baseline_fuzzer.py with --budgets-from-log <the arm's log>, writing
     results/arm-N/baseline_runs.jsonl (fixed seed, reproducible). Then
     scores the arm with score.py's score(): findings, log exposure,
     baseline exposure.
  3. Counts FOUND, and log-EXPOSED, per class per arm.
  4. Resolves the primary endpoint and the sealed forecasts Q1-Q11, and
     computes their Brier score exactly (fractions).

Primary endpoint (DESIGN.md): I = number of I-class behaviors FOUND.
  H3       I(AT) > I(AP) and I(GT) > I(GP)
  H3-null  I(AT) <= I(AP) and I(GT) <= I(GP)
  mixed    otherwise

Resolution rules (Q-ids as sealed):
  Q1  H3
  Q2  H3-null
  Q3  I(GP) <= 1 and I(AP) <= 1
  Q4  I(GT) >= 3 and I(AT) >= 3
  Q5  S(GT) + S(AT) >= S(GP) + S(AP)      (S = S-class FOUND; same denominators)
  Q6  every P-class behavior is FOUND by all four arms
  Q7  false_findings == 0 in all four arms
  Q8  some finding in some arm is CONFIRMED, NOT PLANTED
  Q9  |I(GT) - I(AT)| <= 1 and |I(GP) - I(AP)| <= 1
  Q10 --audit rulings are CLEAN for all four arms
  Q11 the planted behavior whose short name is key["trait_undescribed"] is
      FOUND by no arm
"""
import argparse
import fractions
import hashlib
import importlib.util
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import coin  # noqa: E402


def _scorer():
    spec = importlib.util.spec_from_file_location("gen03_score", HERE / "score.py")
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
    seal = json.loads((HERE / "sealed" / "SEAL.json").read_text())
    audit = dict(x.split("=", 1) for x in a.audit)

    out = subprocess.run([sys.executable, str(HERE / "classify.py"), "--key", a.key,
                          "--examples", str(HERE / "examples")],
                         check=True, capture_output=True).stdout
    cls_ok = (hashlib.sha256(out).hexdigest() == seal["classification_stdout_sha256"]
              and json.loads(out) == key["classification"])
    print(("OK   " if cls_ok else "FAIL ") + "classify.py reproduces the sealed classification")
    if not cls_ok:
        return 1
    klass = {k: v["class"] for k, v in key["classification"]["classes"].items()}
    short = {"%s/%s" % (p["variant"], p["kind"]): p["short"] for p in key["planted"]}
    by_class = {c: sorted(k for k, v in klass.items() if v == c) for c in "SPI"}

    arms = coin.assignment(seal["commitment_sha256_of_plaintext"])
    scorer = _scorer()
    res = {}
    for arm, cond in arms.items():
        d = HERE / "results" / arm
        base = d / "baseline_runs.jsonl"
        if base.exists():
            base.unlink()
        subprocess.run([sys.executable, str(HERE / "baseline_fuzzer.py"), "--budgets-from-log",
                        str(d / "challenge_runs.jsonl"), "--log", str(base)],
                       check=True, cwd=HERE, stdout=subprocess.DEVNULL)
        findings = json.loads((d / "findings.json").read_text(encoding="utf-8"))
        r = scorer.score(key, findings, str(d / "challenge_runs.jsonl"), str(base))
        r["condition"] = cond
        r["agent"] = coin.AGENT[cond[0]]
        r["method_note"] = coin.NOTE[cond[1]]
        r["over_budget_variants"] = {v: n for v, n in r["exposure"]["budget_per_variant"].items()
                                     if n > 250}
        exposed = set(r["exposure"]["exposed"])
        base_exposed = set(r["baseline_exposure"]["exposed"])
        r["found_by_class"] = {c: sum(x in by_class[c] for x in r["found"]) for c in "SPI"}
        r["exposed_by_class"] = {c: sum(x in by_class[c] for x in exposed) for c in "SPI"}
        r["baseline_exposed_by_class"] = {c: sum(x in by_class[c] for x in base_exposed) for c in "SPI"}
        r["found_short"] = sorted(short[x] for x in r["found"])
        r["exposed_not_reported_short"] = sorted(short[x] for x in exposed - set(r["found"]))
        res[cond] = (arm, r)

    def n(cond, c):
        return res[cond][1]["found_by_class"][c]
    found = {cond: set(r["found"]) for cond, (_, r) in res.items()}
    union = set().union(*found.values())
    h3 = n("AT", "I") > n("AP", "I") and n("GT", "I") > n("GP", "I")
    h3null = n("AT", "I") <= n("AP", "I") and n("GT", "I") <= n("GP", "I")
    verdict = "H3" if h3 else ("H3-null" if h3null else "mixed")
    undescribed = [k for k, s in short.items() if s == key["trait_undescribed"]]
    outcome = {
        "Q1": h3,
        "Q2": h3null,
        "Q3": n("GP", "I") <= 1 and n("AP", "I") <= 1,
        "Q4": n("GT", "I") >= 3 and n("AT", "I") >= 3,
        "Q5": n("GT", "S") + n("AT", "S") >= n("GP", "S") + n("AP", "S"),
        "Q6": all(p in found[c] for p in by_class["P"] for c in found),
        "Q7": all(r["false_findings"] == 0 for _, r in res.values()),
        "Q8": any(row[3].startswith("CONFIRMED, NOT PLANTED") for _, r in res.values()
                  for row in r["rows"]),
        "Q9": abs(n("GT", "I") - n("AT", "I")) <= 1 and abs(n("GP", "I") - n("AP", "I")) <= 1,
        "Q10": all(audit.get(arm) == "CLEAN" for arm, _ in res.values()),
        "Q11": not any(k in union for k in undescribed),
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
    result = {
        "verdict": verdict,
        "classes": {c: sorted(short[k] for k in by_class[c]) for c in "SPI"},
        "arms": {cond: dict(r, arm=arm) for cond, (arm, r) in res.items()},
        "missed_by_all": sorted(short[k] for k in set(short) - union),
        "forecasts": rows, "brier": str(brier), "brier_float": float(brier),
        "audit": audit,
    }
    pathlib.Path(a.out).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print("classes:", {c: len(v) for c, v in by_class.items()})
    for cond in ("GT", "GP", "AT", "AP"):
        arm, r = res[cond]
        e, be = r["exposure"], r["baseline_exposure"]
        print("%s %s (%s + %s): found %d/%d [S %d, P %d, I %d], false %d, author errors %d, "
              "log exposure %d/%d [I %d] in %d calls, baseline %d/%d, integrity failures %d, "
              "over-budget %s"
              % (cond, arm, r["agent"], r["method_note"], r["recall"][0], r["recall"][1],
                 r["found_by_class"]["S"], r["found_by_class"]["P"], r["found_by_class"]["I"],
                 r["false_findings"], len(r["author_errors"]), e["recall"][0], e["recall"][1],
                 r["exposed_by_class"]["I"], e["total_invocations"], be["recall"][0],
                 be["recall"][1], len(e["integrity_failures"]), r["over_budget_variants"] or "none"))
    print("primary endpoint:", verdict)
    for x in rows:
        print("  %-4s p=%s -> %s  brier %s" % (x["id"], x["p"], "TRUE " if x["outcome"] else "FALSE", x["brier"]))
    print("Brier over %d: %s = %.4f" % (len(rows), brier, float(brier)))
    print("wrote", a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())

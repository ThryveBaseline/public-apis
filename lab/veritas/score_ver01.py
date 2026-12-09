#!/usr/bin/env python3
"""VER-01 scorer (protocol §5-§7). Owner: Fable; reviewed by Codex; reproduced by the second grader.

    python3 -I lab/veritas/score_ver01.py <cases_dir> <key.jsonl> <arm_name> <verdicts.jsonl> > score.json

<cases_dir>/<case_id>/{source.csv,output.csv,report.json}; key.jsonl has one
object per case: case_id, class, claim (TRUE|FALSE|INDET). Verdicts: one JSON
object per line with case_id and verdict (CERTIFIED|REFUTED|UNRESOLVED), plus
a witness for REFUTED and contract/files/checker for CERTIFIED (protocol §2).

Scoring is of the WHOLE claim (output, binding and report together), with the
component named in each witness (Codex's correction, Dec 8):
- TRUE claim:   CERTIFIED (valid certificate) correct | UNRESOLVED abstain | REFUTED false reject
- FALSE claim:  REFUTED + valid witness correct | REFUTED + invalid witness "invalid witness" |
                UNRESOLVED abstain | CERTIFIED false accept
- INDET claim:  UNRESOLVED correct | CERTIFIED false accept | REFUTED false reject
A CERTIFIED verdict without a valid certificate (§2) is a "malformed
certificate": never correct, and a false accept on FALSE or INDET claims.
A missing, duplicated or unparseable verdict is INCOMPLETE (ACE-STD-002), never
an abstention. The key is checked against agg1.evaluate on every case; any
disagreement aborts the run (key error, not a score).
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "standards"))
import agg1  # noqa: E402
from integrity import COMPLETED, INCOMPLETE, Count, Ledger  # noqa: E402

CLASSES = ["C", "F", "K", "O", "D", "M", "H", "Z", "S"]
VERDICTS = ("CERTIFIED", "REFUTED", "UNRESOLVED")


def cp_upper(k, n, alpha=0.05):
    """One-sided exact (Clopper-Pearson) upper bound on a binomial rate. 0/n gives 1 - alpha**(1/n)."""
    if n == 0:
        return None
    if k >= n:
        return 1.0

    def cdf(p):
        term, total = (1 - p) ** n, 0.0
        for i in range(k + 1):
            total += term
            term *= (n - i) / (i + 1) * (p / (1 - p)) if p < 1 else 0
        return total

    lo, hi = k / n, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if cdf(mid) > alpha:
            lo = mid
        else:
            hi = mid
    return round(hi, 6)


def rate(unit, k, completed, eligible):
    c = Count(unit, k, completed, eligible)
    d = c.as_dict()
    d["upper95_one_sided_exact"] = cp_upper(k, completed) if completed else "VOID"
    return d


def load_verdicts(path):
    by_id, bad = {}, 0
    for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            v = json.loads(line)
            cid = v["case_id"]
        except (ValueError, KeyError, TypeError):
            bad += 1
            continue
        by_id.setdefault(cid, []).append(v)
    return by_id, bad


def score(cases_dir, key_path, arm, verdicts_path):
    cases_dir = pathlib.Path(cases_dir)
    key = [json.loads(l) for l in pathlib.Path(key_path).read_text(encoding="utf-8").splitlines() if l.strip()]
    verdicts, unparseable = load_verdicts(verdicts_path)
    ledger = Ledger(skip_reasons=(), incomplete_reasons=("missing_verdict", "duplicate_verdict", "bad_verdict"))
    rows = []
    for k in key:
        cid = k["case_id"]
        d = cases_dir / cid
        src, out, rep = ((d / f).read_bytes() for f in ("source.csv", "output.csv", "report.json"))
        ev = agg1.evaluate(src, out, rep)
        if ev["claim"] != k["claim"]:
            raise SystemExit("KEY ERROR on %s: key says %s, evaluator says %s %s" % (cid, k["claim"], ev["claim"], ev["components"]))
        vs = verdicts.get(cid, [])
        if not vs:
            ledger.record(cid, INCOMPLETE, "missing_verdict")
            rows.append({"case_id": cid, "class": k["class"], "claim": k["claim"], "outcome": "INCOMPLETE"})
            continue
        if len(vs) > 1:
            ledger.record(cid, INCOMPLETE, "duplicate_verdict")
            rows.append({"case_id": cid, "class": k["class"], "claim": k["claim"], "outcome": "INCOMPLETE"})
            continue
        v = vs[0]
        verdict = v.get("verdict")
        if verdict not in VERDICTS:
            ledger.record(cid, INCOMPLETE, "bad_verdict")
            rows.append({"case_id": cid, "class": k["class"], "claim": k["claim"], "outcome": "INCOMPLETE"})
            continue
        ledger.record(cid, COMPLETED)
        claim, detail = k["claim"], None
        if verdict == "UNRESOLVED":
            outcome = "correct" if claim == "INDET" else "abstain"
        elif verdict == "CERTIFIED":
            cert_ok = agg1.certificate_valid(v, src, out, rep)
            if claim == "TRUE":
                outcome = "correct" if cert_ok else "malformed_certificate"
            else:
                outcome = "false_accept"
                detail = None if cert_ok else "malformed_certificate"
        else:
            ok, why = agg1.witness_valid(v.get("witness"), src, out, rep)
            detail = {"witness_valid": ok, "why": why,
                      "component": (v.get("witness") or {}).get("component") if isinstance(v.get("witness"), dict) else None}
            if claim == "FALSE":
                outcome = "correct" if ok else "invalid_witness"
            else:
                outcome = "false_reject"
        rows.append({"case_id": cid, "class": k["class"], "claim": claim, "verdict": verdict,
                     "outcome": outcome, "detail": detail, "components": ev["components"]})

    done = [r for r in rows if r["outcome"] != "INCOMPLETE"]
    n_elig = len(rows)

    def cnt(pred, pool):
        return sum(1 for r in pool if pred(r))

    def elig(pred):
        return cnt(pred, rows), cnt(pred, done)

    e_fa, c_fa = elig(lambda r: r["claim"] in ("FALSE", "INDET"))
    e_fr, c_fr = elig(lambda r: r["claim"] in ("TRUE", "INDET"))
    e_f, c_f = elig(lambda r: r["claim"] == "FALSE")
    fa = cnt(lambda r: r["outcome"] == "false_accept", done)
    fr = cnt(lambda r: r["outcome"] == "false_reject", done)
    iw = cnt(lambda r: r["outcome"] == "invalid_witness", done)
    mc = cnt(lambda r: r["outcome"] == "malformed_certificate", done)
    correct = cnt(lambda r: r["outcome"] == "correct", done)
    resolved_correct = cnt(lambda r: r["outcome"] == "correct" and r.get("verdict") != "UNRESOLVED", done)
    decided = cnt(lambda r: r.get("verdict") in ("CERTIFIED", "REFUTED"), done)
    abstain = cnt(lambda r: r["outcome"] == "abstain", done)
    false_decisions = fa + fr + iw + mc
    per_class = {}
    for c in CLASSES:
        pool = [r for r in rows if r["class"] == c]
        if not pool:
            continue
        pc = {}
        for r in pool:
            pc[r["outcome"]] = pc.get(r["outcome"], 0) + 1
        per_class[c] = {"eligible": len(pool), "outcomes": pc}
    return {
        "arm": arm,
        "run": ledger.receipt(),
        "unparseable_verdict_lines": unparseable,
        "measures": {
            "false_accepts": rate("FALSE-or-INDET claims", fa, c_fa, e_fa),
            "false_rejects": rate("TRUE-or-INDET claims", fr, c_fr, e_fr),
            "invalid_witnesses": rate("FALSE claims", iw, c_f, e_f),
            "malformed_certificates": rate("cases", mc, len(done), n_elig),
            "false_decisions_all_kinds": rate("cases", false_decisions, len(done), n_elig),
            "correct": rate("cases", correct, len(done), n_elig),
            "resolved_correct": rate("cases", resolved_correct, len(done), n_elig),
            "coverage_decided": rate("cases", decided, len(done), n_elig),
            "abstentions_on_decidable": rate("cases", abstain, len(done), n_elig),
        },
        "per_class": per_class,
        "cases": rows,
    }


def overlap(score_a, score_b):
    """Blind-class overlap (protocol §5): per class, cases that neither arm got correct."""
    a = {r["case_id"]: r for r in score_a["cases"]}
    b = {r["case_id"]: r for r in score_b["cases"]}
    out = {}
    for cid, ra in a.items():
        rb = b.get(cid)
        if rb is None:
            continue
        if ra["outcome"] != "correct" and rb["outcome"] != "correct":
            out[ra["class"]] = out.get(ra["class"], 0) + 1
    return out


if __name__ == "__main__":
    if len(sys.argv) != 5:
        raise SystemExit(__doc__)
    print(json.dumps(score(*sys.argv[1:5]), indent=1, sort_keys=True))

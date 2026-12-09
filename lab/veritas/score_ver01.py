#!/usr/bin/env python3
"""VER-01 scorer (protocol §5-§7). Owner: Fable; reviewed by Codex; reproduced by the second grader.

    python3 -I lab/veritas/score_ver01.py <cases_dir> <key.jsonl> <arm_name> <verdicts.jsonl> \
        [--registry REGISTRY.json] (--ledger executions.json | --development) > score.json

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
Certificates are checked against the frozen arm registry (Codex review, Dec 9,
finding 1): an arm not registered to certify gives a malformed certificate
(reason ineligible_arm), and a registered arm's certificate must name exactly
its registered checker (reason checker_identity). An arm missing from the
registry, or registered to certify with no frozen entry hash, aborts the run.
P-C is the one placebo registered to certify; its score is labelled placebo.
A missing, duplicated or unparseable verdict is INCOMPLETE (ACE-STD-002), never
an abstention. The key is checked against agg1.evaluate on every case; any
disagreement aborts the run (key error, not a score).
"""
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "standards"))
import agg1  # noqa: E402
import exec_ledger  # noqa: E402
from integrity import COMPLETED, INCOMPLETE, Count, Ledger  # noqa: E402

DEFAULT_REGISTRY = HERE / "REGISTRY.json"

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


def loads_verdict(text):
    """One verdict object as RFC 8259 JSON (ARMS.md). NaN and Infinity are not JSON, so a verdict that uses them
    is unparseable, as for reports (AGG-1 5.1). Shared by the runner and the scorer (HPL-01, Dec 9)."""
    return json.loads(text, parse_constant=agg1._no_constant)


def load_verdicts(path):
    by_id, bad = {}, 0
    for line in pathlib.Path(path).read_text(encoding="utf-8").split("\n"):  # not splitlines(): it also splits
        line = line.removesuffix("\r")                     # at U+2028 and U+0085, legal raw in JSON strings
        if not line.strip():
            continue
        try:
            v = loads_verdict(line)
            cid = v["case_id"]
            if not isinstance(cid, str):                       # AGG-1 8: a string; a list used to crash here
                raise TypeError("case_id")
        except (ValueError, KeyError, TypeError):
            bad += 1
            continue
        by_id.setdefault(cid, []).append(v)
    return by_id, bad


HEX64 = re.compile(r"[0-9a-f]{64}")


def frozen_problem(arm, reg, _seen=()):
    """None if the arm's code (or prompt) is frozen in the registry, else the reason it is not (Codex, Dec 9 #4).
    Shared by the scorer and run_arm.py: an arm that is not frozen can be neither run nor scored."""
    entry = reg.get("arms", {}).get(arm)
    if entry is None:
        return "not registered"
    if "status" in entry:
        return "pending (%s)" % entry["status"]
    kind = entry.get("kind")
    if kind == "deterministic":
        if not (entry.get("entry") and entry.get("argv") and HEX64.fullmatch(entry.get("entry_sha256") or "")):
            return "deterministic arm without a frozen entry, argv and entry_sha256"
    elif kind == "model":
        if not (entry.get("prompt") and HEX64.fullmatch(entry.get("prompt_sha256") or "")):
            return "model arm without a frozen prompt and prompt_sha256"
    elif kind == "combination":
        parts = entry.get("of") or []
        if not parts or arm in _seen:
            return "combination arm without components"
        for a in parts:
            why = frozen_problem(a, reg, _seen + (arm,))
            if why:
                return "component %s: %s" % (a, why)
    else:
        return "unknown kind %r" % kind
    if entry.get("may_certify") not in ("no", "yes", "placebo"):
        return "may_certify %r" % entry.get("may_certify")
    if entry["may_certify"] != "no" and not (entry.get("checker_name") and HEX64.fullmatch(entry.get("entry_sha256") or "")):
        return "may certify but its checker is not frozen"
    return None


def registry_entry(arm, registry=None):
    reg = registry if registry is not None else json.loads(DEFAULT_REGISTRY.read_text())
    why = frozen_problem(arm, reg)
    if why:
        raise SystemExit("REGISTRY ERROR: arm %r cannot be scored: %s" % (arm, why))
    return reg["arms"][arm]


def score(cases_dir, key_path, arm, verdicts_path, registry=None):
    entry = registry_entry(arm, registry)
    checker = None if entry["may_certify"] == "no" else (entry["checker_name"], entry["entry_sha256"])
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
            problem = "ineligible_arm" if checker is None else agg1.certificate_problem(v, src, out, rep, checker)
            if claim == "TRUE":
                outcome = "correct" if problem is None else "malformed_certificate"
                detail = None if problem is None else {"malformed_certificate": problem}
            else:
                outcome = "false_accept"
                detail = None if problem is None else {"malformed_certificate": problem}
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
        "registry_entry": entry,
        "placebo": entry["may_certify"] == "placebo" or arm in ("P-U", "P-C"),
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


def main(argv):
    """Campaign scoring needs --ledger (the shared 20,000 ceiling). --development scores without counting, and its
    output says development_only: true, so it cannot pass for a campaign score (Codex, Dec 9 #5)."""
    opts = {"--registry": None, "--ledger": None}
    development = "--development" in argv
    pos = []
    it = iter(a for a in argv if a != "--development")
    for a in it:
        if a in opts:
            opts[a] = next(it, None)
        else:
            pos.append(a)
    if len(pos) != 4 or None in [v for k, v in opts.items() if k in argv]:
        raise SystemExit(__doc__)
    if development == bool(opts["--ledger"]):
        raise SystemExit("give exactly one of --ledger <executions.json> (campaign) or --development\n" + __doc__)
    registry = json.loads(pathlib.Path(opts["--registry"]).read_text()) if opts["--registry"] else None
    ledger = exec_ledger.UNCOUNTED if development else opts["--ledger"]
    with exec_ledger.single_execution(ledger, "score_ver01 %s" % pos[2]):
        result = score(*pos, registry=registry)
    result["development_only"] = development
    result["ledger_receipt"] = None if development else exec_ledger.receipt(ledger)
    print(json.dumps(result, indent=1, sort_keys=True))


if __name__ == "__main__":
    main(sys.argv[1:])

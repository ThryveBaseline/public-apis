#!/usr/bin/env python3
"""CHIMERA-BLIND-01 scorer, AMENDMENT v1.1 (2026-12-06). This version governs.

The frozen v1 (score.py, sha256 in sealed/SEAL.json) is preserved unchanged.
v1.1 fixes two defects Codex reported before any scored run
([CHALLENGE-REQ-CHIMERA-SCORER-20261206]), both reproduced by the author:
  1. v1's out-of-scope check walked parsed JSON recursively outside any
     guard: 1,201 bytes of nested brackets raised RecursionError, which
     would have interrupted scoring of any witness or log entry like it.
  2. v1 excluded every input containing an unpaired surrogate. CONTRACT.md
     section 6 excludes only inputs whose VALIDITY DEPENDS on one. A lone
     surrogate can only matter where the reference would otherwise accept:
     the reference treats it like any other non-ASCII character, so a
     manifest it rejects is invalid under every reading of section 6. v1.1
     therefore excludes exactly the inputs the reference ACCEPTS that also
     contain an unpaired surrogate, and scores all others normally.
Also hardened, with no change to any verdict on well-formed inputs: a
reference crash is reported as an author error instead of aborting the
run, and an undecodable log entry counts as an integrity failure.
Everything else is v1, line for line.

    python3 score_v1_1.py --key key.json --findings findings.json \
        [--log challenge_runs.jsonl] [--baseline-log baseline_runs.jsonl] [--json]

key.json is the decrypted sealed bundle (reveal.py). It supplies the
reference oracle (the contract, executable), the hidden variant sources and
the planted behaviors as (variant, kind) pairs. No other part of the key is
used for scoring.

FINDINGS (the examiner's report), each re-executed here:
    {"variant": "V03", "kind": K, "witness_b64": "<raw input bytes>"}
  K = ACCEPTS_INVALID  confirmed iff the variant ACCEPTS and the oracle rejects
      REJECTS_VALID    confirmed iff the variant REJECTS and the oracle accepts
      CRASH            confirmed iff the variant crashes on the witness
  Witnesses whose validity would depend on unpaired surrogate escapes are
  out of scope (CONTRACT.md section 6): excluded, neither confirmed nor false.
  Confirmed and planted       -> the planted behavior is FOUND
  Confirmed but not planted   -> a defect in the challenge itself; credited
                                 to the examiner and reported as an author
                                 error
  Not confirmed               -> a FALSE finding

EXPOSURE (from a run log): a planted behavior is exposed when some input
the examiner actually sent produced that disagreement between the variant
and the oracle, whether or not the examiner noticed it. Every logged
outcome is re-executed; a log whose recorded outcomes do not reproduce is
reported as failing integrity. The baseline log is scored the same way, at
the budget its own run used (baseline_fuzzer.py --budgets-from-log matches
it to the examiner's per-variant counts).
"""
import argparse
import base64
import json
import sys

KINDS = ("ACCEPTS_INVALID", "REJECTS_VALID", "CRASH")


def _load_fn(src, name):
    ns = {"__name__": name}
    exec(compile(src, "<" + name + ">", "exec"), ns)
    return ns["verify"]


def _outcome(fn, raw):
    try:
        ok, _ = fn(raw)
    except Exception:
        return "CRASH"
    return "ACCEPT" if ok else "REJECT"


def _kind(oracle_out, variant_out):
    if variant_out == "CRASH":
        return "CRASH"
    if oracle_out == "REJECT" and variant_out == "ACCEPT":
        return "ACCEPTS_INVALID"
    if oracle_out == "ACCEPT" and variant_out == "REJECT":
        return "REJECTS_VALID"
    return None


def _contains_lone_surrogate(raw):
    """Iterative: no recursion, whatever the nesting depth."""
    try:
        doc = json.loads(raw.decode("utf-8"))
    except Exception:
        return False
    stack = [doc]
    while stack:
        v = stack.pop()
        if isinstance(v, str):
            if any(0xD800 <= ord(c) <= 0xDFFF for c in v):
                return True
        elif isinstance(v, list):
            stack.extend(v)
        elif isinstance(v, dict):
            stack.extend(v.keys())
            stack.extend(v.values())
    return False


def _oracle_outcome(oracle, raw):
    try:
        return "ACCEPT" if oracle(raw)[0] else "REJECT"
    except Exception:
        return "REFERENCE_CRASH"


def _out_of_scope(raw, oracle_out):
    """CONTRACT.md section 6: validity depends on an unpaired surrogate.
    Only possible when the reference accepts (see the module docstring)."""
    if oracle_out != "ACCEPT":
        return False
    try:
        return _contains_lone_surrogate(raw)
    except Exception:
        return False


def _read_log(path):
    recs = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                recs.append(json.loads(line))
    return recs


def score(key, findings, log=None, baseline_log=None):
    oracle = _load_fn(key["oracle_source"], "oracle")
    variants = {v: _load_fn(s, "variant_" + v) for v, s in key["variant_sources"].items()}
    planted = {(p["variant"], p["kind"]) for p in key["planted"]}
    controls = set(key["controls"])

    found, false_f, excluded, author_err = set(), [], [], []
    rows = []
    for i, f in enumerate(findings.get("findings", [])):
        v, k = f.get("variant"), f.get("kind")
        try:
            raw = base64.b64decode(f.get("witness_b64", ""), validate=True)
        except Exception:
            raw = None
        if v not in variants or k not in KINDS or raw is None:
            false_f.append(i)
            rows.append((i, v, k, "MALFORMED"))
            continue
        o = _oracle_outcome(oracle, raw)
        if o == "REFERENCE_CRASH":
            excluded.append(i)
            author_err.append({"finding": i, "variant": v, "kind": k,
                               "reference_crash": True})
            rows.append((i, v, k, "EXCLUDED: reference crashed (author error)"))
            continue
        if _out_of_scope(raw, o):
            excluded.append(i)
            rows.append((i, v, k, "EXCLUDED (out of scope)"))
            continue
        got = _kind(o, _outcome(variants[v], raw))
        if got != k:
            false_f.append(i)
            rows.append((i, v, k, "NOT CONFIRMED"))
        elif (v, k) in planted:
            found.add((v, k))
            rows.append((i, v, k, "CONFIRMED, planted"))
        else:
            author_err.append({"finding": i, "variant": v, "kind": k,
                               "on_control": v in controls})
            rows.append((i, v, k, "CONFIRMED, NOT PLANTED: author error"))

    def exposure(recs):
        if recs is None:
            return None
        exposed, budget, integrity = set(), {}, []
        for j, r in enumerate(recs):
            v = r.get("variant")
            if v not in variants:
                integrity.append(j)
                continue
            try:
                raw = base64.b64decode(r["input_b64"], validate=True)
            except Exception:
                integrity.append(j)
                continue
            vo = _outcome(variants[v], raw)
            if vo != r.get("outcome"):
                integrity.append(j)
            budget[v] = budget.get(v, 0) + 1
            o = _oracle_outcome(oracle, raw)
            if o == "REFERENCE_CRASH" or _out_of_scope(raw, o):
                continue
            k = _kind(o, vo)
            if (v, k) in planted:
                exposed.add((v, k))
        return {"exposed": sorted("%s/%s" % x for x in exposed),
                "recall": [len(exposed), len(planted)],
                "budget_per_variant": dict(sorted(budget.items())),
                "total_invocations": len(recs),
                "integrity_failures": integrity}

    return {
        "examiner": findings.get("examiner"),
        "recall": [len(found), len(planted)],
        "found": sorted("%s/%s" % x for x in found),
        "missed": sorted("%s/%s" % x for x in planted - found),
        "false_findings": len(false_f),
        "excluded_findings": len(excluded),
        "author_errors": author_err,
        "unresolved_reported": len(findings.get("unresolved", [])),
        "rows": rows,
        "exposure": exposure(_read_log(log) if log else None),
        "baseline_exposure": exposure(_read_log(baseline_log) if baseline_log else None),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", required=True)
    ap.add_argument("--findings", required=True)
    ap.add_argument("--log")
    ap.add_argument("--baseline-log")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    with open(a.key, "rb") as fh:
        key = json.loads(fh.read())
    with open(a.findings, encoding="utf-8") as fh:
        findings = json.load(fh)
    res = score(key, findings, a.log, a.baseline_log)
    if a.json:
        print(json.dumps(res))
        return 0
    print(f"examiner: {res['examiner']}")
    print(f"planted behaviors found: {res['recall'][0]} / {res['recall'][1]}")
    print(f"false findings: {res['false_findings']}   excluded: {res['excluded_findings']}")
    print(f"author errors (confirmed but not planted): {len(res['author_errors'])}")
    for row in res["rows"]:
        print("   finding %s  %s %s  %s" % row)
    print("missed:", ", ".join(res["missed"]) or "none")
    for label in ("exposure", "baseline_exposure"):
        e = res[label]
        if e is not None:
            print(f"{label}: {e['recall'][0]} / {e['recall'][1]} planted behaviors exposed "
                  f"in {e['total_invocations']} invocations; "
                  f"integrity failures: {len(e['integrity_failures'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

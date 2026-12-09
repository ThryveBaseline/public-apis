#!/usr/bin/env python3
"""VER-01 Part B addendum B1: does the type of grand_total / grand_count witness members matter to any set?

    python3 -I lab/veritas/addendum_b1_check.py <set_dir> [<set_dir> ...] --ledger <executions.json>

Run by the custodian only, on the sealed sets. It prints yes/no aggregates and nothing about any
case (no IDs, classes, counts by kind or witnesses), so its output may be posted.

It compares two readings of AGG-1 section 8 for grand_total and grand_count:
  S (the scorer's reading): `claimed` and `expected` are JSON strings in canonical decimal form,
    as section 8 states for group_total and group_count.
  I (the alternative): they are JSON integers.
Checks, per set:
  1. keys_unchanged: every case's claim, recomputed by agg1.evaluate, equals its key. Claim truth
     (section 7) uses no witness, so neither reading can move it; this confirms it on the sets.
  2. qc_eligibility_identical: for every case whose claim is FALSE, a valid witness exists under S
     exactly when one exists under I (QUOTA rule 2). Witnesses of every other kind are judged as
     the scorer judges them; only the two grand kinds differ between the readings.
Expected by construction, since canonical decimal strings and integers correspond one to one. The
run checks that the implementation agrees.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import agg1  # noqa: E402
import exec_ledger  # noqa: E402

GRAND = ("grand_total", "grand_count")


def candidates(src, out, rep):
    """Every witness candidate agg1.find_witness would try, in its order, none of them validated yet."""
    seen, real = [], agg1.witness_valid

    def record(w, s, o, r):
        seen.append(dict(w))
        return False, "recorded"                      # keep going, so every candidate is listed
    agg1.witness_valid = record
    try:
        agg1.find_witness(src, out, rep)
    finally:
        agg1.witness_valid = real
    return seen


def is_grand(w):
    return w.get("component") == "OUT" and w.get("kind") in GRAND


def as_I(w):
    return dict(w, claimed=int(w["claimed"]), expected=int(w["expected"]))


def valid_I(w, src, out, rep):
    """Reading I for the grand kinds: integer members (bool excluded), compared as integers."""
    if type(w.get("claimed")) is not int or type(w.get("expected")) is not int:
        return False
    exp = agg1.expected_outputs(src)
    if any(v == out for v in exp.values()):
        return False
    got, parsed = agg1.parse_output(out), [agg1.parse_output(v) for v in exp.values()]
    if not isinstance(got, dict) or any(not isinstance(p, dict) for p in parsed):
        return False
    col = 0 if w["kind"] == "grand_total" else 1
    if not all(agg1.INT_RE.match(t[col]) for t in got.values()):
        return False
    claimed = sum(int(t[col]) for t in got.values())
    sums = {sum(int(t[col]) for t in p.values()) for p in parsed}
    return len(sums) == 1 and claimed == w["claimed"] and sums.pop() == w["expected"] and w["claimed"] != w["expected"]


def check_set(set_dir):
    set_dir = pathlib.Path(set_dir)
    key = [json.loads(l) for l in (set_dir / "key.jsonl").read_text().splitlines() if l.strip()]
    keys_ok, elig_ok = True, True
    for k in key:
        d = set_dir / "cases" / k["case_id"]
        src, out, rep = ((d / f).read_bytes() for f in ("source.csv", "output.csv", "report.json"))
        if agg1.evaluate(src, out, rep)["claim"] != k["claim"]:
            keys_ok = False
        if k["claim"] != "FALSE":
            continue
        # The readings differ only on the grand kinds. If each grand candidate is valid under S exactly
        # when it is valid under I, admission is identical whatever the other kinds do. Only if one
        # disagrees is the full admission computed under both readings. (The first version validated
        # every candidate and was too slow on 100,000-record sources; it was stopped and its
        # reservation stays counted.)
        cands = candidates(src, out, rep)
        grand = [w for w in cands if is_grand(w)]
        if all(agg1.witness_valid(w, src, out, rep)[0] == valid_I(as_I(w), src, out, rep) for w in grand):
            continue
        others = any(agg1.witness_valid(w, src, out, rep)[0] for w in cands if not is_grand(w))
        admit_S = others or any(agg1.witness_valid(w, src, out, rep)[0] for w in grand)
        admit_I = others or any(valid_I(as_I(w), src, out, rep) for w in grand)
        if admit_S != admit_I:
            elig_ok = False
    return {"cases": len(key), "keys_unchanged": keys_ok, "qc_eligibility_identical": elig_ok}


def main(argv):
    if "--ledger" not in argv or argv.index("--ledger") + 1 >= len(argv):
        raise SystemExit(__doc__)
    i = argv.index("--ledger")
    ledger, sets = argv[i + 1], argv[:i] + argv[i + 2:]
    if not sets:
        raise SystemExit(__doc__)
    with exec_ledger.single_execution(ledger, "addendum_b1_check"):
        res = {pathlib.Path(s).name: check_set(s) for s in sets}
    print(json.dumps({"sets": res, "all_unchanged": all(r["keys_unchanged"] and r["qc_eligibility_identical"]
                                                         for r in res.values())}, indent=1, sort_keys=True))


if __name__ == "__main__":
    main(sys.argv[1:])

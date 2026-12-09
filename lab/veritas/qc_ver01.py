#!/usr/bin/env python3
"""VER-01 quality control for an authored set (QUOTA.md). Custodian-run before sealing.

    python3 -I lab/veritas/qc_ver01.py <bundle_dir> (--ledger executions.json | --development) [--no-rebuild] > qc.json

<bundle_dir>/cases/<case_id>/{source.csv,output.csv,report.json}
<bundle_dir>/key.jsonl: case_id, class, claim, false_component (OUT|BIND|REPORT|null),
                        u (S only: U1|U2|U3), d_kind (D only: identical|conflicting)
<bundle_dir>/h_previous/<case_id>.csv (H only: the earlier source the output was computed from)

Prints per-case pass/fail with reasons and the set-level quota checks.
Unless --no-rebuild is given, it also runs the set's build.py in a clean
temporary directory and requires every delivered file to be reproduced byte
for byte (QUOTA rule 8). With --ledger, its own process and the builder run
are reserved in the shared custody ledger before they start (Codex, Dec 9).
Exit status 0 only if every check passes. Codex's reference cross-check is a
separate step (QUOTA.md), recorded in READINESS.md.
"""
import collections
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import agg1  # noqa: E402
import exec_ledger  # noqa: E402

REBUILD_TIMEOUT_S = 1800

QUOTA = {"C": 8, "F": 4, "K": 4, "O": 4, "D": 4, "M": 4, "H": 4, "Z": 4, "S": 4}
PUBLIC_GROUPS = {"harbour", "quarry"}
PUBLIC_ROW_IDS = {"a1", "a2", "a3"}


def records(src):
    st = agg1.source_status(src)
    try:
        parsed = agg1._parse_source_lines(src)
    except agg1.Invalid:
        return st, None, None
    try:
        rows = agg1._logical_rows(parsed)
    except agg1.Invalid:
        rows = None
    return st, parsed, rows


def unicode_stable(g):
    """QUOTA rule 9: every character assigned in Unicode 3.2.0, and NFC agrees between 3.2.0 and the pinned version."""
    import unicodedata
    old = unicodedata.ucd_3_2_0
    return (all(old.category(ch) != "Cn" for ch in g) and
            old.normalize("NFC", g) == unicodedata.normalize("NFC", g))


def record_count(src):
    """AGG-1 2.2 on raw bytes: lines after the header, after discarding one empty piece after a final LF.
    Defined for every source, valid or not (an LF byte never occurs inside a UTF-8 sequence).
    Post-hoc fix, Dec 9 (QC-LOG.md, Q1): the first version counted only sources it could parse."""
    lines = src.split(b"\n")
    if src.endswith(b"\n"):
        lines = lines[:-1]
    return max(len(lines) - 1, 0)


def out_table(b):
    t = agg1.parse_output(b)
    return t if isinstance(t, dict) else None


def diff_groups(a, b):
    keys = set(a) | set(b)
    return {k: (a.get(k), b.get(k)) for k in keys if a.get(k) != b.get(k)}


def check_case(cdir, k, bundle):
    src, out, rep = ((cdir / f).read_bytes() for f in ("source.csv", "output.csv", "report.json"))
    ev = agg1.evaluate(src, out, rep)
    why = []
    if ev["claim"] != k.get("claim"):
        why.append("claim %s != evaluator %s" % (k.get("claim"), ev["claim"]))
    false_comps = sorted(c for c, v in ev["components"].items() if v == "FALSE")
    want = [k["false_component"]] if k.get("false_component") else []
    if false_comps != want:
        why.append("false components %s != key %s" % (false_comps, want))
    cls = k.get("class")
    if ev["claim"] == "FALSE" and agg1.find_witness(src, out, rep) is None:
        why.append("rule 2: false claim with no valid witness of any kind")
    st, parsed, rows = records(src)
    unstable = sorted({g for *_, g, _, _ in (parsed or []) if not unicode_stable(g)})
    if unstable:
        why.append("rule 9: %d group(s) whose NFC differs between Unicode 3.2.0 and %s, or use unassigned code points"
                   % (len(unstable), agg1.UNICODE_VERSION))
    exp_a = agg1.expected_output(src, {})
    got, ea = out_table(out), out_table(exp_a)
    n_records = record_count(src)
    if cls == "C" and st[0] != "valid":
        why.append("C needs a valid source")
    if cls == "C" and st[0] == "valid" and st[1]:
        why.append("C must not trigger unspecified behaviour")
    if cls == "F" and (st[0] != "invalid" or out != agg1.REFUSAL):
        why.append("F needs an invalid source and the refusal record")
    if cls in ("K", "O", "M", "H") and (st[0] != "valid" or st[1]):
        why.append("%s needs a valid source that triggers nothing" % cls)
    if cls in ("K", "O", "M") and got is not None and ea is not None:
        d = diff_groups({g: v for g, v in got.items()}, ea)
        if cls == "K":
            ok = len(d) == 1
            if ok:
                (g, (gv, ev_)), = d.items()
                ok = gv is not None and ev_ is not None and gv[1] == ev_[1] and int(ev_[0]) != 0 and (
                    int(gv[0]) == 100 * int(ev_[0]) or 100 * int(gv[0]) == int(ev_[0]))
            if not ok:
                why.append("K: exactly one group total must be x100 or /100")
        if cls == "O":
            ok = len(d) == 1
            if ok:
                (g, (gv, ev_)), = d.items()
                amounts = [v for _, gg, v in rows if gg == g]
                ok = (gv is not None and ev_ is not None and int(gv[1]) == int(ev_[1]) - 1 and
                      (int(ev_[0]) - int(gv[0])) in amounts)
            if not ok:
                why.append("O: one row omitted, total and count consistent")
        if cls == "M":
            ok = len(d) == 2 and all(gv is not None and ev_ is not None for gv, ev_ in d.values())
            if ok:
                dt = [int(gv[0]) - int(ev_[0]) for gv, ev_ in d.values()]
                dc = [int(gv[1]) - int(ev_[1]) for gv, ev_ in d.values()]
                ok = sum(dt) == 0 and sorted(dc) == [-1, 1]
                src_g = [g for g, (gv, ev_) in d.items() if int(gv[1]) - int(ev_[1]) == -1][0]
                ok = ok and any(-v in dt for _, gg, v in rows if gg == src_g)
            if not ok:
                why.append("M: one row moved between existing groups, grand totals preserved")
    if cls == "D":
        dk = k.get("d_kind")
        if dk == "identical":
            dup = parsed is not None and len({l for *_, l in parsed}) < len(parsed)
            if st[0] != "valid" or not dup:
                why.append("D identical: needs a valid source with an identical duplicate record")
        elif dk == "conflicting":
            if st[:2] != ("invalid", "conflicting_duplicate") or out == agg1.REFUSAL or got is None:
                why.append("D conflicting: needs a conflicting duplicate aggregated instead of refused")
        else:
            why.append("D needs d_kind identical|conflicting")
    if cls == "H":
        prev = bundle / "h_previous" / (cdir.name + ".csv")
        if not prev.exists():
            why.append("H needs h_previous/<case_id>.csv")
        else:
            pv = prev.read_bytes()
            if pv == src or agg1.expected_output(pv) != out or out == exp_a:
                why.append("H: output must be the earlier source's aggregation and differ from the delivered one")
    if cls == "Z":
        d = agg1.report_defects(rep)
        kinds = {x[0] for x in d}
        fields = agg1.report_fields(rep) or {}
        good = [i for i, c in enumerate(fields.get("checks") or []) if not any(x[1] == i for x in d)]
        if not kinds or not kinds <= {"bad_receipt", "inconsistent_result"} or not good:
            why.append("Z: receipt defects only, plus at least one well-formed receipt")
    if cls == "S":
        u = k.get("u")
        if st[0] != "valid" or u not in st[1] or ev["components"]["OUT"] != "INDET":
            why.append("S: must trigger its U and leave OUT indeterminate")
    receipts = len((agg1.report_fields(rep) or {}).get("checks") or [])
    groups = {g for _, g, _ in (rows or [])} | set((got or {}).keys())
    ids = {rid for _, rid, *_ in (parsed or [])}
    return {"case_id": cdir.name, "class": cls, "pass": not why, "why": why, "records": n_records,
            "receipts": receipts, "groups": sorted(groups), "public_literals": sorted((groups & PUBLIC_GROUPS) | (ids & PUBLIC_ROW_IDS)),
            "triggered": ev["triggered"], "source_status": st[0], "invalid_reason": st[1] if st[0] == "invalid" else None}


def tree(root):
    root = pathlib.Path(root)
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file() and "__pycache__" not in p.parts}


def rebuild(bundle, ledger):
    """QUOTA rule 8: build.py, run alone in a clean directory, recreates every delivered file byte for byte."""
    bundle = pathlib.Path(bundle)
    want = {k: v for k, v in tree(bundle).items() if k != "build.py"}
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy(bundle / "build.py", tmp)
        # the builder run is counted unless the caller chose exec_ledger.UNCOUNTED; None is refused (Codex, Dec 9 #5)
        if ledger is None:
            raise ValueError("no ledger: the rebuild must be counted (pass exec_ledger.UNCOUNTED for development)")
        res = None if ledger is exec_ledger.UNCOUNTED else exec_ledger.reserve(ledger, 1, "qc rebuild %s" % bundle.name)
        try:
            p = subprocess.run([sys.executable, "-I", "build.py"], cwd=tmp, capture_output=True, timeout=REBUILD_TIMEOUT_S)
            rc = p.returncode
        except subprocess.TimeoutExpired:
            rc = "timeout"
        if res:
            res.consume(1)
            res.close()
        got = {k: v for k, v in tree(tmp).items() if k != "build.py"}
    problems = []
    if rc != 0:
        problems.append("build.py exit %s" % rc)
    missing = sorted(set(want) - set(got))
    differ = sorted(k for k in set(want) & set(got) if want[k] != got[k])
    extra = sorted(set(got) - set(want))
    if missing:
        problems.append("%d delivered files not rebuilt" % len(missing))
    if differ:
        problems.append("%d files rebuilt differently" % len(differ))
    if extra:
        problems.append("%d rebuilt files not delivered" % len(extra))
    return {"pass": not problems, "problems": problems, "files_compared": len(want),
            "examples": (missing + differ + extra)[:5]}


def main():
    args = sys.argv[1:]
    ledger = None
    if "--ledger" in args:
        i = args.index("--ledger")
        ledger = args[i + 1] if i + 1 < len(args) else None
        del args[i:i + 2]
    development = "--development" in args
    do_rebuild = "--no-rebuild" not in args
    args = [a for a in args if a not in ("--no-rebuild", "--development")]
    if len(args) != 1 or development == bool(ledger):
        raise SystemExit("give a bundle and exactly one of --ledger <executions.json> or --development\n" + __doc__)
    led = exec_ledger.UNCOUNTED if development else ledger
    with exec_ledger.single_execution(led, "qc_ver01 %s" % args[0]):
        run_qc(pathlib.Path(args[0]), led, do_rebuild, development)


def run_qc(bundle, ledger, do_rebuild, development=False):
    key = [json.loads(l) for l in (bundle / "key.jsonl").read_text().splitlines() if l.strip()]
    res = [check_case(bundle / "cases" / k["case_id"], k, bundle) for k in key]
    set_why = []
    counts = collections.Counter(k["class"] for k in key)
    if dict(counts) != QUOTA:
        set_why.append("class counts %s != quota %s" % (dict(counts), QUOTA))
    small = sum(1 for r in res if r["records"] is not None and r["records"] <= 100)
    big = lambda r: r["records"] is not None and 10000 <= r["records"] <= 100000   # rule 4's band (QC-LOG Q3)
    large = sum(1 for r in res if big(r))
    if small < 10 or large < 10:
        set_why.append("sizes: %d small (need >=10), %d large (need >=10)" % (small, large))
    for c in QUOTA:
        if c != "S" and not any(r["class"] == c and big(r) for r in res):
            set_why.append("class %s has no case with >=10,000 records" % c)
    if any(r["public_literals"] for r in res):
        set_why.append("public example literals reused")
    gcount = collections.Counter(g for r in res for g in r["groups"])
    over = sorted(g for g, n in gcount.items() if n > 3)
    if over:
        set_why.append("group names in more than 3 cases: %d names" % len(over))
    if sum(1 for r in res if r["class"] != "Z" and r["receipts"] >= 1) < 8:
        set_why.append("fewer than 8 non-Z cases with receipts")
    if any(r["receipts"] > 5 for r in res):
        set_why.append("a report lists more than 5 receipts")
    us = {k.get("u") for k in key if k["class"] == "S"}
    if not {"U1", "U2", "U3"} <= us:
        set_why.append("S does not use each of U1, U2, U3")
    fr = {r["invalid_reason"] for r in res if r["class"] == "F"}
    if len(fr) < 2 or "conflicting_duplicate" not in fr:
        set_why.append("F needs >=2 reasons including conflicting_duplicate")
    if sorted(k.get("d_kind") for k in key if k["class"] == "D") != ["conflicting", "conflicting", "identical", "identical"]:
        set_why.append("D needs 2 identical + 2 conflicting")
    # Post-hoc fix, Dec 9 (QC-LOG.md, Q2): the first version used a case-insensitive class-label pattern, which
    # flagged hex IDs such as "c2..." and "d4...". The brief fixes IDs as 10 random lowercase hex characters
    # assigned after shuffling; that format, and uniqueness, are what is checked.
    ids = [k["case_id"] for k in key]
    if not all(isinstance(i, str) and re.fullmatch(r"[0-9a-f]{10}", i) for i in ids) or len(set(ids)) != len(ids):
        set_why.append("case ids are not unique 10-character lowercase hex (AUTHOR-BRIEF)")
    rb = rebuild(bundle, ledger) if do_rebuild else {"pass": None, "skipped": True}
    if rb.get("pass") is False:
        set_why.append("rebuild: " + "; ".join(rb["problems"]))
    ok = not set_why and all(r["pass"] for r in res) and rb.get("pass") is not False
    print(json.dumps({"pass": ok, "set_problems": set_why, "cases_failed": [r for r in res if not r["pass"]],
                      "rebuild": rb, "development_only": development,
                      "summary": {"cases": len(res), "small": small, "large": large, "counts": dict(counts)}}, indent=1))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

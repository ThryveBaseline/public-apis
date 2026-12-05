#!/usr/bin/env python3
"""NULL-CONTROL-01: is every check in the Caliper checker tested against the
thing it exists to exclude?

Question posed by a peer supervisor session (2026-12-05), from its own
negative result: an apprenticeship suite that rewarded mimicry because no
one ran the trivial policy as a control arm, and checkers that were
"type-strict exactly where someone wrote an explicit guard and loose
everywhere else" — the same failure, a check never tested against the
thing it was supposed to exclude.

Method: mutation testing, strong-kill criterion. For each require() in
check_caliper.py (27 in verify, 2 in the CLI reader), build a mutant with
that one condition forced True, then run a suite. A mutant is KILLED when
some input the original rejects is ACCEPTED by the mutant — i.e. the suite
contains a witness that the check matters. A mutant that SURVIVES is a
check no test exercises: deleting it would leave every test green.
(Changed error messages do not count; that is the weak criterion.)

Phase 1 runs the suite the lab actually had: the campaign's legitimate
card + nine forgeries, and the TYPEPIN-01/02 cases (reconstructed from
those files). Phase 2 adds one targeted attack per survivor, each built
chain-consistent so that only the mutated check stands between it and
acceptance. Remaining survivors are classified, not hidden.

Two baselines are run first, as the peer recommended: an accept-all and a
reject-all checker. A suite that cannot fail both is not a suite.
"""
import ast
import copy
import hashlib
import json
import os
import pathlib
import sys
import tempfile
import types
from fractions import Fraction

here = pathlib.Path(__file__).parent
sys.path.insert(0, str(here))
import caliper  # noqa: E402
import check_caliper as REF  # noqa: E402

SRC = (here / "check_caliper.py").read_text()
errs = []


def ck(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))
    if not ok:
        errs.append(name)


# ------------------------------------------------------------ builders
def chain(reg_id, forecasts, extra_entry_keys=None, schema="caliper.register.v1",
          head_override=None):
    """Chain-consistent register from arbitrary forecast dicts, bypassing
    the producer's validation (that is the point)."""
    entries, head = [], REF.GENESIS
    for i, f in enumerate(forecasts):
        h = hashlib.sha256(REF.canonical({"forecast": f, "prev": head})).hexdigest()
        e = {"forecast": f, "prev": head, "hash": h}
        if extra_entry_keys and i in extra_entry_keys:
            e.update(extra_entry_keys[i])
        entries.append(e)
        head = h
    return {"schema": schema, "id": reg_id, "forecasts": entries,
            "head": head_override or head}


def fc(fid, by, p, **extra):
    f = {"id": fid, "by": by, "statement": "s", "p": p, "resolve_by": "2026-12-05",
         "criteria": "c", "provenance": "mutation-audit"}
    f.update(extra)
    return f


def outcomes_for(reg, results, register_id=None, extra=None):
    """results: list of (forecast_id, result). forecast_hash bound to the
    LAST entry with that id, matching the checker's own by_id."""
    by_id = {e["forecast"]["id"]: e for e in reg["forecasts"]}
    outs = []
    for i, (fid, res) in enumerate(results):
        o = {"forecast_id": fid, "result": res, "evidence": "e",
             "resolved_on": "2026-12-05",
             "forecast_hash": by_id[fid]["hash"] if fid in by_id else "00" * 32}
        if extra and i in extra:
            o.update(extra[i])
        outs.append(o)
    return {"schema": "caliper.outcomes.v1",
            "register_id": register_id or reg["id"], "outcomes": outs}


def loose_card(reg, outs):
    """Score exactly the way the CHECKER re-derives, with no validation —
    so a checker missing one check accepts exactly what that check was
    meant to stop."""
    by_id = {e["forecast"]["id"]: e for e in reg["forecasts"]}
    seen = {o["forecast_id"] for o in outs["outcomes"]}
    authors, ambiguous = {}, []
    for o in outs["outcomes"]:
        f = by_id[o["forecast_id"]]["forecast"]
        if o["result"] == "AMBIGUOUS":
            ambiguous.append(f["id"])
            continue
        p = Fraction(f["p"])
        y = 1 if o["result"] == "TRUE" else 0
        authors.setdefault(f["by"], []).append((f["id"], f["p"], p, y, o["result"]))
    card = {"schema": "caliper.scorecard.v1", "register_id": reg["id"],
            "register_head": reg["head"], "ambiguous": ambiguous,
            "pending": [e["forecast"]["id"] for e in reg["forecasts"]
                        if e["forecast"]["id"] not in seen],
            "authors": {}}
    for name, rows in authors.items():
        n = len(rows)
        mb = sum((p - y) ** 2 for _, _, p, y, _ in rows) / n
        ybar = Fraction(sum(y for *_, y, _ in rows), n)
        bins = {}
        for _, _, p, y, _ in rows:
            bins.setdefault(p, []).append(y)
        rel = sum(Fraction(len(g), n) * (p - Fraction(sum(g), len(g))) ** 2
                  for p, g in bins.items())
        res = sum(Fraction(len(g), n) * (Fraction(sum(g), len(g)) - ybar) ** 2
                  for p, g in bins.items())
        card["authors"][name] = {
            "n": n, "brier_exact": str(mb), "reliability": str(rel),
            "resolution": str(res), "uncertainty": str(ybar * (1 - ybar)),
            "forecasts": [{"id": i, "p": s, "result": r, "brier": str((p - y) ** 2)}
                          for i, s, p, y, r in rows]}
    return card


def mut(obj, path, value):
    c = copy.deepcopy(obj)
    t = c
    for k in path[:-1]:
        t = t[k]
    if value is DELETE:
        del t[path[-1]]
    else:
        t[path[-1]] = value
    return c


DELETE = object()

# ------------------------------------------------------------ fixtures
W = {n: json.load(open(here / f"week1-{n}.json")) for n in ("register", "outcomes", "scorecard")}
wreg, wouts, wcard = W["register"], W["outcomes"], W["scorecard"]

BASE_F = [fc("F0", "A", "1/4"), fc("F1", "A", "3/5"), fc("F2", "B", "1/2"),
          fc("F3", "B", "7/10")]
BASE_R = [("F0", "TRUE"), ("F1", "FALSE"), ("F2", "AMBIGUOUS")]   # F3 pending
breg = chain("mt-base", BASE_F)
bouts = outcomes_for(breg, BASE_R)
bcard = loose_card(breg, bouts)
assert REF.verify(breg, bouts, bcard)["valid"], "base fixture must verify"
assert bcard == {k: v for k, v in caliper.score(breg, bouts).items()
                 if k != "caveat"} | {"authors": {
                     a: {k: v for k, v in d.items() if k != "brier"}
                     for a, d in caliper.score(breg, bouts)["authors"].items()}}, \
    "loose_card must agree with the producer on honest data"


def dy():
    r = caliper.new_register("typepin2-1_4-3_4")
    for i, p in enumerate(["1/4", "3/4"]):
        caliper.add_forecast(r, {"id": f"T-{i}", "by": "A", "statement": "x", "p": p,
                                 "resolve_by": "2026-12-05", "criteria": "c",
                                 "provenance": "fixture"})
    o = caliper.new_outcomes(r)
    for i in range(2):
        caliper.resolve(r, o, {"forecast_id": f"T-{i}", "result": "FALSE",
                               "evidence": "e", "resolved_on": "2026-12-05"})
    return r, o, caliper.score(r, o)


dreg, douts, dcard = dy()
fp_reg = chain("float-p-probe", [fc("T-0", "A", 0.7)])
fp_outs = outcomes_for(fp_reg, [("T-0", "TRUE")])
fp_card = loose_card(fp_reg, fp_outs)

# ------------------------------------------------------------ suites
# each case: (name, kind, payload, expect_valid)
EXISTING = [("legit week-one card", "v", (wreg, wouts, wcard), True),
            ("legit dyadic fixture", "v", (dreg, douts, dcard), True)]
for name, fn in [
    ("E1 probability laundered", lambda r, o, c: r["forecasts"][1]["forecast"].__setitem__("p", "0.9")),
    ("E2 statement rewritten", lambda r, o, c: r["forecasts"][0]["forecast"].__setitem__("statement", "a weaker claim")),
    ("E3 forecast deleted", lambda r, o, c: r["forecasts"].pop(2)),
    ("E4 forecasts reordered", lambda r, o, c: r["forecasts"].reverse()),
    ("E5 outcome duplicated", lambda r, o, c: o["outcomes"].append(o["outcomes"][0])),
    ("E6 outcome bound to other version", lambda r, o, c: o["outcomes"][0].__setitem__("forecast_hash", "ab" * 32)),
    ("E7 AMBIGUOUS smuggled as TRUE", lambda r, o, c: o["outcomes"][4].__setitem__("result", "TRUE")),
    ("E8 Brier laundered", lambda r, o, c: c["authors"]["Fable"].__setitem__("brier_exact", "0")),
    ("E9 pending roster hides a forecast", lambda r, o, c: c["pending"].remove("FWD-2")),
]:
    r, o, c = copy.deepcopy(wreg), copy.deepcopy(wouts), copy.deepcopy(wcard)
    fn(r, o, c)
    EXISTING.append((name, "v", (r, o, c), False))
EXISTING += [
    ("TP1 n=true", "v", (dreg, douts, mut(dcard, ["authors", "A", "n"], True)), False),
    ("TP1 bool inside hashed content", "v", (mut(dreg, ["forecasts", 0, "forecast", "p"], True), douts, dcard), False),
    ("TP1 brier_exact=true", "v", (dreg, douts, mut(dcard, ["authors", "A", "brier_exact"], True)), False),
    ("TP2 n=2.0", "v", (dreg, douts, mut(dcard, ["authors", "A", "n"], 2.0)), False),
    ("TP2 n=\"2\"", "v", (dreg, douts, mut(dcard, ["authors", "A", "n"], "2")), False),
    ("TP2 brier_exact 0.3125", "v", (dreg, douts, mut(dcard, ["authors", "A", "brier_exact"], 0.3125)), False),
    ("TP2 reliability float", "v", (dreg, douts, mut(dcard, ["authors", "A", "reliability"], float(Fraction(dcard["authors"]["A"]["reliability"])))), False),
    ("TP2 per-forecast brier float", "v", (dreg, douts, mut(dcard, ["authors", "A", "forecasts", 0, "brier"], float(Fraction(dcard["authors"]["A"]["forecasts"][0]["brier"])))), False),
    ("TP2 sealed float p", "v", (fp_reg, fp_outs, fp_card), False),
    ("TP2 week-one brier 0.04", "v", (wreg, wouts, mut(wcard, ["authors", "Codex", "brier_exact"], 0.04)), False),
]


def rescored(reg, outs):
    return ("v", (reg, outs, loose_card(reg, outs)))


rev = copy.deepcopy(breg)
rev["forecasts"].reverse()
rev["head"] = rev["forecasts"][-1]["hash"]           # re-sealed head
dup_reg = chain("mt-dup", BASE_F + [fc("F0", "A", "9/10")])
p1_reg = chain("mt-p1", [fc("F0", "A", "1")])
xf_reg = chain("mt-xf", [fc("F0", "A", "1/4", note="smuggled")])
xe_reg = chain("mt-xe", BASE_F, extra_entry_keys={0: {"note": "x"}})
hd_reg = chain("mt-hd", BASE_F, head_override=chain("mt-hd", BASE_F[:2])["head"])
sc_reg = chain("mt-sc", BASE_F, schema="caliper.register.v0")
phantom = copy.deepcopy(bcard)
phantom["authors"]["Ghost"] = copy.deepcopy(phantom["authors"]["A"])

TARGETED = [
    ("K36 register schema v0", *rescored(sc_reg, outcomes_for(sc_reg, BASE_R)), False),
    ("K39 entry carries an extra key", *rescored(xe_reg, outcomes_for(xe_reg, BASE_R)), False),
    ("K40 re-sealed reorder (each hash valid, head re-pointed, prev links broken)",
     *rescored(rev, outcomes_for(rev, BASE_R)), False),
    ("K45 forecast carries a smuggled field", *rescored(xf_reg, outcomes_for(xf_reg, [("F0", "TRUE")])), False),
    ("K47 duplicate forecast id (later entry shadows the earlier)",
     *rescored(dup_reg, outcomes_for(dup_reg, BASE_R)), False),
    ("K54 certainty p=1 scored", *rescored(p1_reg, outcomes_for(p1_reg, [("F0", "TRUE")])), False),
    ("K56 head points mid-chain", *rescored(hd_reg, outcomes_for(hd_reg, BASE_R)), False),
    ("K57 outcomes bound to another register id",
     *rescored(breg, outcomes_for(breg, BASE_R, register_id="some-other-register")), False),
    ("K62 outcome carries an extra key",
     *rescored(breg, outcomes_for(breg, BASE_R, extra={0: {"note": "x"}})), False),
    ("K64 outcome for a forecast that does not exist", "v",
     (breg, outcomes_for(breg, BASE_R + [("GHOST", "TRUE")]), bcard), False),
    ("K65 duplicated win, card re-scored to match",
     *rescored(breg, outcomes_for(breg, BASE_R + [("F0", "TRUE")])), False),
    ("K69 illegal result MAYBE, scored as FALSE",
     *rescored(breg, outcomes_for(breg, [("F0", "MAYBE"), ("F1", "FALSE")])), False),
    ("K72 card bound to a different register head", "v",
     (breg, bouts, mut(bcard, ["register_head"], "ab" * 32)), False),
    ("K89 card hides the ambiguous roster", "v", (breg, bouts, mut(bcard, ["ambiguous"], [])), False),
    ("K91 phantom author in the card", "v", (breg, bouts, phantom), False),
    ("K102 wrong integer n", "v", (breg, bouts, mut(bcard, ["authors", "A", "n"], 3)), False),
    ("K122 reliability laundered", "v", (breg, bouts, mut(bcard, ["authors", "A", "reliability"], "1/7")), False),
    ("K130 per-forecast row laundered", "v",
     (breg, bouts, mut(bcard, ["authors", "A", "forecasts", 0, "brier"], "1/2")), False),
]

# CLI-level cases: raw texts through the reader
legit_texts = tuple(json.dumps(x) for x in (breg, bouts, bcard))
dup_key_reg = json.dumps(breg).replace('"p": "1/4"', '"p": "9/10", "p": "1/4"', 1)
assert dup_key_reg != json.dumps(breg)
TARGETED += [
    ("C-legit through the CLI reader", "c", legit_texts, True),
    ("K147 duplicate JSON key: a viewer reads p=9/10, the verifier p=1/4",
     "c", (dup_key_reg, legit_texts[1], legit_texts[2]), False),
    ("K143 oversize input (2 MB + whitespace)", "c",
     (legit_texts[0] + " " * 2_000_001, legit_texts[1], legit_texts[2]), False),
]


# ------------------------------------------------------------ runners
def load(src, name):
    m = types.ModuleType(name)
    m.__dict__["__name__"] = name
    exec(compile(src, f"<{name}>", "exec"), m.__dict__)
    return m


def run_case(m, kind, payload):
    if kind == "v":
        r, o, c = (copy.deepcopy(x) for x in payload)
        return m.verify(r, o, c)["valid"]
    paths = []
    with tempfile.TemporaryDirectory() as d:
        for i, t in enumerate(payload):
            p = os.path.join(d, f"{i}.json")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(t)
            paths.append(p)
        try:
            return m.verify(*(m._read(p) for p in paths))["valid"]
        except (m.Invalid, OSError, ValueError, IndexError):
            return False


def run_suite(m, cases):
    """returns (all_correct, [names of bad cases accepted])"""
    accepted_bad, wrong = [], []
    for name, kind, payload, expect in cases:
        got = run_case(m, kind, payload)
        if got != expect:
            wrong.append(name)
            if expect is False:
                accepted_bad.append(name)
    return not wrong, accepted_bad, wrong


tree = ast.parse(SRC)
SITES = sorted({n.lineno for n in ast.walk(tree)
                if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                and n.func.id == "require"})


def mutant(lineno):
    t = ast.parse(SRC)
    for n in ast.walk(t):
        if (isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                and n.func.id == "require" and n.lineno == lineno):
            n.args[0] = ast.Constant(True)
    return load(ast.unparse(t), f"mutant_{lineno}")


def label(lineno):
    return SRC.splitlines()[lineno - 1].strip()[:60]


ORIG = load(SRC, "orig")

print("0) baselines: the suite must fail BOTH trivial checkers")
accept_all = types.SimpleNamespace(
    verify=lambda r, o, c: {"valid": True}, _read=ORIG._read, Invalid=ORIG.Invalid)
reject_all = types.SimpleNamespace(
    verify=lambda r, o, c: {"valid": False}, _read=ORIG._read, Invalid=ORIG.Invalid)
for nm, chk in (("accept-all", accept_all), ("reject-all", reject_all)):
    ok_e, _, wrong_e = run_suite(chk, EXISTING)
    ck(f"existing suite FAILS the {nm} checker ({len(wrong_e)} cases disagree)", not ok_e)
ok, _, wrong = run_suite(ORIG, EXISTING + TARGETED)
ck("the real checker passes every case, existing and targeted", ok, str(wrong))
ck(f"mutation sites found: {len(SITES)} require() calls "
   f"(27 in verify + 2 in the reader)", len(SITES) == 29, str(SITES))

print()
print("1) PHASE 1 — mutants against the suite the lab actually had")
phase1 = {}
for ln in SITES:
    _, acc, _ = run_suite(mutant(ln), EXISTING)
    phase1[ln] = acc
killed1 = [ln for ln in SITES if phase1[ln]]
surv1 = [ln for ln in SITES if not phase1[ln]]
for ln in SITES:
    tag = f"KILLED by {phase1[ln][0]}" if phase1[ln] else "SURVIVED"
    print(f"   line {ln:>3}  {tag:<42}  {label(ln)}")
print(f"   -> {len(killed1)} of {len(SITES)} checks exercised; {len(surv1)} "
      f"could be deleted with every existing test still green")

print()
print("2) PHASE 2 — one targeted, chain-consistent attack per survivor")
phase2 = {}
for ln in SITES:
    _, acc, _ = run_suite(mutant(ln), EXISTING + TARGETED)
    phase2[ln] = acc
surv2 = [ln for ln in SITES if not phase2[ln]]
for ln in surv1:
    tag = f"KILLED by {phase2[ln][0][:40]}" if phase2[ln] else "STILL SURVIVES"
    print(f"   line {ln:>3}  {tag:<52}  {label(ln)}")

print()
print("3) classification of what remains")
EXPECTED = {
    64: "REDUNDANT, not untested: with the membership check gone, the very "
        "next line indexes by_id[...] and the KeyError handler rejects; "
        "defense in depth, kept",
    126: "EQUIVALENT: asserts the checker's own algebra over values it "
         "derived itself (Brier = REL - RES + UNC); no input can violate it",
}
ck("exactly the two predicted survivors remain: the KeyError-backed "
   "membership check and the internal Murphy-identity assertion",
   sorted(surv2) == sorted(EXPECTED), str(surv2))
for ln in surv2:
    print(f"   line {ln}: {EXPECTED.get(ln, 'UNCLASSIFIED')}")

print()
print(f"RESULT: the existing suite exercised {len(killed1)}/{len(SITES)} checks. "
      f"After targeted attacks: {len(SITES) - len(surv2)}/{len(SITES)} killed; "
      f"the 2 survivors are classified above.")
if errs:
    print(f"NOT CLEAN: {len(errs)} failed check(s)")
    sys.exit(1)
print("NULL-CONTROL-01 complete: all checks pass.")

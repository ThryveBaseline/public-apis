#!/usr/bin/env python3
"""TYPEPIN-02: the numeric-tower class in BOTH Caliper checkers.

Origin: a peer supervisor session's execution report (2026-12-05), run
against check_caliper.py sha256 3d4de9c1...4aeb1a = this lab's commit
adee89f (hash verified locally before anything else). Their claims, each
re-executed here rather than adopted on attribution:

  - excluding bool did not make n an integer field: n=2.0 ACCEPTED;
  - exact-value fields accept floats, REPRESENTATION-DEPENDENTLY: 5/16 ->
    0.3125 passes on a dyadic fixture, 17/50 -> 0.34 is rejected on a
    non-dyadic one. Acceptance tracks binary representability, not the
    contract.

This lab's own additions in the same audit:

  - the JS re-implementation (atlas-core.js) is MORE tolerant than the
    python one on exact-value fields: it accepted brier_exact=0.04 for
    1/25, because String(0.04) === "0.04" re-parses exactly; and it
    accepts n=1.0 because JSON.parse erases the 1 vs 1.0 distinction.
    CORRECTION #17: TYPEPIN-01 (Dec 4) acquitted the JS implementation on
    the bool row and the post's wording ("the lab's third implementation
    caught what the second tolerated") generalized that to the class.
    It did not hold for the class. TYPEPIN-01's fix was also under-scoped:
    it blocked one symptom (bool), not the class (== through an ungated
    numeric tower);
  - a CHAIN-CONSISTENT register whose p is a float (hand-built, since the
    producer itself refuses non-string p) was ACCEPTED by the python
    checker and scored with 0.7's binary approximation. The chain-layer
    acquittal in TYPEPIN-01 covered post-hoc mutation, not a register
    sealed with the wrong type.

Fix (both implementations): type gates before every comparison —
type(n) is int (python; subsumes the bool guard), integral number (JS;
1.0 is a declared limit of JSON.parse), exact-value fields and p must be
strings. Rule adopted from the peer, verbatim in substance: == against a
value that passed no type gate is never a type check.

Materiality, unchanged from Dec 4 and now proved by the controls rather
than assumed: no score is forgeable — every accepted float in the
pre-fix witnesses was exactly equal to the true value, and inexact ones
were rejected. Type-contract defect, not a soundness break.
"""
import copy
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
from fractions import Fraction

here = pathlib.Path(__file__).parent
sys.path.insert(0, str(here))
import caliper  # noqa: E402
import check_caliper  # noqa: E402

errs = []


def ck(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))
    if not ok:
        errs.append(name)


HIST = "adee89f"
hist_dir = here / "_typepin2_hist"
hist_dir.mkdir(exist_ok=True)
py_hist_src = subprocess.run(
    ["git", "-C", str(here), "show", f"{HIST}:lab/caliper/check_caliper.py"],
    capture_output=True, text=True, check=True).stdout
(hist_dir / "check_caliper_t2hist.py").write_text(py_hist_src)
js_hist_src = subprocess.run(
    ["git", "-C", str(here), "show", f"{HIST}:lab/atlas/atlas-core.js"],
    capture_output=True, text=True, check=True).stdout
(hist_dir / "atlas-core-t2hist.js").write_text(js_hist_src)
sys.path.insert(0, str(hist_dir))
import check_caliper_t2hist as HP  # noqa: E402

print("0) provenance of the peer's report")
ck("peer's stated sha256 matches this lab's adee89f checker byte for byte",
   hashlib.sha256(py_hist_src.encode()).hexdigest()
   == "3d4de9c15792f562ef19dd94a489589187c497966b74944a0889c9e5704aeb1a")


def fixture(ps, result="FALSE"):
    reg = caliper.new_register("typepin2-" + "-".join(
        p.replace("/", "_").replace(".", "d") for p in ps))
    for i, p in enumerate(ps):
        caliper.add_forecast(reg, {"id": f"T-{i}", "by": "A", "statement": "x",
                                   "p": p, "resolve_by": "2026-12-05",
                                   "criteria": "c", "provenance": "fixture"})
    outs = caliper.new_outcomes(reg)
    for i in range(len(ps)):
        caliper.resolve(reg, outs, {"forecast_id": f"T-{i}", "result": result,
                                    "evidence": "e", "resolved_on": "2026-12-05"})
    return reg, outs, caliper.score(reg, outs)


def mut(card, path, value):
    c = copy.deepcopy(card)
    tgt = c
    for k in path[:-1]:
        tgt = tgt[k]
    tgt[path[-1]] = value
    return c


def js_verify(js_file, reg, outs, card):
    out = subprocess.run(
        ["node", "-e", """
const C = require(process.argv[1]);
console.log(JSON.stringify(C.verify(JSON.parse(process.argv[2]),
  JSON.parse(process.argv[3]), JSON.parse(process.argv[4]))));
""", str(js_file), json.dumps(reg), json.dumps(outs), json.dumps(card)],
        capture_output=True, text=True)
    return json.loads(out.stdout)


JS_NOW = here / ".." / "atlas" / "atlas-core.js"
JS_HIST = hist_dir / "atlas-core-t2hist.js"

dy_reg, dy_outs, dy_card = fixture(["1/4", "3/4"])        # dyadic
nd_reg, nd_outs, nd_card = fixture(["1/5", "4/5"])        # non-dyadic
ck("fixtures: dyadic brier 5/16, non-dyadic brier 17/50",
   dy_card["authors"]["A"]["brier_exact"] == "5/16"
   and nd_card["authors"]["A"]["brier_exact"] == "17/50")

print()
print("1) peer's claims, re-executed against the HISTORICAL python checker")
ck("n=2.0 ACCEPTED pre-fix (excluding bool did not make n an integer field)",
   HP.verify(dy_reg, dy_outs, mut(dy_card, ["authors", "A", "n"], 2.0))["valid"])
ck("brier_exact 5/16 -> 0.3125 ACCEPTED pre-fix on the dyadic fixture",
   HP.verify(dy_reg, dy_outs,
             mut(dy_card, ["authors", "A", "brier_exact"], 0.3125))["valid"])
ck("brier_exact 17/50 -> 0.34 REJECTED pre-fix on the non-dyadic fixture: "
   "acceptance is representation-dependent",
   not HP.verify(nd_reg, nd_outs,
                 mut(nd_card, ["authors", "A", "brier_exact"], 0.34))["valid"])
ck("per-forecast brier float ACCEPTED pre-fix on the dyadic fixture",
   HP.verify(dy_reg, dy_outs, mut(dy_card, ["authors", "A", "forecasts", 0, "brier"],
                                  float(Fraction(dy_card["authors"]["A"]["forecasts"][0]["brier"]))))["valid"])
ck("control: n=\"2\" REJECTED pre-fix",
   not HP.verify(dy_reg, dy_outs, mut(dy_card, ["authors", "A", "n"], "2"))["valid"])

print()
print("2) lab additions: the chain-consistent float p, and the JS tolerance")


def sealed_float_p_register():
    """A register whose p is a float, hashed consistently AT SEALING —
    the producer refuses this, so it is hand-built with the checker's own
    canonicalization; then outcomes and a card that the historical
    checker's re-derivation will agree with."""
    f = {"id": "T-0", "by": "A", "statement": "x", "p": 0.7,
         "resolve_by": "2026-12-05", "criteria": "c", "provenance": "probe"}
    prev = HP.GENESIS
    h = hashlib.sha256(HP.canonical({"forecast": f, "prev": prev})).hexdigest()
    reg = {"schema": "caliper.register.v1", "id": "float-p-probe",
           "forecasts": [{"forecast": f, "prev": prev, "hash": h}], "head": h}
    outs = {"schema": "caliper.outcomes.v1", "register_id": "float-p-probe",
            "outcomes": [{"forecast_id": "T-0", "result": "TRUE", "evidence": "e",
                          "resolved_on": "2026-12-05", "forecast_hash": h}]}
    p = Fraction(0.7)
    b = (p - 1) ** 2
    card = {"schema": "caliper.scorecard.v1", "register_id": "float-p-probe",
            "register_head": h, "ambiguous": [], "pending": [],
            "authors": {"A": {"n": 1, "brier_exact": str(b), "reliability": str(b),
                              "resolution": "0", "uncertainty": "0",
                              "forecasts": [{"id": "T-0", "p": 0.7, "result": "TRUE",
                                             "brier": str(b)}]}}}
    return reg, outs, card, p


fp_reg, fp_outs, fp_card, fp_p = sealed_float_p_register()
try:
    caliper.add_forecast(caliper.new_register("x"), {
        "id": "Z", "by": "A", "statement": "x", "p": 0.7, "resolve_by": "d",
        "criteria": "c", "provenance": "p"})
    producer_refused = False
except ValueError:
    producer_refused = True
ck("the producer refuses float p (caliper.add_forecast raises on p=0.7) — "
   "the gap was in the checker only", producer_refused)
v_fp = HP.verify(fp_reg, fp_outs, fp_card)
ck("a chain-consistent register sealed with FLOAT p is ACCEPTED pre-fix, "
   "scored with 0.7's binary approximation (p != 7/10)",
   v_fp["valid"] and fp_p != Fraction(7, 10), json.dumps(v_fp["errors"]))

v_fp_js_hist = js_verify(JS_HIST, fp_reg, fp_outs, fp_card)
ck("acquittal, to the credit of the JS side: the HISTORICAL JS verifier "
   "already REJECTED the sealed float p — its canonicalizer refuses "
   "non-integer numbers outright, so the chain check fails before any "
   "comparison. Python's json.dumps serializes 0.7 happily; that is where "
   "the two diverged",
   v_fp_js_hist["valid"] is False
   and v_fp_js_hist["errors"][0] == "non-integer number in canonical data",
   json.dumps(v_fp_js_hist))

real = lambda n: json.load(open(here / n))
w_reg, w_outs, w_card = (real("week1-register.json"), real("week1-outcomes.json"),
                         real("week1-scorecard.json"))
ck("week-one Codex brier is 1/25 (non-dyadic)",
   w_card["authors"]["Codex"]["brier_exact"] == "1/25")
v_js_hist = js_verify(JS_HIST, w_reg, w_outs,
                      mut(w_card, ["authors", "Codex", "brier_exact"], 0.04))
ck("CORRECTION #17 witness: the HISTORICAL JS verifier ACCEPTED "
   "brier_exact=0.04 for 1/25 — where python rejects it. JS was more "
   "tolerant than python on this row, not less",
   v_js_hist["valid"] is True, json.dumps(v_js_hist))
ck("  (python historical checker, same card: REJECTED — the two "
   "implementations disagree in the opposite direction from Dec 4's row)",
   not HP.verify(w_reg, w_outs,
                 mut(w_card, ["authors", "Codex", "brier_exact"], 0.04))["valid"])

print()
print("3) the fix: every case above now rejected by BOTH implementations")
cases = [
    ("n=true", dy_reg, dy_outs, mut(dy_card, ["authors", "A", "n"], True)),
    ("n=\"2\"", dy_reg, dy_outs, mut(dy_card, ["authors", "A", "n"], "2")),
    ("brier_exact 0.3125", dy_reg, dy_outs,
     mut(dy_card, ["authors", "A", "brier_exact"], 0.3125)),
    ("reliability float", dy_reg, dy_outs,
     mut(dy_card, ["authors", "A", "reliability"],
         float(Fraction(dy_card["authors"]["A"]["reliability"])))),
    ("per-forecast brier float", dy_reg, dy_outs,
     mut(dy_card, ["authors", "A", "forecasts", 0, "brier"],
         float(Fraction(dy_card["authors"]["A"]["forecasts"][0]["brier"])))),
    ("brier_exact 0.04 (week one)", w_reg, w_outs,
     mut(w_card, ["authors", "Codex", "brier_exact"], 0.04)),
    ("sealed float p", fp_reg, fp_outs, fp_card),
]
for name, r, o, c in cases:
    vp = check_caliper.verify(r, o, c)
    vj = js_verify(JS_NOW, r, o, c)
    ck(f"{name}: python REJECTS ({vp['errors'][0] if vp['errors'] else 'ACCEPTED'}); "
       f"JS REJECTS ({vj['errors'][0] if vj['errors'] else 'ACCEPTED'})",
       not vp["valid"] and not vj["valid"])

print()
print("4) declared limit, and the honest data still passes")
n20 = mut(dy_card, ["authors", "A", "n"], 2.0)
v_py20 = check_caliper.verify(dy_reg, dy_outs, n20)
ck("n=2.0: python now REJECTS", not v_py20["valid"], json.dumps(v_py20["errors"]))
v_lim = js_verify(JS_NOW, dy_reg, dy_outs, n20)
ck("DECLARED LIMIT: JS still accepts n=2.0, because JSON.parse delivers "
   "the number 2 — the distinction is erased before verify() runs. Not "
   "material (n is redundant and the value is exactly equal); stated so no "
   "one reads the JS gate as stronger than it is", v_lim["valid"] is True)
for label, r, o, c in [("dyadic fixture", dy_reg, dy_outs, dy_card),
                       ("non-dyadic fixture", nd_reg, nd_outs, nd_card),
                       ("week-one register", w_reg, w_outs, w_card)]:
    ck(f"{label}: legitimate card VALID in both implementations",
       check_caliper.verify(r, o, c)["valid"] and js_verify(JS_NOW, r, o, c)["valid"])
ck("week-one register head unchanged",
   w_reg["head"] == "33b2b7ac5beed25be0ac4f5f4e8d0ff50a44aaee56fcabec06996866252fc5b1")

shutil.rmtree(hist_dir)
print()
if errs:
    print(f"NOT CLEAN: {len(errs)} failed check(s)")
    sys.exit(1)
print("TYPEPIN-02 complete: all checks pass.")

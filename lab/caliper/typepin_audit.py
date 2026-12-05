#!/usr/bin/env python3
"""TYPEPIN-01: audit of the lab's own verifiers for the Veritas class
(JSON boolean standing in for a contracted integer; Python False == 0 and
isinstance(True, int) make == comparisons bool-tolerant).

Prompted by the production Veritas V1 finding relayed 2026-12-04 (their
fail-open: exit_status false accepted against contracted 0). This file:

1. verifies the Python semantics underlying the class;
2. CONVICTS the lab's own python checker (check_caliper.py as of commit
   692c289): a scorecard carrying JSON `true` for an author's `n` where
   the true count is 1 VERIFIES as valid — same class, one row
   ("different value, equal under comparison"). Materiality is limited:
   `n` is a redundant field (all scoring values are re-derived
   exactly), so no score can be forged through it — but the checker's
   contract says every card field is checked to the digit, and a bool is
   not a digit. The pre-fix acceptance is demonstrated against the
   HISTORICAL checker extracted from git, so the witness survives the
   fix;
3. ACQUITS the chain layer and the value fields by construction and by
   test: canonical JSON serializes true and 1 differently, so any
   bool/int swap inside hashed content breaks the chain (demonstrated);
   Fraction(True) = 1 trips "illegal probability" for p and cannot equal
   any legal Brier mean (each (p-y)^2 lies strictly inside (0,1)), so
   those rows fail closed (demonstrated);
4. ACQUITS the Atlas JS re-implementation (atlas-core.js): strict ===
   rejects true vs 1 — the cross-implementation disagreement is itself
   the cleanest witness of the python checker's tolerance (demonstrated
   via node);
5. runs the regression: the PATCHED check_caliper.py rejects the forged
   card with "n must be a JSON integer, not a boolean".
"""
import copy
import json
import pathlib
import subprocess
import sys

here = pathlib.Path(__file__).parent
sys.path.insert(0, str(here))
import caliper  # noqa: E402
import check_caliper  # noqa: E402

errs = []


def ck(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))
    if not ok:
        errs.append(name)


print("1) the class, verified")
ck("False == 0 and True == 1 and isinstance(True, int) in this python",
   (False == 0) and (True == 1) and isinstance(True, int))
ck("json maps false -> False, so a JSON boolean reaches == as a bool",
   json.loads('false') is False)

# build a tiny legitimate register/outcomes/card
reg = caliper.new_register("typepin-audit")
caliper.add_forecast(reg, {"id": "T-1", "by": "Codex", "statement": "x",
                           "p": "0.2", "resolve_by": "2026-12-04",
                           "criteria": "c", "provenance": "audit fixture"})
outs = caliper.new_outcomes(reg)
caliper.resolve(reg, outs, {"forecast_id": "T-1", "result": "FALSE",
                            "evidence": "e", "resolved_on": "2026-12-04"})
card = caliper.score(reg, outs)
assert check_caliper.verify(reg, outs, card)["valid"]
forged = copy.deepcopy(card)
assert forged["authors"]["Codex"]["n"] == 1
forged["authors"]["Codex"]["n"] = True        # the Veritas-class pun

print()
print("2) conviction: the HISTORICAL checker accepts the bool-for-int card")
hist_src = subprocess.run(
    ["git", "-C", str(here), "show", "692c289:lab/caliper/check_caliper.py"],
    capture_output=True, text=True, check=True).stdout
hist_dir = here / "_typepin_hist"
hist_dir.mkdir(exist_ok=True)
(hist_dir / "check_caliper_hist.py").write_text(hist_src)
sys.path.insert(0, str(hist_dir))
import check_caliper_hist  # noqa: E402
v_hist = check_caliper_hist.verify(reg, outs, forged)
ck("pre-fix checker (commit 692c289) returns valid=True for n=true "
   "where n is 1 — the Veritas class, in our own instrument",
   v_hist["valid"] is True, json.dumps(v_hist["errors"]))

print()
print("3) acquittals: chain layer and value fields fail closed")
reg2 = copy.deepcopy(reg)
reg2["forecasts"][0]["forecast"]["p"] = True   # bool inside HASHED content
v2 = check_caliper_hist.verify(reg2, outs, card)
ck("a bool swapped into hashed content breaks the chain even pre-fix "
   "(canonical json writes true, not 1)",
   not v2["valid"] and "chain break" in v2["errors"][0], str(v2["errors"]))
forged_b = copy.deepcopy(card)
forged_b["authors"]["Codex"]["brier_exact"] = True
v3 = check_caliper_hist.verify(reg, outs, forged_b)
ck("brier_exact=true fails closed even pre-fix: Fraction(True)=1 can "
   "never equal a legal Brier mean (strictly inside (0,1))",
   not v3["valid"] and "Brier mismatch" in v3["errors"][0], str(v3["errors"]))

print()
print("4) acquittal (bool row ONLY — see TYPEPIN-02 for the float rows this "
      "did not cover): the Atlas JS re-implementation as of adee89f")
js_hist = subprocess.run(
    ["git", "-C", str(here), "show", "adee89f:lab/atlas/atlas-core.js"],
    capture_output=True, text=True, check=True).stdout
(hist_dir / "atlas-core-hist.js").write_text(js_hist)
node = subprocess.run(
    ["node", "-e", """
const C = require(process.argv[1]);
const reg = JSON.parse(process.argv[2]), outs = JSON.parse(process.argv[3]),
      card = JSON.parse(process.argv[4]);
const v = C.verify(reg, outs, card);
console.log(JSON.stringify(v));
""", str(hist_dir / "atlas-core-hist.js"),
     json.dumps(reg), json.dumps(outs), json.dumps(forged)],
    capture_output=True, text=True)
jsv = json.loads(node.stdout)
ck("atlas-core.js (strict ===) rejects n=true with 'n mismatch' — the "
   "cross-implementation discriminator",
   jsv["valid"] is False and jsv["errors"][0] == "n mismatch",
   node.stdout + node.stderr[:200])

print()
print("5) regression: the patched checker rejects the forged card")
v_new = check_caliper.verify(reg, outs, forged)
ck("patched check_caliper rejects n=true explicitly",
   not v_new["valid"] and "boolean" in v_new["errors"][0], str(v_new["errors"]))
ck("patched checker still accepts the legitimate card",
   check_caliper.verify(reg, outs, card)["valid"])

print()
print("""VERDICT: one bool-tolerant row convicted in the python checker
(redundant field, no score forgeable through it — materiality limited,
contract violation real); chain layer, value fields and the JS
implementation acquitted with witnesses. Lab standard going forward:
every acceptance comparison either passes through the canonical-hash
layer (which already distinguishes true from 1) or is type-strict,
rejecting bool where an integer is contracted.""")

import shutil
shutil.rmtree(hist_dir)
print()
if errs:
    print(f"NOT CLEAN: {len(errs)} failed check(s)")
    sys.exit(1)
print("TYPEPIN-01 complete: all checks pass.")

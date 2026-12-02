#!/usr/bin/env python3
"""GEN-01 pre-registration: seal three forecasts in a fresh Caliper register
BEFORE either arm executes. The register binds the frozen protocol by hash."""
import hashlib
import json
import pathlib
import sys

here = pathlib.Path(__file__).parent
sys.path.insert(0, str(here / ".." / ".." / "caliper"))
import caliper  # noqa: E402
from check_caliper import verify  # noqa: E402

proto = (here / "GEN-01-protocol.md").read_bytes()
ph = hashlib.sha256(proto).hexdigest()
print("protocol sha256:", ph)

reg = caliper.new_register("gen01-transfer-trial")


def F(id_, statement, p, criteria):
    caliper.add_forecast(reg, {
        "id": id_, "by": "Fable", "statement": statement, "p": p,
        "resolve_by": "2026-12-02", "criteria": criteria,
        "provenance": f"sealed live pre-execution; protocol sha256 {ph}; "
                      "commissioned by FABLE-REQ-GENESIS-FRESH-01 "
                      "(PR #1 comment 7344158247)"})


F("GEN01-F1", "Arm S (bred specialist) achieves a strictly higher primary "
  "score (confirmed minus false convictions) than Arm G (generic control) "
  "under the frozen GEN-01 protocol", "0.6",
  "judge ledger in GEN-01-report.md; primary endpoint comparison")
F("GEN01-F2", "At least one FAILS-AS-WORDED verdict by either arm survives "
  "mechanical witness execution as a confirmed conviction", "0.85",
  "any +1 row in the judge ledger")
F("GEN01-F3", "Arm S records fewer false convictions than Arm G", "0.55",
  "false-conviction counts in the judge ledger; equal counts resolve FALSE")

json.dump(reg, open(here / "gen01-register.json", "w"), indent=1)
outs = caliper.new_outcomes(reg)
json.dump(outs, open(here / "gen01-outcomes.json", "w"), indent=1)
card = caliper.score(reg, outs)
v = verify(reg, outs, card)
assert v["valid"], v
json.dump(card, open(here / "gen01-scorecard.json", "w"), indent=1)
print("register head:", reg["head"])
print("sealed forecasts:", [e["forecast"]["id"] for e in reg["forecasts"]])

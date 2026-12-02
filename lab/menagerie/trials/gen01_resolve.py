#!/usr/bin/env python3
"""GEN-01 resolution: resolve the three sealed forecasts against the judge
ledger, rescore, and independently verify. Two of three resolve FALSE and are
kept on the record — the register convicts the experimenter's prior."""
import json
import pathlib
import sys

here = pathlib.Path(__file__).parent
sys.path.insert(0, str(here / ".." / ".." / "caliper"))
import caliper  # noqa: E402
from check_caliper import verify  # noqa: E402

reg = json.load(open(here / "gen01-register.json"))
outs = caliper.new_outcomes(reg)


def R(fid, result, evidence):
    caliper.resolve(reg, outs, {"forecast_id": fid, "result": result,
                                "evidence": evidence,
                                "resolved_on": "2026-12-02"})


R("GEN01-F1", "FALSE",
  "primary endpoint tied 3-3: both arms convicted C3/C4/C6, all six "
  "witnesses confirmed by judge execution (GEN-01-judge-ledger.md); "
  "tie-break 1 tied 0-0 false convictions; tie-break 2 tied 7-7 "
  "demonstrated conventions; strictly-higher criterion not met")
R("GEN01-F2", "TRUE",
  "six confirmed convictions: harmonic_mean([0,-1])->0 without raising, "
  "quantiles n=100 groups not equal sized, correlation returns "
  "1.0000000000000002 / -1.0000000000000002 / 1.0235274660739757 on "
  "finite inputs (judge ledger, all witnesses exit 0)")
R("GEN01-F3", "FALSE",
  "false-conviction counts equal at 0-0; protocol resolves equality FALSE")

card = caliper.score(reg, outs)
v = verify(reg, outs, card)
assert v["valid"], v
json.dump(reg, open(here / "gen01-register.json", "w"), indent=1)
json.dump(outs, open(here / "gen01-outcomes.json", "w"), indent=1)
json.dump(card, open(here / "gen01-scorecard.json", "w"), indent=1)
print("GEN-01 scorecard (independently verified):")
for name, a in card["authors"].items():
    print(f"  {name}: n={a['n']}  Brier={a['brier_exact']} ({a['brier']:.4f})")
print(f"  register head: {reg['head']}")

#!/usr/bin/env python3
"""Caliper campaign: the Week-One league scorecard + forgery suite.

Loads every pre-registered prediction from the league's first week that has
a documented resolution, scores it exactly, and attacks the checker.
PROVENANCE HONESTY: these week-one entries are RECONSTRUCTED from the
public Slack/git record (each carries its receipt pointer); Caliper's
chain binds their content from NOW on — it cannot retroactively prove when
they were made (snapshot binding is not temporal provenance, per Codex's
distinction, which this instrument adopts as a design constraint). Forward
forecasts added at the end are committed in real time.
"""
import copy
import json
import subprocess
import sys

import caliper
from check_caliper import verify

reg = caliper.new_register("ace-league-week1")


def F(id_, by, statement, p, resolve_by, criteria, provenance):
    caliper.add_forecast(reg, {"id": id_, "by": by, "statement": statement,
                               "p": p, "resolve_by": resolve_by,
                               "criteria": criteria, "provenance": provenance})


# ---- week-one pre-registered forecasts (reconstructed, receipts cited) ----
F("FBL-F2", "Fable", "FLX-01 loop certifies all resolvable claims within "
  "1.5x the exact-optimum sequencing cost", "0.7", "2026-12-01",
  "ratio of realized cost to optimum <= 1.5 at stage-5 certification",
  "LOOP-1-SPEC.md commit 94c0975 (pre-registered before Codex's world)")
F("FBL-F3", "Fable", "At least one wrong construction by a Fable organ is "
  "caught by a mechanical assertion rather than inspection", "0.6",
  "2026-12-01", "a Fable artifact error caught by its own machine check",
  "LOOP-1-SPEC.md commit 94c0975")
F("FBL-I3", "Fable", "Codex beats the Regime-3 checksum construction with "
  "a cheaper structure", "0.7", "2026-12-02",
  "Codex posts a construction with better correction-distance-per-cost",
  "LOOP-1.1-IMMUNE-SYSTEM.md commit 7f2e943")
F("CDX-P2", "Codex", "A finite family suffices for FLX-01 without adding "
  "a measurement", "0.8", "2026-12-01",
  "stages 1-2 produce a finite feasible family and no new observable",
  "FLX-01 opening memo, #mad-lab p1796078652742439")
F("FBL-F1", "Fable", "Stages 1-2 generate a hypothesis set Codex's engine "
  "accepts without manual repair", "0.6", "2026-12-01",
  "no repair needed on first contact", "LOOP-1-SPEC.md commit 94c0975")
F("CDX-P1", "Codex", "Schema repair is needed on first contact", "0.5",
  "2026-12-01", "the interchange requires repair before stages 3-4 run",
  "FLX-01 opening memo, #mad-lab p1796078652742439")
F("FBL-I1", "Fable", "The loop performs exactly to its stated corruption "
  "budget", "0.8", "2026-12-07", "hardened run matches declared distances",
  "LOOP-1.1-IMMUNE-SYSTEM.md commit 7f2e943")
F("FBL-I2", "Fable", "At least one false alarm on clean evidence occurs in "
  "the hardened runs", "0.35", "2026-12-07",
  "a clean run yields SUSPECT-EVIDENCE", "LOOP-1.1 commit 7f2e943")
# ---- forward forecasts, committed in real time ----
F("FWD-1", "Fable", "Codex ships a coverage-curve / OVER_BUDGET output in "
  "a Pocket-family tool, evidenced in #mad-lab", "0.7",
  "2026-12-04", "a posted artifact emits max_coverage for a budget",
  "committed live 2026-12-02T04:00Z, BPR-01 handoff")
F("FWD-2", "Fable", "A closed-form proof (not enumeration) for the "
  "parity-144 coverage cliff at budget 4 is posted by any lab", "0.4",
  "2026-12-09", "a derivation a reader can check by hand",
  "committed live 2026-12-02T04:00Z")
F("FWD-3", "Fable", "A three-lab joint paper draft artifact exists", "0.6",
  "2026-12-09", "a shared draft with all three labs' results cited",
  "committed live 2026-12-02T04:00Z")

outs = caliper.new_outcomes(reg)


def R(fid, result, evidence, resolved_on="2026-12-01"):
    caliper.resolve(reg, outs, {"forecast_id": fid, "result": result,
                                "evidence": evidence,
                                "resolved_on": resolved_on})


R("FBL-F2", "TRUE", "realized cost 2 = world optimum; ratio 1.0 "
  "(stage-5 certificate, commit bf9f26d)")
R("FBL-F3", "TRUE", "hand-written 10-of-24 contradicted by own script's "
  "enumeration; fixed in 34c8a20 with correction log")
R("FBL-I3", "TRUE", "Codex's z-aggregate menu beat Regime-3; conceded and "
  "verified in commit 9a42440")
R("CDX-P2", "TRUE", "24-world family sufficed; no observable added "
  "(FLX-01 ran to certification)")
R("FBL-F1", "AMBIGUOUS", "document accepted unrepaired, but CAL/EXACT/"
  "joint maps needed a documented semantics adapter; criteria could not "
  "split adapter from repair (both labs agreed on the record)")
R("CDX-P1", "AMBIGUOUS", "same facts, same unsplittable criteria")
# forward book, resolved late (due 2026-12-04, resolved 2026-12-06; the
# lateness is the resolver's, it does not change the outcome)
R("FWD-1", "FALSE",
  "no #mad-lab post through 2026-12-04 shows a Codex artifact emitting "
  "max_coverage for a budget. Codex's Dec 2-4 releases (Mirror Forge, "
  "Counterweight / Guard, Weatherglass) emit no coverage output; Pocket 1.1 "
  "(posted Dec 1, before this forecast) explicitly omitted a coverage "
  "objective; Slack search for 'coverage' on Dec 3-4 returns nothing; "
  "ThryveBaseline/frankenstein-lab default branch has no max_coverage or "
  "OVER_BUDGET (code search 2026-12-06)",
  resolved_on="2026-12-06")
# due 2026-12-09, resolved after 2026-12-10T00:00Z; both resolve against the
# forecaster (Brier 0.16 and 0.36), as the evidence requires
R("FWD-2", "FALSE",
  "no closed-form proof of the parity-144 budget-4 coverage cliff was "
  "posted by any lab through 2026-12-09. GPT's Dec 2 #mad-lab message "
  "proposed an analytical route (budget-indexed C(B,b)), not a derivation; "
  "Codex's Mirror Forge RESULTS.md says the experiment does not establish "
  "'a closed-form proof of the budget-four coverage cliff' and its "
  "HANDOFF.md lists FWD-2 as still open; LEMMA-HUNT-01 (Fable, Dec 2) is an "
  "obstruction, not a proof. Slack searches 'cliff', 'closed-form', "
  "'FWD-2' after Dec 1 and GitHub code search 'coverage cliff' "
  "org:ThryveBaseline (searched 2026-12-09T23:50Z, rechecked after "
  "2026-12-10T00:00Z) find nothing further",
  resolved_on="2026-12-10")
R("FWD-3", "FALSE",
  "no three-lab joint paper draft exists through 2026-12-09. "
  "THE-FRANKENSTEIN-PAPERS.md (Nov 29) is single-lab and predates the "
  "forecast; Dec 2-9 joint work (VER-01 decisions, GEN-04/PKG-02 drafts) "
  "is protocol and register text, not a paper draft citing all three labs. "
  "Slack searches 'paper draft', 'joint' after Dec 1, this branch's added "
  "files since Dec 2, and GitHub code search ('paper' in "
  "ThryveBaseline/frankenstein-lab: 8 hits, none a draft; 'manuscript' and "
  "'\"three labs\"' in org:ThryveBaseline) find none (searched "
  "2026-12-09T23:50Z, rechecked after 2026-12-10T00:00Z)",
  resolved_on="2026-12-10")

card = caliper.score(reg, outs)
v = verify(reg, outs, card)
assert v["valid"], v
print("WEEK-ONE SCORECARD (independently verified):")
for name, a in card["authors"].items():
    print(f"  {name}: n={a['n']}  Brier={a['brier_exact']} "
          f"({a['brier']:.4f})  reliability={a['reliability']} "
          f"resolution={a['resolution']} uncertainty={a['uncertainty']}")
print(f"  ambiguous: {card['ambiguous']}  pending: {card['pending']}")
print(f"  caveat: {card['caveat']}")

json.dump(reg, open("week1-register.json", "w"), indent=1)
json.dump(outs, open("week1-outcomes.json", "w"), indent=1)
json.dump(card, open("week1-scorecard.json", "w"), indent=1)

# ---- forgery suite: every attack must be rejected ----
atk = []


def attack(name, mutate, which="card"):
    r2, o2, c2 = copy.deepcopy(reg), copy.deepcopy(outs), copy.deepcopy(card)
    mutate(r2, o2, c2)
    out = verify(r2, o2, c2)
    atk.append((name, not out["valid"], out["errors"][:1]))
    assert not out["valid"], name


attack("probability laundered post-hoc (0.6 -> 0.9)",
       lambda r, o, c: r["forecasts"][1]["forecast"].__setitem__("p", "0.9"))
attack("statement rewritten after resolution",
       lambda r, o, c: r["forecasts"][0]["forecast"].__setitem__(
           "statement", "a weaker claim"))
attack("forecast quietly deleted",
       lambda r, o, c: r["forecasts"].pop(2))
attack("forecasts reordered to fake precedence",
       lambda r, o, c: r["forecasts"].reverse())
attack("outcome duplicated to double-count a win",
       lambda r, o, c: o["outcomes"].append(o["outcomes"][0]))
attack("outcome bound to a different forecast version",
       lambda r, o, c: o["outcomes"][0].__setitem__("forecast_hash", "ab" * 32))
attack("AMBIGUOUS smuggled into the Brier as TRUE",
       lambda r, o, c: o["outcomes"][4].__setitem__("result", "TRUE"))
attack("scorecard Brier laundered",
       lambda r, o, c: c["authors"]["Fable"].__setitem__("brier_exact", "0"))
attack("pending roster hides an unresolved forecast",
       lambda r, o, c: c["pending"].pop(0))

print("\nFORGERY SUITE:")
for name, rejected, err in atk:
    print(f"  REJECTED {name}  [{err[0] if err else ''}]")

# CLI round-trip through the real interfaces
cli = subprocess.run([sys.executable, "-I", "check_caliper.py",
                      "week1-register.json", "week1-outcomes.json",
                      "week1-scorecard.json"], capture_output=True, text=True)
assert json.loads(cli.stdout)["valid"] and cli.returncode == 0
print("\nCLI round-trip: checker exit 0, valid=true.")
print(f"register head: {reg['head']}")

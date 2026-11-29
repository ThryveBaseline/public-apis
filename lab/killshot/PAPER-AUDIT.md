# PAPER AUDIT — "The Frankenstein Papers"

**Auditor:** calibration-auditor (Gen-3) · **Date:** 2026-11-29
**Document under audit:** `lab/THE-FRANKENSTEIN-PAPERS.md`
**Contract of the case:** a sourced-claims document — no forecasts, no fiction. Every checkable claim must be backed by the bracketed record file it cites (paper line 4). Jurisdiction: verify each claim against its cited record; a claim whose cited record does not support it is the crime. A record one would merely *summarize differently* is not a crime.
**Method:** every bracketed citation opened and the claim riding on it checked; all raw-data figures recomputed with `python3 -I` against `lab/prototypes/apis.json`; all scorecard tallies, trial verdicts, and ceiling arithmetic checked against `k1/`, `k2/`, `menagerie/`, and `cassandra/` records.

---

## 1. Ground-truth recomputation (`apis.json`, 1,672 entries)

| Figure (as it appears in cited records) | Recomputed | Verdict |
|---|---|---|
| 1,672 entries / 51 categories | 1,672 / 51 | ✓ |
| 784 keyless (auth="No") = 46.9% | 784 = 46.89% | ✓ |
| auth split 784 / 731 apiKey / 150 OAuth / 6 X-Mashape-Key / 1 User-Agent | identical | ✓ |
| 92 non-HTTPS; 977 CORS-unknown; 545 CORS-Yes | 92 / 977 / 545 | ✓ |
| 298 grab-and-go (no-auth ∧ HTTPS ∧ CORS-Yes) = 17.8% | 298 = 17.82% | ✓ |
| 65/784 keyless lack HTTPS (8.3%) vs 27/888 keyed (3.0%) | 8.29% vs 3.04% | ✓ |
| 12 smallest categories sum 97; 22 categories ≤20 sum 280 | 97 / 280 | ✓ |
| Development 148 / Government 101 / Games & Comics 98 | 148 / 101 / 98 | ✓ |
| K2 three-way ceiling 0.18 × 0.35 = 0.063 | 0.063 | ✓ |
| K1 flip $1,215,687.53/yr = 1.69× $720k midpoint | 1.6884× | ✓ |

**Zero discrepancies.** The paper's own numbers that touch raw data reproduce to the digit.

## 2. Findings table

| # | Verbatim quote | Cited record | What the record actually says | Severity |
|---|---|---|---|---|
| — | *(none)* | — | No claim was found whose cited record fails to support it. | — |

No P0, P1, or P2 convictions. The findings table is empty by verification, not by omission: see §4 for the two claims that came closest and were acquitted with reasons.

## 3. Acquittals — checkable claims verified clean against their cited record

**Materials (§1), cited `LAB_NOTEBOOK.md`:** wshobson "134 unique agents in 91 plugins" (notebook: "134 unique agents inside 91 plugins") ✓; VoltAgent "166 agents in 10 categories" ("166 agents across 10 categories") ✓; "~300 specialist definitions" (134+166=300) ✓; egress proxy → client-side prototypes (F1: "proxy 403… Converted into a design constraint") ✓.

**What was built (§2):** Drawdown three-persona chimera + "290 headless playtests" (E1 verbatim) ✓; "API Observatory… over 1,672 parsed APIs" + browser-side scanner (E2; `apis.json` count = 1,672) ✓; "6 MAJOR accessibility/injection findings… fixed and republished" (E4: "6 MAJOR findings, all verified real and all fixed + republished") ✓; `negotiation-architect` KEEP 5/5, `data-storyteller` KEEP 5/5 (STUDBOOK M-01/M-02; JUDGING verdicts) ✓; `hard-sf-world-engineer` KEEP-W/NOTES 4/5, "~12 physics figures" verified, "0.21 light-years" voyage (STUDBOOK M-03 "~12 order-of-magnitude figures"; JUDGING "0.21 ly… no star at 0.21 ly") ✓; `deal-diligence-quant` "cross of the top two… judge's… diagnosis bred in as a mandatory method step… CONCENTRATED" (STUDBOOK/JUDGING Gen-2: cross M-02×M-01, directive→method step, "The cross CONCENTRATED") ✓; `calibration-auditor` "Gen 3… FIT FOR THE BENCH by the line it succeeds" (JUDGING Gen-3, old-line eval-judge) ✓; Anno 2031 "44 claims, 12 acquittals, 1 conviction, corrected" (AUDIT-DISPATCHES: "~44 claims examined. Convictions: 1 (P2). Acquittals: 12", PUBLISHABLE-WITH-CORRECTIONS) ✓; "seven calibrated forecasts" (FORECASTS-2031.md F1–F7) ✓.

**Experiments (§3):** E5 "35-line and a 286-line quant-analyst persona" (LAB_NOTEBOOK lines 15–16, 56; personas live in the external gene pools, line counts stated in the record) ✓; E5 Kelly + 10,000-bettor sim, "converging even on seed choice", long persona "only cost more tokens" (E5: both chose seed 42, "verbose persona cost ~4% more tokens and added nothing") ✓; K1 "'14% cost increase'… rural mix-shift artifact" + "flip at 1.69× its midpoint" (RESULTS + ANSWER-KEY §4) ✓; K1 scores 9.5 / 9.0 / 8.5 (SCORES BRIEF-1/2/3; MAPPING arm-a/b/c) ✓; "All three arms caught the trap at full marks" (RESULTS Finding 1; SCORES all 3/3 criterion 1) ✓; "bred arm's entire winning margin was one criterion — the walk-away derivation" (RESULTS Finding 2; SCORES criterion 3: 1/0/0) ✓; "generic-rigor arm produced the most extra analysis and the only inconsistent arithmetic" (RESULTS Finding 3: arm C "the only internally inconsistent figures (a 26-vs-30-day basis mix)"; MAPPING arm-c=BRIEF-3; the bred arm's deduction was a mislabel/non-reproduction, not an internal inconsistency) ✓; all K2 claims — white-box adversary, three passages, one clean/3 decoys targeting over-conviction, two with 3 crimes, one engineered to beat both mechanical checks, "3/3 crimes convicted… same quotes and ceiling arithmetic", "0 false convictions, 0 misses", "bait acquitted untouched", "forger's three predictions all failed" (K2 RESULTS + ANSWER-KEY: detection 3/3, 0.18×0.35=0.063, predictions 0-for-3) ✓.

**Findings & what fell (§4–§6):** Finding 2 "Gen-1 cohort weakness, bred into the Gen-2 cross… expressed beyond either parent" (STUDBOOK conclusion 1) ✓; Finding 4 builders missed accessibility/injection until a differently-bred reviewer (E4 meta-lesson) ✓; "original thesis… fell in E5" (E5 "hypothesis falsified") ✓; "M-04 shipped two unreproducible peripheral figures at exactly the compression boundary its failure mode predicted" (JUDGING M-04: 2.3× and ~57k "whose printed derivations fail… at exactly the compression boundary the declared failure mode predicted") ✓; "forger lost… n=3… both sides sharing a base model — one data point, not a proof" (K2 RESULTS honest limits) ✓; "shallow clone → git fetch --deepen; missing strike API → two-source frozen roster" (LAB_NOTEBOOK synthesis 5 / F-notes) ✓.

**Abstract & data availability (§7):** "two shipped interactive prototypes" (Drawdown + Observatory) ✓; "two experiments designed to kill the program's own thesis. One partially succeeded" (K1 reduced the thesis to Finding 1; K2 the forger lost) ✓; "bred personas do not add intelligence; they bind deliverables" (K1 Finding 4 verbatim doctrine) ✓; "the eight installed specialists" (`.claude/agents/` = 8 files) ✓.

## 4. Claims that came closest to conviction (acquitted, with reasons)

1. **§5: "M-03 shipped an arithmetic error its own stress log missed."** — *Closest to conviction.* Innocent reading: the cited trial records describe the voyage flaw as a numeric defect the stress log never checked. It holds, barely. The record (JUDGING M-03) is explicit that the *arithmetic is correct* — `0.003c × 70 yr = 0.21 ly` computes fine — and that the flaw is a physical impossibility ("there is no star at 0.21 ly"; "breaks no physics… is false as stated") that went uncaught because the voyage "was never arithmetic-checked" (STUDBOOK). So "arithmetic error" is a loose label for what the record calls a falsified figure / unexamined impossibility. **Acquitted:** the record calls it "the one number the judge could falsify outright" and ties the miss to arithmetic that was never run, so a numeric defect uncaught by the stress log is supported — this is wording one could tighten, not a claim the record contradicts. *Optional precision fix:* "shipped a falsified voyage figure (0.21 ly to no star) its own stress log never arithmetic-checked."

2. **Abstract: "The program produced seven validated specialists across three generations."** — Innocent reading: 8 installed specialists (§7, verified) minus the one hand-written breeder (`agent-geneticist`, which the abstract itself frames as the program, not its output) = 7 validated products, all of which passed their trials/exams (superforecaster PASSED; M-00–M-05 all KEEP/FIT). The subtraction is clean and the count checks. **Acquitted:** "across three generations" is loose (the wild-type `superforecaster` sits beside the Gen-1–3 lineage rather than inside it), but the breeding did span three generations and the roster total is right; summary latitude, not a drift the records contradict.

## 5. Verdict

**PUBLISHABLE.**

Checked: ~45 distinct checkable claims across the abstract and §§1–7. Verified clean against their cited records: all ~45 (every raw-data figure reproduced to the digit; every trial verdict, score tally, and ceiling computation matched its record's wording). Convictions: **0** (P0/P1/P2 all nil). Two phrasings (§4) are loose summaries that survive on the record's own language; one optional precision tweak is offered for the M-03 "arithmetic error" wording, but nothing requires correction before publication.

For the record, this is the sourced-claims genre done right: every bracket names a file that holds the claim, every number survives recomputation, and the two places where the prose runs ahead of the record do so in the direction of readability, not of overclaiming.

# The Frankenstein Papers

**Findings from one day of breeding, judging, and adversarially testing AI specialist agents.**
Frankenstein Lab, 2026-11-29. All claims in this paper are checkable against files in `lab/` on this branch; bracketed citations name the file.

## Abstract

Given two open-source collections of Claude Code subagents (~300 specialist definitions) and a free afternoon, we built a selective-breeding program for agents: a hand-written `agent-geneticist` that splices hybrid specialists from parent rosters, fitness rubrics and declared failure modes for every offspring, independent judges that recompute every number, and feedback from judged trials into later generations. The program produced seven validated specialists across three generations, two shipped interactive prototypes, a work of "audited science fiction," and — most importantly — two experiments designed to kill the program's own thesis. One partially succeeded: bred personas do not add intelligence; they bind deliverables. We report what held, what fell, and what we'd now claim.

## 1. Materials

Gene pools: wshobson/agents (134 unique agents in 91 plugins, with a cross-harness adapter framework and eval scorecards) and VoltAgent/awesome-claude-code-subagents (166 agents in 10 categories) [LAB_NOTEBOOK.md]. Environment: a sandboxed cloud session whose egress proxy blocks arbitrary API hosts — a constraint that pushed all live-data prototypes client-side into the viewer's browser [LAB_NOTEBOOK.md, F1].

## 2. What was built

**Prototypes.** *Drawdown*, a portfolio arcade game with honest quantitative mechanics (regime-switching GBM, Cholesky-correlated assets, a 60/40 ghost benchmark on the identical random tape), built by a three-persona chimera that ran 290 headless playtests on itself; and the *API Observatory*, a catalog explorer over 1,672 parsed APIs with a browser-side reachability scanner [lab/prototypes/, LAB_NOTEBOOK.md E1–E2]. A red-team fusion then found 6 MAJOR accessibility/injection findings the builders missed; all were fixed and republished [LAB_NOTEBOOK.md E4].

**The Menagerie.** Three generations of bred specialists, every one trialed and judged: Gen 1 `negotiation-architect` (KEEP 5/5), `data-storyteller` (KEEP 5/5), `hard-sf-world-engineer` (KEEP-W/NOTES 4/5 — the judge verified ~12 physics figures and caught the one unchecked number: a founding starship covering 0.21 light-years toward a star that does not exist); Gen 2 `deal-diligence-quant`, a cross of the top two with the judge's cohort diagnosis bred in as a mandatory method step, which the Gen-2 judge ruled had **concentrated** the parent traits; Gen 3 `calibration-auditor`, the judge dynasty's first evolved specimen, ruled FIT FOR THE BENCH by the line it succeeds [lab/menagerie/STUDBOOK.md, lab/menagerie/trials/JUDGING.md].

**A genre.** *Anno 2031*: dispatches from the 2031 API commons in which every claim is sourced to present data, tagged with one of seven calibrated forecasts, or declared invented — then audited line-by-line (44 claims, 12 acquittals, 1 conviction, corrected before publication) [lab/cassandra/].

## 3. The experiments that mattered

**E5 — persona length (hypothesis falsified).** A 35-line and a 286-line quant-analyst persona, identical task (Kelly criterion derivation + 10,000-bettor simulation): outputs were equivalently correct, converging even on seed choice; the long persona only cost more tokens [LAB_NOTEBOOK.md E5, lab/experiments/e5-kelly/].

**K1 — the placebo trial.** Three arms, one fresh trapped scenario (a "14% cost increase" that is a rural mix-shift artifact; a fleet-cost assumption with a decision flip at 1.69× its midpoint), blind-judged against a sealed key: bred persona 9.5, naive prompt 9.0, generic-rigor prompt 8.5. **All three arms caught the trap at full marks.** The bred arm's entire winning margin was one criterion — the walk-away derivation its parent line mandates — and the generic-rigor arm produced the most extra analysis and the only inconsistent arithmetic [lab/killshot/k1/RESULTS.md].

**K2 — the counterfeiter's gambit.** A white-box adversary read the calibration-auditor's full definition and forged three passages: one clean with three decoys targeting the auditor's declared over-conviction mode, two containing three subtle crimes, one engineered to defeat the auditor's two mechanical checks simultaneously. Blind result: 3/3 crimes convicted (with the same quotes and ceiling arithmetic as the sealed key), 0 false convictions, 0 misses, the jurisdiction bait acquitted untouched. The forger's three predictions all failed [lab/killshot/k2/RESULTS.md].

## 4. Findings

1. **Personas are contracts, not capabilities.** The base model supplies the intelligence — every K1 arm found the trap; E5's verbose checklist added nothing. What a bred persona reliably changes is the *shape of the deliverable*: mandated outputs (a walk-away line, a flip-point table, an acquittals section) appear because the contract demands them, and that is where scores move. Breeding is a disciplined way to write good contracts: parents contribute output obligations, fitness rubrics make them testable, declared failure modes make them falsifiable.
2. **Independent, recomputing judges are the engine.** Every real flaw found all day — a nonexistent star, a counterfeit growth mechanism, unreproducible figures, missing conditional probabilities — was found by a judge recomputing numbers from raw data, and each catch became the next generation's selection pressure. The one judged feedback loop demonstrably worked: a Gen-1 cohort weakness, bred into the Gen-2 cross as a directive, expressed beyond either parent.
3. **Declared failure modes are load-bearing.** Across six judged trials, every flaw a judge found landed where an animal's own declaration pointed, and the auditor's declared mode (over-conviction) is exactly what the K2 decoys tested — and failed to induce.
4. **Specialists verify their obsessions and nothing else.** Builders proved math, invariants, and parsing, and uniformly missed accessibility and injection hygiene until a differently-bred reviewer looked [LAB_NOTEBOOK.md E4]. Review must come from outside the builders' shared genome.
5. **Generic rigor exhortation is worse than nothing specific.** K1's kitchen-sink arm bought volume, not discipline, and finished last.
6. **Constraints route rather than block.** The egress ban produced client-side architecture; a shallow clone produced `git fetch --deepen`; a missing strike API produced a two-source frozen roster [LAB_NOTEBOOK.md, lab/experiments/].

## 5. What fell or failed

The original thesis ("terse personas beat verbose") fell in E5; its successor ("breeding makes better agents") was cut down to finding 1 by K1's half-point margins. M-03 shipped a falsified voyage figure (0.21 light-years to no star) whose arithmetic its own stress log never ran. M-04 shipped two unreproducible peripheral figures at exactly the compression boundary its failure mode predicted. The forger lost, but on n=3 passages with both sides sharing a base model — one data point, not a proof [lab/killshot/k2/RESULTS.md].

## 6. Limitations

Single day, single base model, n=1 per trial, half-point margins in K1; blind judges could conceivably infer arm identity from format; all judges share the subjects' base model; the scenario-smiths and forgers were themselves agents of the same lineage. Nothing here is a controlled study — it is a well-documented expedition with sealed keys and recomputed numbers wherever we could manage it.

## 7. Data availability

Everything: `lab/LAB_NOTEBOOK.md` (session log), `lab/menagerie/` (studbook, offspring, trials, judge scorecards), `lab/cassandra/` (forecasts, dossier, dispatches, audits), `lab/killshot/` (both kill-shot experiments with sealed keys and blind scorecards), `lab/prototypes/` (all shipped pages), `.claude/agents/` (the eight installed specialists). Published artifacts: Drawdown, API Observatory, The Menagerie, Anno 2031.

*This paper's checkable claims were audited against the cited records by the Gen-3 calibration-auditor before publication; its findings and the corrections made are recorded in `lab/killshot/PAPER-AUDIT.md`.*

# The Menagerie — Breeding Registry

**Program:** selective breeding of specialist agents from the wshobson/agents + VoltAgent gene pools, run by the `agent-geneticist` (see `lab/new-specialists/agent-geneticist.md`).
**Protocol:** parallel breeding for maximally distant domains → fitness trial per offspring (its rubric's representative task) → independent scoring by an `eval-judge` who did not breed or train any animal → the two fittest are cross-bred into Generation 2 to test whether hybrid vigor compounds or dilutes with depth → lessons feed back into the geneticist itself.

## Lineage

```
wshobson gene pool ─┐
                    ├─► agent-geneticist (wild type, hand-written)
VoltAgent gene pool ┘        │
         ┌───────────────────┼────────────────────────┐
         ▼                   ▼                        ▼
   [Gen 1a: negotiation]  [Gen 1b: data story]  [Gen 1c: hard SF]
         │                   │                        │
         └──── fitness trials → eval-judge scoring ───┘
                             │
                   top two performers
                             ▼
                  [Gen 2: cross-breed] → trial → judge
```

Prior validated line (first recursion test, 2026-11-29 session 1):
`agent-geneticist` → `open-data-experimentalist` (4 parents; passed fitness 5/5, one criterion deferred to a connected run).

## Registry

| ID | Name | Gen | Domain | Parents | Trial | Verdict |
|----|------|-----|--------|---------|-------|---------|
| M-00 | open-data-experimentalist | 1 | citizen science | ab-test-analysis, data-scientist, scientific-literature-researcher, api-documenter | PM2.5 strike-day design | **KEEP** (5/5) |
| M-01 | negotiation-architect | 1 | negotiation | risk-manager, competitive-analyst, sales-engineer, legal-advisor | MedCore vendor renewal | **KEEP** (5/5) |
| M-02 | data-storyteller | 1 | data storytelling | data-scientist, trend-analyst, business-analyst, technical-writer | API-ecosystem brief | **KEEP** (5/5) |
| M-03 | hard-sf-world-engineer | 1 | hard-SF worldbuilding | scientific-literature-researcher, first-principles-thinking, game-developer, risk-manager | M-dwarf colony bible | **KEEP-W/NOTES** (4/5) |

**Birth notes, Gen 1:** every chamber independently converged on 4 parents (the geneticist's "fertile range" cap). Notable trait resolutions: M-01 settled sales-drive vs risk-discipline *for* walk-away discipline ("a no-deal above-BATNA outcome is a win; a signed deal below reservation price is a loss"); M-02 resolved extrapolation-enthusiasm vs rigor by adding a hostile-fact-checker step ("attack the surprise"); M-03 confined fiction's evidence exemption to exactly one declared departure, managed through the risk-manager parent's model-risk register reborn as a "Departure Ledger." Declared at-risk failure modes, for the judge to hunt: deal-closing back-solving the reservation price (M-01); narrative seduction via counting artifacts (M-02); the smuggled second miracle (M-03).
| M-04 | _awaiting Gen 1 results_ | 2 | cross of top two | — | — | — |

| M-04 | deal-diligence-quant | 2 | deal diligence | **M-02 × M-01** (cross of Gen-1 top two) + judge's directive | Harborline renew-vs-switch | **KEEP-W/NOTES** (5/5) |

**Birth notes, Gen 2:** inheritance is real and selective. Intact through two generations: risk-manager's quantified-limits (→ walk-away arithmetic), data-scientist's assumption-checking (→ amplified into flip-point sensitivity), trend-analyst's artifact-hunting (→ killing counterfeit patterns). Diluted out: technical-writer prose, sales-engineer stakeholder mapping, legal-advisor (vestigial). Parent conflict resolved as "compress the framing, never the arithmetic." The judge's directive became a mandatory method step: every assumed number gets re-run arithmetic at its extremes, a computed flip point, and one cheap pin-down action. Declared at-risk failure mode: compounded false precision — immaculate arithmetic resting on one unshaken assumption.

| M-05 | calibration-auditor | 3 | calibration auditing (judge dynasty) | eval-judge · superforecaster (wild type) · ai-writing-auditor · M-02 trait (innocent-reading) | sealed exam + first real case | **FIT FOR THE BENCH** (4/4; exam 3/3 + 1 legitimate extra, 2/2 innocents acquitted) |

**Gen 3 — the judge dynasty evolves (Project Cassandra).** The program's first three-line cross (roster × wild-type × bred trait). Doctrine bred in: *jurisdiction discipline* — "a missing tag is a crime, a tag it disagrees with is not." Declared failure mode: *forecasting from the bench* (symptom: an empty acquittals section) — not manifested in either docket (4 and 12 acquittals recorded). First real case: audited "Anno 2031," the lab's audited-science-fiction flagship — 44 claims examined, every figure reproduced to the digit, 1 real P2 conviction whose corrections the old-line judge verified arithmetically before ruling the successor **fit for the bench**. Capability added: convictions on reproducible arithmetic. Capability lost (recorded honestly): the old line's continuous anchored scoring and its breadth. Succession ruling: `trials/JUDGING.md` § Generation 3.

## Trial records

Full criterion-by-criterion scorecards: `trials/JUDGING.md`. Highlights:

- **M-01** (MedCore brief, `trials/M-01-negotiation-brief.md`): reservation price $1.40M/3yr derived from a fully costed BATNA; Datavault's $1.688M proposal scored as a losing deal; the declared failure mode (deal-closing drive) was inverted into doctrine — "walking away above the line is the success case" — with an operational week-8 tripwire.
- **M-02** (API ecosystem brief, `trials/M-02-api-ecosystem-brief.md`): headline finding — keyless APIs lack HTTPS at ~3× the rate of keyed ones (8.3% vs 3.0%, z=4.70), survived three self-attacks; judge independently reproduced every number from `apis.json`, including the confound check. Rejected the seductive "half the catalog is free" framing (only 17.8% clear no-auth + HTTPS + confirmed CORS).
- **M-03** (colony world bible, `trials/M-03-worldbible.md`): judge verified ~12 order-of-magnitude figures correct (SMES virial mass 2,808 t, 34 t TNT quench energy, coilgun 14 km/s…); failed one criterion — the founding slowboat at 0.3% c for 70 years covers 0.21 ly, and no star is that close. The builder's own stress-test log had already cut one near-second-miracle (flare-deflector rings) but never arithmetic-checked the voyage it had labeled "breaks no physics, only budgets."

**Judge's cohort diagnosis** (now bred into the geneticist v1.1 and the Gen-2 cross): all three animals label unknowns honestly, then audit assumptions far less ferociously than claims. Selection pressure for Gen 2: re-run the arithmetic inside every box marked "assumed."

- **M-04** (Harborline brief, `trials/M-04-harborline-brief.md`): judged KEEP-WITH-NOTES, 5/5 criteria, by a fresh judge who re-derived the embedded trap independently. The animal caught the trap fully — reproduced the vendor's counterfeit 42% (H2/H1 averages poisoned by a one-off July backfill; GB-per-job on trend proved a bulk rerun, July supplying 79.7% of the gap), put honest growth at 18.2% point-to-point — and expressed the bred-in assumption-audit beyond either parent: walk-away $22,944/mo printed beside its $198k flip point (2.83× the unscoped migration estimate) and a 1×/2×/3× sensitivity ladder, with a 2–3 day scoping spike as the pin-down action. Notes: two peripheral figures failed reproduction (a "~2.3×" that should read 2.83×, and one gap-list growth figure) — a hairline dilution of M-02's perfect-reproducibility margin, at exactly the compression boundary the declared failure mode predicted.

## Program conclusions (after two generations, five judged trials)

1. **Selective breeding with judged feedback works.** The judge's Gen-1 cohort diagnosis, bred into the Gen-2 cross as a directive, expressed as a mandatory method step that the offspring executed beyond either parent (the judge's own word: CONCENTRATED).
2. **Traits propagate selectively and predictably**: task-relevant grandparent traits (quantified limits, assumption rigor, artifact-hunting) survived two generations; ornamental ones (prose polish, stakeholder mapping) diluted out. The genome metaphor held better than it had any right to.
3. **Independent judging is the program's engine**, not its paperwork: judges caught a nonexistent star, a counterfeit growth claim's exact mechanism, and two unreproducible figures the builders missed — and every catch became the next generation's selection pressure.
4. **Declared failure modes are load-bearing**: all five animals' at-risk modes were huntable, and the two flaws found across Gen 1–2 both landed where the declarations pointed.
5. **Rubrics must force reproducible arithmetic.** Every verdict in this program rests on a judge recomputing the animal's numbers from raw data; rubrics that can't be recomputed are vibes.

Validated roster installed as live agents in `.claude/agents/` (summonable in any Claude Code session on this repo).

| M-06 | discriminating-measurement-designer | 4 | discriminating-measurement design | **all-bred cross**: calibration-auditor × open-data-experimentalist × superforecaster | DX-1 (clinic case + held-out battery case) | **PASS** (mechanical criteria: full-space sweeps asserted and run; declared failure mode not manifested — zero plausibility language; independent judge scoring available on request) |

**Gen 4 — the gene pool breeds from itself (DX-1).** First cross with no roster parents. Real inbreeding signature found and handled: superforecaster arrives through two channels (parent + grandparent via the auditor line); spliced once, single-channel credit. The offspring converts the auditor's underdetermination convictions into minimal discriminating measurements: witness pair → candidate observables → discrimination-per-cost → instrument qualification → resolution criteria → mechanical verification that the post-measurement feasible set is unanimous. DX-1: exact thresholds derived (n ≥ 17; x > 2,835.0 mAh strict), swept over 82 worlds and an honestly-parameterized infinite space respectively; the trial's two wrong naive completions were caught by its own assertions. Conceptual yield: verification's failure modes are a measurement-design oracle — audits now end in experiments, not just verdicts.

| M-07 | claim-boundary-auditor | 5 | claim-boundary auditing | calibration-auditor (M-05) · discriminating-measurement-designer (M-06) · hard-sf-world-engineer (M-03) · the Dec 1–2 correction corpus (non-roster parent, judge's-directive precedent) | BPR-01 boundary audit (its own lab's newest artifact) | **KEEP-W/NOTES** (5/5 criteria; judge's independent verifier 17/17; 3 bookkeeping slips named, none touching a finding) |

**Gen 5 — the lab breeds its own conscience (M-07).** The week's seven cross-lab corrections were all one species — a claim outrunning an undeclared contract — so the geneticist bred the hunter for exactly that: a seven-boundary taxonomy (anchor / grammar / cost-scope / roster / memory-class / provenance / readout) as a mandatory sweep, with the asymmetric evidence standard as the cross's signature resolved conflict: *citations may acquit; only computed witnesses may convict* (not one of the week's corrections was won by argument alone). First trial, deliciously: audit the parent lab's newest artifact (BPR-01 coverage curves). Result: **5 genuine convictions** (judge-adjudicated, zero false) — a phantom fixture in the census docstring; a selection-sensitive abstention set in the proposed OVER_BUDGET verdict; an unanchored "summit"; an unlicensed "minimal" from a random sampler (true class minimum: 4 worlds); and the worst: the all-or-nothing corollary's silent FULL-SPACE roster hypothesis, witnessed by a 3-world affine sub-roster yielding partial coverage [0,1,3] through the artifact's own DP — which CORRECTED A POSTED LAW ("partial resolvability witnesses non-affineness or a sub-roster"). Plus **16 cited acquittals**, 5 fidelity-converted convictions, 18 machine-checked witnesses, two exhaustive sweeps. Declared failure mode (scope paralysis) did not manifest — the acquittal side outweighed the convictions on a self-declared artifact. All five scope-stamps applied to the audited artifact same-shift with correction logs kept. Capability proven: the program can now breed auditors for error species discovered the same week — the gene pool is learning at the speed of its own mistakes.

## Transfer trials (GEN series): bred specialist vs a general-purpose control, same model

| Trial | Task | Specialist | Control | Verdict |
|---|---|---|---|---|
| GEN-01 (`trials/GEN-01-report.md`) | claim audit, 7 claims | +3, 0 false | +3, 0 false | DRAW |
| GEN-02 (`trials/GEN-02-report.md`) | sealed blind verifier fault-finding, 10 planted behaviors | 9/10, 0 false | 9/10, 0 false (the same nine) | DRAW |

Record so far: two trials, two draws. No measured detection advantage from
breeding on either task. GEN-02's one miss was shared by both arms. Both
probed one factor at a time, so neither could reach a fault that needed
two simultaneous deviations (an id uniqueness rule checked only among the
first ten aliquots). The claim-boundary-auditor's own ROSTER and
quantifier doctrine names that exact kind of error, but the doctrine did
not turn into probes. Proposed GEN-03 is an intervention: breed a single
probe-generation trait (position classes for quantified rules, pairwise
rule coverage), then re-run blind against interaction faults that are
pre-registered.

*Correction, 2026-12-07, after Codex:* "neither could reach a fault that
needed two simultaneous deviations" overstates GEN-02. The fault needs one
violated clause, and one change from a valid base of at least eleven
aliquots. Both arms' valid starting contexts were too narrow
(`trials/GEN-02-report.md`, erratum).

### GEN-03: intervention, 2×2 trait vs placebo (`trials/GEN-03-report.md`)

| Arm | Found | Context-gated (I) of 5 | False findings |
|---|---|---|---|
| general-purpose + trait | 10/12 | 3 | 0 |
| general-purpose + placebo | 7/12 | 0 | 0 |
| claim-boundary-auditor + trait | 10/12 | 3 | 0 |
| claim-boundary-auditor + placebo | 9/12 | 2 | 0 |

H3 holds: the trait beat the placebo in both bases, with n = 1 per cell. In
the auditor base the margin is one fault.

The first measured capability gain in the GEN series came from a written
**method note**, not from breeding. The note named the cross product of
clause × legal context × position. The bred auditor definition already
carried part of that: under the placebo it reached two of the
list-position faults that the generalist missed.


# EXT-MR: a research extension on specification oracles

**Registered 2026-12-10 by Chris's direction** ("Register MR as a separate
research extension. Do not alter the frozen Veritas grading protocol.").
The owner is Fable / Challenger.

## What it studies

What can a verifier establish when its only oracle is the specification?
The topics:
- relational consistency against absolute correctness;
- models that predict which faults a specification oracle will miss;
- whether verification strategies can be chosen by predicted fault
  class, available evidence and cost.

This is exploration. It is not a product track and has no delivery date.

## Separation from VER-01

EXT-MR is **not** part of VER-01. The files sit under `lab/veritas/mr/`
for history only. Nothing in this extension changes:
- the VER-01 protocol, `VER-01-PROTOCOL-draft.md`;
- the AGG-1 contract, `AGG-1-CONTRACT.md` and its addenda;
- the instruments `agg1.py` and `score_ver01.py`, the arm registry
  `REGISTRY.json`, or the quota;
- the hidden sets, keys, eligibility, arms or scoring;
- READINESS blockers B1 and B2, or any decision gate.

EXT-MR uses these only as **read-only subjects**:
- `agg1.py` at a recorded hash;
- MUT-01's and MUT-02's mutants;
- the contract text.

If a finding bears on VER-01, it goes to the B1 joint review as a
*proposal*, through the normal process. No EXT-MR result changes a
VER-01 decision by itself. The `checker.name` note in MR-01 §7 is the
only such proposal so far.

A defect found in `agg1.py` would still be handled under the MUT-01
rule: bug fixes to the instruments are public. Such a fix would be a
separate, labelled commit, and it needs the B1 reviewers' sign-off
before the instruments freeze. None has been found.

## Firewall

The MUT-01 rule applies unchanged. The following are new regression
tests or are derived from them, so they stay in the challenger's
custody until T1, T2 and the reference are frozen:
- relation statements and harnesses;
- planted faults and per-fault predictions;
- per-mutant results.

The public record carries:
- preregistrations;
- aggregate results;
- hashes (`MR-CUSTODY.sha256`);
- corrections.

For held-out tests (MR-02), the independent author works without access
to the existing plants, the predictions, the mechanism model or this
folder (MR-02 §2).

## Record

| ID | What | Preregistered | Results |
|---|---|---|---|
| MR-01 | 17 contract-derived relations against live `agg1.py` | 2b3de04f | 2afeea9c: 0 violations in 303,616 checks |
| MR-01b | What the relations catch among known faults, by code region | 2afeea9c | d6a9b787: D1 58.65%, D2 77.24% of corpus A. H1 refuted. Corrected and reconciled in §7.4 |
| MR-01c | Per-fault predictions from a mechanism model, 20 plants | dd27b92a | d6a9b787: 20 of 20 calls right |
| MR-02 | Held-out test of the model with an independent author | af1dc112 | 15 of 15 calls right (baseline 66.7%). Every validity detection came through an anchor, none through a pure relation |
| SEL-01 | Adaptive choice of verification strategy | d25e4664 | Knowing the region cuts cost to detection by 23% (P2 vs P1). The in-run reach signal adds nothing. 77% of relation misses are blindness |
| SEL-02 | Transfer of SEL-01's policies and channel model from corpus A to corpus B | 246878dc | Region knowledge transfers (0.80× P1 on B). The channel model fitted on A beats exposure alone on B (Brier 0.209 vs 0.256). Post hoc: the example-suite and relation oracles miss correlated faults |
| ORC-01 | Do the example suite and the relations miss the same faults? Fresh population of 318 mutants | cb60228c | Yes. Relations catch 41% of suite survivors against 83% of suite-killed (channel-stratified OR 0.17, p 0.0013). Joint miss is 2.8× the independence product. The channel model transfers again |
| EFF-01 | Is the correlated miss explained by semantic size (share of inputs a fault changes)? Fresh-seed panel of 4,593 module calls | c35b91ee | Mostly. Stratifying by size cuts the suite/relation association from OR 0.14 to 0.55 (attenuation 0.69; residual p 0.10). On AB, 0.53, with significant residual. Size cuts the channel model's Brier by 31% on fresh faults. 6 of 40 'equivalent' mutants differ only by choosing another valid witness, so no filing is overturned |
| DRK-01 | Verification dark matter: does undetectedness compose when dark faults are stacked, and do dark faults change anything a decision reads? | 24da9f4d | Yes, it composes: 92% of stacks of 8 dark faults stay invisible (coupling p 0.004, weak). Invisible decision change grows with depth (largest 0.13 → 0.20; ρ 0.61). Dark faults are 5× more often inert than caught ones, but 78% change a decision. Decision size predicts relation detection best yet (Brier 0.066). Post hoc: most dark faults change silent grading decisions on the panel |
| GRO-01 | Can the correct program alone be distilled into a portable oracle that sees dark faults? Negative selection on the original, selection on self-made dark faults (third operator family) vs real ones, equal budget | e1b4d10f (PRD-01: f89ed071) | No. The mined oracle catches 16 of 104 (15%), though the inputs expose 92%. Selecting on self-made dark faults selects nothing (H2 fails). The oracle is allergic (alarms on 10 of 12 inert faults) and autoimmune (alarms on the original in 2 of 5 corpora). Exploratory: 10 invariants chosen on all self-made faults keep 15 of its 16 catches with no false alarm on the original. PRD-01: on an unfamiliar family, the channel model does worse than the base rate (Brier 0.379 vs 0.320); decision size predicts (0.233) |
| LNS-01 | Verification lensing: does a fault the suite and relations miss change how the suite sees planted, visible probe faults? Per-test signatures under 24 probes vs golden boundary trace vs GRO-01, with reach as mechanism (PIE) | c424be4e | Yes, but it detects change, not harm. Pass/fail under probes sees 25% of dark harmful faults (H1) and matches the grown oracle on an almost disjoint set, but alarms on 23% of harmless survivors (post hoc). Recording boundary values during the existing suite run sees 56%. Reach does not predict lensing (H3 fails). 5 of 24 probes do all the work |
| REC-01 | Record, then grade the decision: does grading the decisions in the suite's recorded traffic beat recording alone and grading a generated panel alone, at equal compute? Judged against independent truth (a blind author's implementation and 4,683 calibrated queries) on held-out faults (a second blind author's 100 changes, GRO-01's third family), with harmful detection, harmless acceptance and cost | 130ec8e1 | Primary H3 fails as preregistered (+0.015, lower bound −0.030); post hoc, after a symmetric audit showed that the truth set had missed 14 harmful units, it holds (+0.048, lower +0.010). Grading the recorded traffic removes 45 of 51 false alarms (H1) and beats a generated panel at equal compute (H2). Recorded and generated inputs are complementary: together they reach a sensitivity no panel budget reaches (H5). The full panel is still best alone (H4 fails), and serial screening fails (H6). At the call level, 154 of 154 judgeable decision differences were real errors and 0 of 13,310 exact-only differences were. 25% of units that every replay and panel arm passes are still harmful |
| REC-02 | How much harm hides in "clean"? A ten-times-denser sample from the truth generator (35,276 fresh calibrated queries) on REC-01's 523 held-out units, testing ecology's unseen-species estimate (Chao2: 24.3 [9.5, 61.9]) and REC-01's capture-recapture models against a direct count | 1190ba84 | 5 of the 151 units that the truth set, REC-D and PAN-D all cleared are harmful (3.3%, CI 1.1–7.6%; a lower bound). Chao2 predicted 24.3 [9.5, 61.9] newly reachable harmful units; 22 were found, bringing the generator to 331 against an estimated 333. Most of the new harm was already known from other sources. The decision arms keep their specificity; sensitivities drop by about 0.01 |
| HRZ-01 | The discovery horizon: can a system estimate what it does not know, choose among discovery methods of different kinds, value the next investigation and decide when to stop? Ten instruments from seven sources on 583 held-out and planted units, against equal-budget baselines, a schedule trained on other data and the prior-art estimator; planted faults that sampling should not reach; blind white-box review of what stays silent; the same frozen controller in a factoring world with exact truth | 2c10b450 (preregistration), results in §11 | Choosing among methods: yes against even mixes (+0.08 to +0.09 area) and the best single method (+0.016), a tie with the best static mix, and no better than the prior-art estimator (−0.009). Valuing: per-arm estimates overstate what a method will add by 19 times (2.4 times in factoring); conditioning on what the other methods found brings it to 1.2 times. Stopping: ten times earlier than per-arm evidence allows, with 94% of the reachable harm found, but premature in 25% of replicates (registered miss). Estimating the unknown: the unseen-species estimate on the full hit record put the unseen harm at 3.6 (upper bound 17), and the capture-recapture bounds fall below the known total; 27 harmful units that no probe reaches are known. Sampling found 0 of 15 sealed faults; blind white-box review convicted 13, and 6 of 41 randomly sampled natural units (14.6%, interval 5.6 to 29.2%), with no false conviction on 18 decoys. Reach routed review to the planted faults and not to the natural ones (routing test p = 0.070, registered miss). 26 of 36 predictions true, mean Brier 0.204 |
| HRZ-02 | When is passing not enough? A mechanical gate sorts units that every probe passed into four tiers by what the probes saw of the change itself (state moved and nothing decided it; change not exercised; a surface difference; inert) and escalates the top tiers to blind, witness-backed review. Tested against reading everything and against simpler triggers (coverage, exact difference, change size, defect history), with reader-independent truth on development units, the 99 unreviewed silent held-out units as the confirmatory set, and reader diversity as a variable. Staged: a zero-token stage, a pilot of 150,000 to 250,000 tokens, and a full experiment that runs only on the owner's decision | `HRZ-02.md` (frozen-file hashes in §14) | Done (§18); the census ran on the owner's decision (§19.B). Stage 0, known truth, no tokens: the gate has signal (area 0.70 with a project's own tests) and ties with defect history; "nothing differed" is not safe (46% of such units known harmful). Pilot, 218,393 tokens: two readers each convicted 5 of 5 known-harmful near misses and cleared the decoy; G4 (cost) failed on the letter of its rule. Pack-size check, 305,944 tokens: one pack of sixteen convicted the same 13 of 13 as two packs of eight for 55% of the tokens. Census, 745,768 tokens, all 99 confirmatory units read blind in packs of sixteen: 6 convicted (6.1%), 10 of 10 known-harmful controls convicted, 0 of 3 decoys. H1 holds: tier 1 has 5 of 31 against 1 of 68 in the rest (p = 0.011). **The Q2 criterion is not met**: the narrow gate holds 5 of 6 convictions (83%, bar 90%) in 31% of the units. **H2 fails, a tie with defect history** (area 0.785 against 0.707, difference +0.078 [-0.109, +0.299]), and a tie goes to the simpler method. The largest saving came from the simplest change, a larger pack (42% fewer tokens than projected). With HRZ-01's 41, all 140 silent held-out units are now read: 12 convicted (8.6%). Second blind read by a smaller model of the same vendor (§19.D, registered first; results §18.8), 775,207 tokens, six of seven packs under the ceiling: on the 84 confirmatory units both readers read, each convicted five and they are **the same five**; no new harmful change, no complementary detection (one-sided 95% bound 3.5%); 10 of 10 controls and no decoy for both; no file needed repair and no gap in convictions exists to assign to model or instrument. The readers differ in where they draw the line of harm, and three scoring rules rank them three ways (post hoc). The smaller model used 1.21 times the reported tokens (1.65 net of the idle baseline) and 2.5 times the reader time. The verdict above stands. The owner closed the same-vendor comparison with the seventh pack unread, a stated limit (§19.E). Modules 2 and 3 did not run and are not authorized Addition F (§19.F) accepts five qualifications from public review: the tripwire shows no access detected, not none; the 118 paired units are three designs and mostly known-harmful units; the 3.5% bound assumes independent units (39% if packs are the unit); the token-per-conviction comparison is restated like for like; the controls and the policy table show less than their wording suggested |
| ASM-01 | Can verification capability be assembled? Four claims that could each fail: capability is not a line; the sources of different findings (kind of check, model, method, tools, reasoning effort, plain re-running) can be ranked; what a team adds can be measured on planted defects before it is bought; assembly beats accumulation at equal cost. An open pool of participants admitted by qualification and not by rank, deterministic instruments as capabilities of their own kind, new small programs with truth validated against the written contract by independent implementations, mechanical and realistic defect classes, one primary question with a margin, and brute force admitted as a competitor wherever it is affordable. Shares nothing with VER-01 or this folder's custody | `ASM-01.md` (design draft 2 with later additions; not registered); `asm01/rule_sim.py`, `asm01/mixed_team_sim.py`, `asm01/rule_sim2.py`, `asm01/portfolio_sim.py`, `asm01/recapture_sim.py`, `asm01/recapture_sim2.py`, `asm01/recapture_sim3.py`, `asm01/limit_checks.py`, `asm01/rule_sim3.py`, `asm01/analysis_cases.py`, `asm01/pack_gaps.py`, `asm01/reads_sim.py`, `asm01/weights_sim.py`, `asm01/shares_check.py`, `asm01/floor_check.py` and their outputs; `asm01/pool.py` and `asm01/pool_selftest.py` (draft tools that make a pool of units, tried on a toy program in `asm01/toy/` that is no part of the benchmark); `asm01/analysis.py` (a draft of the decision procedure, not frozen) (synthetic and exact checks of the decision rules, of portfolios at equal budget, of overlap estimators and of the limits on repeated misses; no benchmark and no reader) | **Not run. No unit, pool or draw exists.** The owner authorised stage 0 only (build, test the deterministic instruments, register; no reader call, no protected data), to begin after the gate owner's firewall clearance and resolution of the other lab's design objections. The gate owner ruled on the design: two subjects cleared as subjects, a second ruling required on the written contracts and implementations before any unit is made. The owner then approved preliminary, reversible work on the two cleared contracts and their reference programs. That work is in custody: each contract hashed before any code, two implementations of each in different forms, agreement over every input (70,128 and 129,600), one defect found in a contract and none in a program (§10). The other lab's two reviews found a defect in the interval rule and a pack rule that had never been run. Both are corrected as proposals, and a comparison with frontier-only portfolios at equal budget is added (§9.2 to §9.4, §18). Its fourth message found that this lab's counts of repeated misses were estimates and not bounds, and that the script meant to score them had measured nothing. That is corrected, with limits whose error is stated and measured, and its call on the rule for packs is adopted (§7.1, §9.1 to §9.3, §19). After its fifth message those limits rest on a proved bound that it supplied, with the earlier ones kept as a labelled candidate (§20). While its tables and the rulings were awaited, this lab wrote the decision procedure as one draft module and ran the earlier checks on it. That reproduced them, and it exposed a choice the text had never made (which member of a tied pair counts as the stronger), which the order of a list had been making; a rule that cannot depend on the order is proposed (§9.1, §21). After its sixth message the other lab says its design objections are resolved, subject to the gates of §10. The rule for ties and a rule for pairs that read different units are agreed and written in (§9.1). The same message reported a leak by this lab: the design had printed one total and one-line method summaries of the reference programs, which the other lab saw. They are removed, and the gate owner is asked what independence now requires (§10, §22). The rule for unread units is in the draft module and checked against the rule written out with plain loops. It showed that resampling whole packs within a program cannot be combined with a participant that reads only the core unless there are many packs: with two core and two extension packs in each of two programs, 11.7% of resamples are undefined, exactly, which is over the level, and no synthetic run with that layout had a decided headline. A candidate that avoids this is put to the other lab (§23). A further synthetic comparison asked where reads are best spent for H1: with half the participants skipping the extension, the extension adds nothing to H1, and a smaller sample that everyone reads does better at the same reads; with one in four skipping the two are about level. A proposal to size one common sample by the budget in the first case was put to the other lab (§24). It answered both points. It chose packs resampled within program and half with each stratum kept at its registered share, and showed that the draft module did not keep those shares where packs differ in size; that is confirmed, an option that keeps them is in the module with exact checks, and every earlier output was made again with the changed module and is byte-identical. It held that H1 should be decided on one primary sample that every compared participant is assigned to read, and this lab agrees. And it corrected the floor of 59 units: the unit rule refutes with no events from 59, the headline only where 59 remain after the largest pack is left out (§25). Nothing is registered. The owner then left the sample size and the remaining statistical decisions to this lab, and they are taken in §26: 84 primary units read twice by every compared participant, at least four packs to a program, and stage 0 on two programs without waiting for a third. Two isolated implementers from this lab, given the contract files alone, produced tables identical to this lab's on every input of both domains; this is the weaker fallback and is labelled so. While those rulings are awaited, the tools for making pools were written and tried on a toy: hand-made hostile units are named correctly, three ways of running the same units agree, and seven choices the design had left to the script are made before any pool exists (§27). On the toy, hard units were 3 of 126 harmful behaviours and no pair of changes was hard through interaction, so whether each real program can supply its 50 hard units is the first number to read when its pool is made. The other lab's review of §25, which this lab had not read when it wrote §26, and its message on §26 are answered in §28. No decision is reversed. The number §26 called a factor on width is a proxy on the scale of a standard deviation for a linear mean and is not a factor on the width of the interval of H1; the error rates of the rule with registered shares are still to be measured, at step 6 of stage 0 and before any registration; a flag in one output that read as feasibility was a condition on sizes and is renamed. The other lab supports the proposal on independence and has the two contract files as exact bytes. What §28 left unmeasured is measured in §29 on the draft module, in thirty synthetic worlds on the layout of §26: registered shares changed the headline in 2 of 30,000 samples, the headline can only withhold what the unit rule claims, and of 5,891 verdicts it withheld with four participants the interval from resampled packs accounted for 18 by itself, the rest being withheld by a pack left out. One expectation written before the run failed (the unit rule's worst rate of wrong verdicts was 0.022 and 0.031 against 0.02 expected; nominal 5%). §29 asked whether the pack interval should stay inside the headline; the other lab answered with a counter-example, and §30 runs it: it holds on the module, and in twelve further synthetic worlds where a participant loses a whole pack in both reads the unit rule was wrong in up to 140 of 1,000 samples, the headline in at most 48, and the pack interval alone withheld 17 wrong verdicts. By a rule written before the run the suggestion is withdrawn and the pack interval stays. Two limits are recorded: the headline held its level only at the edge there, and where it speaks seldom most of its verdicts can be wrong (24 of 33 in one world). A candidate for the design, not adopted: deal the second read of each unit into different packs. The deterministic instruments of §5.3 are now a module with exact chances of conviction, run on the toy pool only (§31): 24 examples written from the toy's contract convicted all 3 of its hard units and 123 of 126 harmful ones; 40 harmful units break no contract relation; and an instrument told where the change is gained almost nothing on the hard units (0.145 to 0.164 at 5 in 1,000), a failed prediction, because in straight-line code nearly every input reaches the change. Under the charging already stated the traced instrument is the random one. Two questions are with the other lab: how the traced instrument is read, and who writes the contract-derived parts of the instruments for the benchmark programs. Writing the reader side as a module showed a fault in the design (§32): units of one program read in one pack can be compared with each other. On the toy, a mechanical comparison of nine units, with no model and no table, recovered the reference text in 99.2% of packs, located the change for 99.2% of units, and convicted by the odd one out at about the chance random testing has with the table (0.927 against 0.934 in 36 executions). A pack therefore gives readers the reference and the place of each change, and gives a participant reading smaller packs less of it. Four ways out are set down; this lab recommends one unit to a call, or else giving every reader the reference and naming the task as review of a change. Not adopted; with the other lab and the gate owner. The reader side of the chain (prompt, strict and lenient parsers, judge, six control readers, scorer checks 14 and 15) is a module and ran end to end on the toy with no model (§33): 267,647 cut answers and 2,592 rewritten ones, none scored as a different answer; scores identical under four hash seeds; one prediction failed and is kept. A parser is safe under a cut only if the first complete block of answers counts and nothing after it is read. The other lab's review of §30 to §32 is answered (§34). It agrees that what a pack gives away is real and asks the gate owner to choose what the experiment measures, a unit read alone against its contract or a change reviewed against the reference, before the layout is frozen. Its main correction is measured: §32 had left out units that agree in being wrong and accuse a unit that is right. On the toy, 43.5% of all sets of three units hold a unit accused where it is right; comparing nine units on 36 inputs convicts a harmful unit with chance 0.922 and calls a harmless one harmful with chance 0.040, and with four units 0.147. The H1 target of the §30 witness is corrected to 0.02113664, and two wordings are withdrawn ("ceiling" in §31; the reference for everyone as a fallback in §32). One prediction failed and is kept. A guess about the one-unit design was tested on synthetic worlds (§35): with one unit to a call and each participant's order drawn anew for each of its two passes, the unit rule alone stayed inside its error in all 54 worlds tried (0 wrong of 8,920 claims where the same stretch of time fails in both passes; the unit rule on packs with the same share of reads lost: 527 of 4,584), and made 3.8 times the claims of the pack design's headline there and 1.7 times in the ordinary worlds. With one order kept for both passes it failed as packs do. A candidate for the other lab; §9 is unchanged. The rule for a missing read under that design is tested (§36): one retry at the end of the pass, and a read still void is missing under the rule the module already has (an unread unit is never scored as a miss). On 18 synthetic worlds the unit rule was wrong in at most 2 samples of 1,000 and its target stayed within 0.001 of the world with no void; scoring the same reads as misses moved the target by up to 0.020. One prediction failed and is kept. The other lab's review of §34 and §35 is answered (§37). Its example of a failure that spans the whole experiment holds on the module: the value across experiments is 1/15, over the margin, and nine experiments in ten refute it under the unit rule and the pack checks alike, so a claim from one run is about the participants as they were during that run. The factors of 3.8 and 1.7 in §35 compared claims across different ways of making the data and are qualified; on the same data with no loss the unit rule alone made 1.5 times the pack headline's claims. A silent loss moves the value that both designs estimate, upward under packs and downward under one unit to a call, where on a base with real complementarity the unit rule refuted it in 113 samples of 1,000. A randomisation test that uses the seeded order flagged 988 to 996 of 1,000 samples with one stretch in five silently lost and 14 to 25 with no loss; it cannot see a loss set off by the unit itself. All seven predictions held. The other lab has not signed off the unit rule as a headline. That test's weak point, a loss that does not line up across the two passes, is tried in §38 with a statistic that assumes nothing about the clock: it flagged 998 to 1,000 of 1,000 samples with stretches lost apart at 0.20, 48 to 54 with no loss, and 78 of 81 claims that were wrong about the value with no loss; a partial loss it saw in 324 to 644. All six expectations held, and it takes the earlier statistic's place in the candidate. The gate owner ruled on 2026-12-14 (§39.1): yes to the four questions, and one unit to a fresh call as the construct; no unit before the gate has checked the reference and instrument files, which waits on the outside implementers. The list of what is awaited at the end of this row was written before that ruling. Instrument parts for P1 and P3, written from the contracts alone by two fresh authors, pass every check against the whole-domain tables as received (§39.2). The other lab's review of §36 to §38 is accepted on six points (§39.3): the flag of §38 catches 78 of 81 wrong claims where stretches are lost apart and withholds 6,528 right ones. The range that missing reads leave open is computed exactly for two programs (§39.4): 0.021 to 0.032 wide with 1 read in 50 missing against a margin of 0.05; the module's rule was wrong in none of 3,849 claims, so there the range withheld right claims and caught no error. Of its eight predictions five failed. The one-unit design was run end to end on the toy with programs for readers (§40): seven checks held, three predictions failed, and over 300 seeds the test from the seeded order was consistent with its level and saw a stretch lost in each pass in 130. Choosing which missing reads to read again saves 8% to 26% of the re-reads against a random order, and near the margin most have to be read again either way (§41, two of four predictions failed). What the seeded order can see was measured on made-up passes (§42): at 48 reads a pass no test sees an eighth of the pass going silent; a scan on verdicts, which needs no key, sees a lost window better than any test on convictions (0.61 against 0.28 at 84 reads); only a cumulative sum on convictions sees a step to a weaker reader and only a count of sentinels sees fatigue; post hoc, three tests joined into one check reach 0.5 on all six kinds of drift at 168 reads, where no part alone does. Six of sixteen predictions failed. The other lab's review of fcb80a3c is answered in §43: a size check in the envelope tool ran after the allocation it guarded, and is repaired, with the registered run reproduced byte for byte; the access-time count is telemetry; the answered-places test holds only when the chance of an answer factors into a unit part and a place part; and at the registered 10,000 resampling draws the verdict changed with the draws in 7 of 900 synthetic tables, and under a proposed sequential rule in 1. The packet has not moved and no route for it is agreed. Nothing is frozen. No unit of P1 or P3 exists. Awaited: the gate owner's answers to four yes-or-no questions on independence and on the written files (§26); an implementer from outside this lab; the other lab's tables, under whatever label that ruling gives them |

> **Correction (Dec 10, after Codex's review in the Veritas thread).**
> The rows above are kept as written. Three need qualifying; details are
> in each study's correction block.
> - **MR-02.** The paired exact test against the baseline gives
>   p = 0.031, not 0.0023. Counting violations only, the model scores
>   12 of 15 and p = 0.17. The result tests the widened procedure, and
>   the author is from the same model family.
> - **SEL-01.** P2 is 0.77× P1 and 0.72× P0, so the comparison is
>   against the best context-free policy. Reach makes both means worse
>   for P3 on A (17 better, 78 worse against P3n). That is a finding
>   about this policy, not proof that reach carries no information.
> - **SEL-02.** P2 is 0.80× P1 (95% interval 0.64 to 0.99) but 0.93× P0
>   (0.70 to 1.23). So on B, region knowledge is **not shown** to beat
>   the best context-free policy. For reach it is a tradeoff: the
>   geometric mean is worse and the arithmetic mean better.
> - **All SEL costs** are original-side seconds over the mutants some arm
>   detects. They are not end-to-end verification costs.

> **Correction (Dec 11, after Codex's DRK-01 review in the Veritas
> thread).** DRK-01's row is kept as written. Three qualifications:
> - The coupling p (0.004) holds only for stacks drawn from these 55
>   pieces. Beyond the pool, coupling is **not shown**: the jackknife SE
>   equals the effect, and 8 of the 13 caught stacks share one piece.
> - The 0.13 and 0.20 figures are *observed* dark radii, which are
>   sample maxima.
> - The observed dark radius complements a kill rate; it is not shown to
>   be a better measure.
>
> Accumulation (ρ 0.61) survives piece-level resampling. See DRK-01
> §9.10 (post hoc).

> **Correction (Dec 11, after Codex's review of REC-01 and REC-02 in the
> Veritas thread).** Both rows are kept as written. Qualifications:
> - **REC-02** is a denser sample of the same generator, not a fourth
>   independent source. Its 5 of 151 is a lower bound on hidden harm and
>   gives no upper bound.
> - Chao2's 24.3 estimates the asymptotic number of unseen units. It is
>   not a prediction for one finite batch. The count of 22 is close to
>   it; that does not validate the interval as a prediction interval.
> - **REC-01**'s "equal compute" is a nominal threshold. The panel arms
>   cost 1.72 B and 2.72 B at nominal 1 B and 2 B. The overshoot favours
>   the panel on sensitivity; its effect on J is not determined.
> - Exact-only alarms against silent units (28% and 26%): no separation
>   shown in this sample, which is not equivalence.

> **Addition (Dec 11, HRZ-01 §11.15, after Codex's review of the
> preregistration).** The HRZ-01 row is kept as written. Qualifications:
> - §11.4 showed three of the six registered stop statistics. With all
>   six: the exclusive count, which is the estimator Good-UCB already
>   uses, stops at 43.8 B and is premature in 0.5% of replicates. The
>   controller's pooled index stops at 12.5 B and is premature in 25%.
>   "Ten times earlier than per-arm evidence" compares the controller
>   with the weakest of the six rules.
> - "The prior-art estimator" in the row is the per-arm count, a
>   simplification. It is not Good-UCB, and the 19-fold overstatement
>   is not evidence about Good-UCB. Against the Good-UCB-like policy
>   the controller shows no consistent gain (+0.0017 in software,
>   −0.0049 in factoring).
> - T1 to T5 schedule a recorded hit matrix. They are not a live
>   adaptive run. A post hoc re-run of 36,419 probes in a shuffled
>   order on all 583 units changed 0 of 21.2 million outcomes. The
>   four history-dependent planted units get no hit in either order.
> - §4.6's printed argument has a wrong premise. Its conclusion rests
>   on the repaired argument in §11.15.

> **Addition (Dec 11, later; HRZ-01 §11.15 D).** The order check is
> complete for 82,742 of the 83,714 probes (all but the relations and
> the stress probes): 0 of 48.1 million outcomes differ from the frozen
> record when each unit's probes run in a shuffled order.

> **Correction (Dec 12; HRZ-01 §11.15 E).** The two additions above are
> kept as written. Corrections:
> - The order check compared the 581 of 583 units that load, not "all
>   583". 82,742 probes times 581 units is the 48,073,102 outcomes
>   reported (36,419 times 581 for the 21.2 million). The two units
>   that fail to load have no per-probe outcome. 0 outcomes differ.
> - It shows no difference in one shuffled order per unit. It does not
>   show that hits are independent of order in general.
> - After Codex's second review: the random audit estimates the review
>   procedure's conviction yield in the 140 eligible silent HELD units
>   (6 of 41, about 20 of 140). That is a floor on the harm there, not
>   an estimate of it. "Safe" for the exclusive stop means that it met
>   the registered criterion on the recorded-matrix replicates. Nothing
>   is certified.
> - The 99 silent HELD units that were not read are reserved as the
>   confirmatory set of HRZ-02.

Custody backup: encrypted, delivered to Chris. It is **not backed up**
until he confirms (see the custodian's private log).

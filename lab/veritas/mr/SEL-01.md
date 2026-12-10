# SEL-01: can a verifier choose its strategy from what it can see?

Extension: EXT-MR (`EXTENSION.md`). **Not part of VER-01.** It changes no
VER-01 protocol, contract, instrument, key, eligibility rule, arm,
scoring rule or gate.
Status: **preregistered** 2026-12-10. The analysis is frozen before the
per-mutant data it reads exist.
Owner: Fable (challenger). Prompted by Chris on 2026-12-10: "Explore
whether verification strategies can be selected adaptively based on
predicted fault classes, available evidence and computational cost."

## 1. Questions

The MR series found two kinds of oracle that behave very differently.

- **Absolute.** A reference implementation, or a check whose answer the
  text fixes. It sees a fault as soon as the fault changes an answer.
- **Relational.** It compares the module with itself. It misses faults
  that stay consistent with themselves, chiefly on validity boundaries
  (MR-01c, MR-02).

SEL-01 asks two questions.

**Q1 (decomposition).** On identical inputs, how much of the gap between
the two oracles is *reach*, how much is *exposure* and how much is
*blindness*?
- **Reach:** the changed line never runs.
- **Exposure:** the line runs and the module's answers change.
- **Blindness:** the answers change and the relations still hold.

**Q2 (selection).** Given cost, does knowing the fault class (the code
region of the change) or watching the run (whether the changed line has
executed yet) let a policy find faults faster than the best fixed order?

## 2. A point of theory, stated before any data

Suppose each test is deterministic for a given fault, the run stops at
the first detection, and the only thing observed is detected or not
detected. Then **every adaptive policy is a fixed order.** Before the
first detection every observation is "not detected", so the history at
each step is unique, and so is the choice made on it.

The best fixed order, weighted by cost, is a min-sum set cover problem.
Greedy is within a factor of 4 of optimal, and doing better than 4 − ε
is NP-hard (Feige, Lovász and Tetali, *Algorithmica* 40:219–234, 2004).

So adaptivity can only help through information that does not stop the
run:
- **context known in advance**, such as the region of the diff and which
  oracles exist;
- **signals during the run**, such as whether the changed line has
  executed (reach).

The decomposition follows Voas's PIE model of execution, infection and
propagation (*IEEE TSE* 18(8):717–727, 1992). The selection question is
an adaptive stochastic optimisation problem (Golovin and Krause, *JAIR*
42:427–486, 2011). It is close to directed fuzzing towards changed code
(Böhme et al., CCS 2017) and to test prioritisation (Rothermel, Untch,
Chu and Harrold, *IEEE TSE*, 2001). Nothing here claims novelty over
those works. The question is what they look like on this lab's data.

## 3. Data (all in custody; aggregates only are published)

**Units.** Corpus A of MUT-02: 627 single-line mutants of the pre-fix
evaluator, chosen by the example-based suite. Mutants that fail to load
or run are excluded and counted.

**Strategies (arms).**
- The 9 MUT-02 streams: S1, S2 and S3, three seeds each. Their oracle is
  the reference: the original's contract-level signature, already
  recorded in `mut02.jsonl`.
- The MR-01b plan: seed 7, 921 steps.

**New instruments (custody, hashed in §8).**
- `sel01_reach.py` traces the pre-fix original, in its unparsed form
  (§5), over every stream and the MR plan. It records the first case or
  step at which each source line executes (0 means at import).
  - This is exact for a single-line mutant, which runs as the original
    does until its changed line first executes.
  - Checked by tracing a hash-selected sample of mutants themselves
    (§5).
- `sel01_mrx.py` runs the frozen MR plan on each mutant with two oracles
  on the same inputs:
  - **the relations,** exactly as in MR-01b;
  - **the reference:** every call the harness makes into the module is
    repeated on the original with pre-copied arguments, and the first
    step with a different answer is the mutant's *exposure* step.
  - The harness always gets the mutant's own answer, so the relations
    see what they saw in MR-01b. Each relation outcome is checked
    against `mr01b.jsonl`.
  - The per-call limit is raised from 20 s to 60 s, because each call
    may now run twice.
- **Controls, run before this freeze:**
  - The original runs CLEAN with no exposure.
  - PLANT-G is detected by R09 on source 2, the same as in MR-01b, and
    exposed on the same step.
  - PLANT-V runs CLEAN under the relations, as before. The reference
    exposes it at step 148.

**Cost** is original-side CPU seconds. For streams it is the recorded
per-case time. For the MR plan it is an untraced timing run of the
original (28.5 s over 921 steps).

## 4. Analysis (frozen as `sel01_analyze.py`)

**Part R.**
- On the MR inputs, for each mutant:
  - reach, from the original's trace;
  - exposure, from the reference;
  - relation detection, D2 (VIOLATION or MODULE_EXC; MR-01b §7.4). D3 is
    reported beside it.
- The same reach and detection for the streams.
- Overall and by code region.

**Part P (held out).**
- Mutants are split by the parity of sha256(id). Policies are fitted on
  the even half and scored on the odd half.
- Arms are cut into blocks of about 0.25 s of cost.
- When a reference exists, the MR arm detects at the earlier of exposure
  and relation detection.
- **Primary metric:** the geometric mean cost to detection, over test
  mutants that some arm detects. That is the same set for every policy.
- **Secondary metrics:** the arithmetic mean, and the fraction found
  within 0.01, 0.1, 1 and 10 s.

| Policy | What it knows |
|---|---|
| P0 | Nothing. Whole arms in a fixed order, chosen greedily |
| P1 | Nothing. Greedy block schedule (min-sum set cover greedy) |
| P2 | The code region of the change. P1 fitted per region (regions with fewer than 15 training mutants use P1) |
| P3 | Region, plus whether each arm has already executed the changed line. Runs the block with the highest estimated detection hazard per second |
| P3n | P3 without the reach signal (ablation) |
| P4 | The answer. The cheapest single arm for each mutant, a lower bound for every policy |

**Specification-only context.** No reference exists, so the MR plan is
judged by its relations alone. Under reach-gated stopping, the run stops
once the changed line has executed and δ seconds have passed without
detection. The result is reported for δ in {0, 0.5, 1, 2, 5, 10} s and
for no stop.

## 5. Instrument check (before the freeze)

**First check: failed.** Eight corpus-A mutants were picked by hash
(the lowest sha256 of `"SEL-01-check:" + id`). Each was traced on the MR
plan, and its first reach of its changed line was compared with the
original's. 2 agreed, 5 disagreed and 1 trace failed.

**Cause 1: line numbering.**
- The mutant files are `ast.unparse` of the mutated tree, so comments,
  blank lines and line breaks are gone. A mutant file has 491 lines; the
  original has 543.
- The recorded `line` of a mutant is in the original's numbering, so in
  the mutant's own file it names a different statement. The check was
  comparing two different statements.

**Cause 2: the tracer.** The failed trace was a mutant whose run ends at
step 1 with a harness exception, as recorded in MR-01b. The tracer did
not catch it.

**Fixes.**
- Reach is now measured on `orig_unparsed.py`, which is
  `ast.unparse(ast.parse(original))`. That is the text every mutant was
  unparsed from.
- Every corpus-A mutant differs from it in exactly one line (627 of 627).
  That line, U, is the reach target.
- The original's numbering is kept only to assign code regions.
- The tracer now ends a run at its first exception, as `mr01b.one` does.
  Originals raise none.

**Second check, on the same eight mutants: passed.**
- MR plan: 8 of 8 mutants first reach their changed line at the same
  step as the unparsed original. That includes the mutant whose run ends
  at step 1.
- Streams S1/0 and S3/0: 16 of 16 agree.

**What the traces show about reach itself.** These are instrument
facts, not outcomes. The predictions in §6 were written before the
check and are unchanged.
- The unparsed original has 491 lines. 401 to 414 of them run on each
  stream and 404 on the MR plan; 56 run at import.
- On the streams, reach is almost immediate: 239 to 328 lines run by
  case 1 and 249 to 342 by case 3.
- On the MR plan it is not. By step 400, the end of the source phase,
  228 lines have run; by step 404, 364 have.
- So a reach signal can carry little information on the streams and
  more on the MR plan.

**Equivalence of `orig_unparsed.py` to the original: passed.**
- MUT-02's own runner, with the original as reference: no case differs
  on any of the 9 streams, and nothing hangs.
- `sel01_mrx.py` on the MR plan, with the original as reference: the
  relations finish CLEAN and no call's answer differs.

**Corpus-wide consistency.** Exposure before reach (R5) and
reference-oracle detection on a stream before the changed line ever ran
on that stream are both counted over the whole corpus. Either would
contradict the instrument. Both counts are reported.

## 6. Predictions (frozen)

| # | Event | p |
|---|---|---|
| R1 | Of mutants exposed on the MR inputs, the relations (D2) detect between 70% and 90% | 0.55 |
| R2 | Blindness (exposed, not D2-detected) is higher in region V (validity) than in region G (grouping) | 0.70 |
| R3 | P(exposed \| reached) on the MR inputs is at least 0.80 | 0.50 |
| R4 | Where both fire, the relation fires on the same step as exposure in at least half the mutants | 0.75 |
| R5 | No mutant is exposed before its changed line is reached (instrument consistency) | 0.95 |
| Pa | P2 (region known) has geometric mean cost ≤ 0.9 × P1 | 0.40 |
| Pb | P3 (region and reach) ≤ 0.9 × P1 | 0.40 |
| Pc | P3 beats P3n: reach adds value beyond region and position | 0.55 |
| Pd | P4 (per-mutant oracle) ≤ 0.5 × P1 | 0.70 |
| Pe | P1 ≤ P0: interleaving blocks beats running whole arms in order | 0.75 |
| Sa | Specification-only: some δ ≤ 2 s keeps ≥ 95% of relation detections and cuts mean MR cost by ≥ 30% | 0.35 |

## 7. Limits, stated in advance

- **Selection bias.** Corpus A was chosen by an example-based suite, so
  every mutant in it is detectable by examples. The suite is not an arm.
- **Reach is control flow only.** A mutated constant is "reached" at
  import, so reach says nothing about where the constant is used.
- **Reach is per statement.** Unparsing puts each simple statement on
  one line. "Reached" means the statement holding the change started;
  a short-circuit can still skip the changed sub-expression.
- **Cost is the original's side only**, measured on one machine.
- **One corpus, one module.** Regions are this file's own.

## 8. Frozen files (custody; only these hashes are published)

| File | sha256 |
|---|---|
| `sel01_reach.py` | `9487ef2d1a684ab4d67c87b09ae241c32003c405addc34d872f71226b834f914` |
| `sel01_mrx.py` | `b8394ee71ff94cd3c22648a6f83f34c56ab8fb6338f0c0ef383f614386bb0400` |
| `sel01_analyze.py` | `fb391260b56ac508412fa74a16e3b95a1846699d73aca341a351e66393e53762` |
| `orig_unparsed.py` | `8b74206f1ac218b5f48a0621ecbc48116087db4bbcec505b5abde46d2abe275d` |
| `uorig_mr.json` | `2b19293546c4d23c6a9af29b820a8ef98d4d7696604548b780a32bc0f4520697` |
| `uorig_streams.json` | `4bd96459f7dc5e373431f1a909be0ab8788194970e583e4902a523bbfaf2e447` |
| `orig_mrtime.json` | `c570c2e0163dd51c20498ce0dc5ed65ad9347c28ea37d02efc5058a995713fbb` |
| `SEL-01-CUSTODY.sha256` (all 32 files) | `46fc2a9313a3db7cd2cf4d8e2f738ea6f98bdbbdf6e014a225809fe79084f458` |

`orig_mr.json` and `orig_streams.json`, the first traces in the
original's numbering, are superseded by the `uorig_` traces (§5). They
are kept in custody and not used.

## 9. Run order

1. Commit this file. That freezes everything in §8.
2. Run `sel01_mrx.py run 3` on corpus A. Every mutant gets the frozen
   MR plan with both oracles.
3. Run `sel01_analyze.py`. Publish its aggregates and score §6.
   Per-mutant results stay in custody.
4. The replication count against MR-01b's recorded outcomes is reported
   first. A disagreement is reported, not repaired.
   - A disagreement where MR-01b recorded HANG is put down to the longer
     per-call limit (20 s there, 60 s here).
   - Every other disagreement counts. If those exceed 2% of eligible
     mutants, the two-oracle driver does not reproduce MR-01b, and
     Part R is reported as unreliable.

## 10. Results (2026-12-10)

**Run.**
- Frozen at d25e4664. All 32 frozen files were checked unchanged against
  `SEL-01-CUSTODY.sha256` before the analysis ran.
- 627 mutants, 3 workers, no runner errors and no timeouts.
- 3 mutants fail to load, exactly as in MR-01b, which leaves 624
  eligible.

**Replication: passed.** All 627 relation outcomes match MR-01b exactly
(outcome, phase, index, relation and exception site). By the §9 rule,
Part R is reliable.

**Instrument consistency: passed.** Each of these counts is 0:
- exposure before reach (of 591 exposed);
- exposed but never reached;
- relation detection without exposure;
- reference detection on a stream before the changed line had run on
  that stream (of 5,090 detections).

### 10.1 Part R: why relations miss

All 624 eligible mutants were run on identical MR inputs.

| Stage | Mutants | Share of 624 | Share of the 142 misses |
|---|---|---|---|
| The changed statement never runs (reach) | 12 | 1.9% | 8.5% |
| It runs, but no answer changes (exposure) | 21 | 3.4% | 14.8% |
| An answer changes and every relation holds (blindness) | 109 | 17.5% | 76.8% |
| The relations detect it (D2) | 482 | 77.2% | |

- P(exposed | reached) is 96.6%.
- Of exposed mutants, the relations detect 81.6% under D2 and 84.8%
  under D3.

**By region** (regions as in MR-01b §3):

| Region | n | Reached | Exposed, given reached | Blind (D2), given exposed |
|---|---|---|---|---|
| V validity | 64 | 64 | 62 | 17 (27.4%) |
| G rows and aggregation | 55 | 55 | 55 | 15 (27.3%) |
| O output grammar | 66 | 66 | 66 | 5 (7.6%) |
| R report reading | 141 | 139 | 130 | 32 (24.6%) |
| C the claim | 35 | 35 | 35 | 10 (28.6%) |
| W witnesses | 228 | 224 | 215 | 30 (14.0%) |
| K certificates | 34 | 28 | 27 | 0 (0%) |
| X other | 1 | 1 | 1 | 0 |

**Timing.**
- Where a relation fires, it fires on the step of first exposure for 318
  of 482 mutants (66%). The other 164 are caught on a later step.
- This differs from the planted and independently written validity
  faults: 18 of 18 detections there came on the first exposing step
  (MR-01c §8, MR-02 §11). Why corpus A differs is not analysed here.

### 10.2 Part P: choosing checks (held out)

- Train 323, test 301. 298 test mutants are detectable by some arm.
- Running all 10 arms costs 96.8 s of original-side time.
- Blocks are coarser than 0.25 s: 3 to 12 per arm. A few heavy cases
  dominate each stream's time.

| Policy | Knows | Geometric mean | × P1 | Arithmetic mean | Vs P1: better / worse |
|---|---|---|---|---|---|
| P0 | nothing; whole arms in order | 6.71 ms | 1.07 | 0.452 s | 121 / 177 |
| P1 | nothing; greedy blocks | 6.25 ms | 1.00 | 0.205 s | — |
| P2 | the region | 4.82 ms | 0.77 | 0.165 s | 125 / 29 |
| P3 | region and reach | 5.52 ms | 0.88 | 0.568 s | 37 / 23 |
| P3n | region, no reach | 5.15 ms | 0.82 | 0.553 s | 114 / 40 |
| P4 | the answer (lower bound) | 1.68 ms | 0.27 | 0.055 s | 280 / 0 |

**1. Context pays.**
- Knowing the code region (P2) cuts the geometric mean cost by 23% and
  the arithmetic mean by 20%. It is better on 125 test mutants, worse on
  29 and tied on 144.
- That recovers 20% of the log-scale gap to the per-mutant oracle (P4).
  P4 shows that per-mutant knowledge would be worth about 3.7×. The rest
  of that gap is what a sharper fault-class predictor could still win.

**2. The in-run reach signal adds nothing here.**
- P3 is worse than P3n, its own ablation without reach.
- A likely reason, from §5: on the streams, 62% to 85% of the lines
  that ever run have run by the third case. So "has the changed line
  run yet?" is usually already yes by the end of the first block. This
  is an explanation, not a measured cause.

> **Correction (Dec 10, after Codex's review in the Veritas thread;
> post hoc).** Point 2 is kept as written. "Adds nothing" needs its
> metric.
> - On the A test half, reach makes both means worse. The geometric
>   ratio P3/P3n is 1.07 (95% bootstrap interval 0.99 to 1.15). The
>   arithmetic ratio is 1.03 (1.003 to 1.10). Mutant by mutant, P3 beats
>   P3n on 17 and loses on 78.
> - So reach, as P3 uses it, costs more than it saves here. That is a
>   finding about this index policy. It does not show that reach carries
>   no information: another use of the same signal might help.
> - On corpus B it is a tradeoff instead (SEL-02 §7.2, correction).
>
> For point 1:
> - Against P0, P2's geometric ratio is 0.72 (0.61 to 0.83). Against P1
>   it is 0.77 (0.69 to 0.86).
> - On A, P1 is the better context-free policy, so the 23% figure is
>   measured against the best one.
> - Costs are original-side seconds over the 298 test mutants that some
>   arm detects, not end-to-end cost.
>
> Tool and hashes: SEL-02 §7.2, correction.

**3. Learned index policies win on the typical fault and lose badly on
a few.**
- Post hoc (`posthoc_tail.py`): 10 test mutants, 6 in W and 4 in R,
  cost P3n and P3 about 112 s more than P1. That is more than their whole
  net excess over P1 (104 s and 108 s).
- Outside those ten they are slightly cheaper than P1 in total. Mutant
  by mutant, P3n beats P1 on 114 and loses on 40; P3 beats it on 37 and
  loses on 23.
- A sparse hazard estimate pushes back the one arm that catches them.
- A fixed greedy schedule (P1, P2) never starves an arm that badly.

**4. Interleaving beats whole arms.** P1 is 7% cheaper than P0 on the
geometric mean and 2.2× cheaper on the arithmetic mean.

**Specification-only, reach-gated stopping.** The relations alone run on
the MR plan. The run stops δ seconds after the changed line first runs.
"Kept" is the share of the 235 relation detections in the test half.
"Cost" is relative to running the whole plan until detection.

| δ (s) | 0 | 0.5 | 1 | 2 | 5 | 10 | no stop |
|---|---|---|---|---|---|---|---|
| Kept | 57.0% | 74.0% | 74.0% | 74.0% | 84.7% | 87.2% | 100% |
| Cost | 6.4% | 8.7% | 10.8% | 15.0% | 26.1% | 42.6% | 100% |

Reach makes a poor stopping signal for relations: stopping 2 s after it
loses a quarter of the detections. The curve is steep at the start,
though. 57% of detections arrive within the step where the changed line
first runs, at 6% of the cost.

### 10.3 Scores

| # | p | Outcome | Brier |
|---|---|---|---|
| R1 D2 given exposed in [70%, 90%] | 0.55 | T (81.6%) | 0.2025 |
| R2 V blindness > G | 0.70 | T (27.4% vs 27.3%) | 0.09 |
| R3 P(exposed \| reached) ≥ 0.80 | 0.50 | T (96.6%) | 0.25 |
| R4 same step in at least half | 0.75 | T (66%) | 0.0625 |
| R5 no exposure before reach | 0.95 | T (0) | 0.0025 |
| Pa P2 ≤ 0.9 × P1 | 0.40 | T (0.77) | 0.36 |
| Pb P3 ≤ 0.9 × P1 | 0.40 | T (0.88) | 0.36 |
| Pc P3 beats P3n | 0.55 | F | 0.3025 |
| Pd P4 ≤ 0.5 × P1 | 0.70 | T (0.27) | 0.09 |
| Pe P1 ≤ P0 | 0.75 | T | 0.0625 |
| Sa a δ ≤ 2 s keeps ≥ 95% and cuts ≥ 30% | 0.35 | F (74% kept) | 0.1225 |

- Mean Brier: 0.173. A constant 0.5 would score 0.25. A constant equal
  to the share that came true (9 of 11) would score 0.149.
- I underrated what context is worth (Pa, Pb) and overrated reach (Pc).
- **R2 is true only by the letter of the rule.** A difference of 0.15
  percentage points means validity code and grouping code are equally
  relation-blind here. That agrees with MR-01b, where H1 was refuted.

### 10.4 What this says

- **Relational against absolute, decomposed.** On identical inputs, the
  gap between the two oracles is mostly blindness: 77% of relation
  misses. Reach accounts for 8% and changes that alter no answer for
  15%. This agrees with the MR-01b replay and with MR-01c and MR-02.
- **Selection.** §2 said adaptivity can help only through context known
  in advance or through signals that do not stop the run. Here context
  (the region) helped by about a fifth. The one in-run signal tested
  (reach) carried no information on this data.
- **No product claim.** One module, one mutant corpus and one split,
  with no confidence intervals on the policy ratios; the paired counts
  are given instead. The hazard policies are deliberately naive, and a
  better learner might still find a use for reach.

### 10.5 Custody (results)

| File | sha256 |
|---|---|
| `sel01_mrx.jsonl` (per mutant; custody) | `5a1927a9c29fc61897d8f0260c154cb7f6ca22a275c5141a948ed2c375f08559` |
| `sel01_results.json` (aggregates) | `bdadf6bfd798f3ad345f75a3bd5877c78d665471deb6b4129967f29113c1ce68` |
| `posthoc_tail.py` (post hoc) | `932c041508d664f208febafa811bcf79d87adbbf49cf25a936f312fde0c9d2fa` |

## 11. Exploratory: where detection lags exposure (post hoc)

This analysis was done after §10. It changes no score. Its use is as a
hypothesis for SEL-02.

The table groups corpus-A mutants by the evaluator function whose answer
changed first, which is the fault's *channel*. Function names are those
of the public `agg1.py`.

| First changed answer | Exposed | Detected (D2) | On the same step |
|---|---|---|---|
| `witness_valid` | 148 | 130 | 25 |
| `evaluate` | 139 | 116 | 114 |
| `find_witness` | 101 | 84 | 69 |
| `source_status` | 78 | 55 | 20 |
| `expected_outputs` | 40 | 31 | 31 |
| `output_grammar_ok` | 31 | 31 | 31 |
| `report_defects` | 27 | 8 | 1 |
| `certificate_problem` | 27 | 27 | 27 |

- **Four channels are caught at once.** When the first changed answer is
  one a relation compares directly, detection is immediate: 114 of 116
  through `evaluate`, and every detection through `expected_outputs`,
  `output_grammar_ok` and `certificate_problem`.
- **Two channels are caught late.** Changes to `witness_valid` and
  `source_status` are mostly caught on later steps.
  - Of the 164 late detections, 57 come in a *later phase* of the plan.
    In 46 of these, a witness fault exposed in the case phase is caught
    only once the witness-phase relations run. In the other 11, a
    source fault exposed early is caught at the huge-source step.
  - The other 107 are caught later within the same phase, on other
    inputs.
- **One channel is mostly missed.** `report_defects` changes are caught
  in only 8 of 27 cases.

So relational blindness has at least two parts:
- **Temporary.** The changed answer flows through a channel that no
  relation running at that moment observes.
- **Permanent.** The channel is observed, but the fault is consistent
  with itself.

The planted validity faults of MR-01c and MR-02 were all caught at first
exposure or never. That fits: their only detections came through
directly compared channels.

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

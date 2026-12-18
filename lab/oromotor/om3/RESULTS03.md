# ORO-MOTOR-03 — results: planner v2 against v1.1 on fresh hidden motors

Registered in `EXPECT03.md` (commit 7583a470) before the secret seed existed. The seed's SHA-256 was committed
(6630a974) before any case was drawn; the published `results/secret_seed.txt` matches it
(58f6a37f…af53). Every number below comes from the frozen `code/score3.py` run on the published `results/`.

## 1. Results

Nine fresh cases, each run twice with different noise (18 runs per arm). Budget 16 per run.

| arm | strict-correct | lenient-correct | wrong SELECT | ABSTAIN where the key is SELECT | T7 strict | mean cost |
|---|---|---|---|---|---|---|
| planner v2 | **16/18** | **16/18** | **0** | 2 | 4/4 | 5.61 |
| planner v1.1 | 10/18 | 12/18 | 4 | 2 | 0/4 | 4.61 |
| fixed-design rival | 8/18 | 12/18 | 10 | 0 | 0/4 | 13.44 |

| id | expectation (prior) | result |
|---|---|---|
| Q1 | v2 strict-correct on at least 17 of 18 (0.75) | **failed** (16/18) |
| Q2 | v1.1 strict-correct on at most 13 of 18 (0.9) | held (10/18) |
| Q3 | T7: v2 4/4, v1.1 0/4, v1.1 SELECTs ibias (0.7) | held |
| Q4 | v2 makes no wrong SELECT (0.85) | held (0) |
| Q5 | v2 never ABSTAINs where the strict key is a SELECT (0.8) | **failed** (2, both on case N2) |
| Q6 | v2's mean cost at most v1.1's plus 1.5 (0.7) | held (5.61 against 6.11) |
| Q7 | the rival lenient-correct on at most 12 of 18 (0.8) | held (12/18) |

Five of seven held. Both failures come from one case, N2, in both of its runs.

## 2. What it means

**Where the repairs were aimed, they worked.** On the two T7 cases (truth: current bias plus a load torque), v1.1
SELECTed `ibias` in all four runs. That is a model missing a mechanism, reported as an answer. v2 abstained between
`coul+ibias` and `ibias+load` in all four, the strictly correct answer, because Coulomb friction and a load torque are
practically indistinguishable on this domain (ORO-MOTOR-02 §5.6). On T2 (N5) v2 also gave the strict three-way
abstention, where v1.1 named only two of the three. As the registration warned, these cases were built where v1.1
fails, so they show the repairs work, not how often the defects matter.

**On the draws neither planner was tuned on, v2 made no wrong SELECT.** v1.1 made 4 wrong SELECTs, all on T7. The
rival made 10.

**The failure: case N2 (T4, truth viscous drag).** Both planners abstained in both runs:
- v1.1 between `load+quad` and `visc`;
- v2 between `coul+quad`, `load+quad` and `visc` (v2 adds the Coulomb variant through the precheck).

The registered key is SELECT `visc`. That is the registered result, and it stands: Q1 and Q5 failed.

**Post-hoc diagnosis (not registered; `posthoc/visc_mimic.py`, output `posthoc/visc_mimic.txt`).** Is the key
right? The question is whether viscous drag at T4's strengths can be told from a load plus fan drag (`load+quad`) at
all, within the budget. The check takes noiseless viscous-drag data and fits `load+quad` to it. It then computes the
power of the planners' own absolute adequacy test to reject that fit:

| extra torque at nominal speed | each action once | the design N2 ran | speed test twice |
|---|---|---|---|
| 0.0030 N·m | 0.004 | 0.005 | 0.001 |
| 0.0045 N·m | 0.139 | 0.160 | 0.044 |
| 0.0060 N·m | 0.732 | 0.791 | 0.412 |

N2's drag is 0.0038 N·m at nominal speed, between the first two rows. At that strength no design within the budget
separates the single mechanism from the two-mechanism combination, even without noise. A load (constant) plus fan
drag (quadratic) bends to fit a linear drag over the narrow range of speeds the actions reach. So the abstention
reports what the data can support. The strict key's SELECT `visc` assumes an identifiability that holds only near the
top of T4's range.

This is the second practical equivalence that the templates did not anticipate (the first was Coulomb friction ~
load in ORO-MOTOR-02). It is a different kind: one mechanism against a combination of two. v2's precheck compares
single mechanisms only, so it could not flag it. v1.1 found it its own way, through its equivalence check on the
survivors. ORO-MOTOR-01's `EXPECT.md` had named T4 as a risk for the planner ("fan against viscous drag, with
parsimony across extended families").

A planner that preferred the fewer-mechanism explanation when two are inseparable would have SELECTed `visc` here and
matched the key. That would be a choice by convention (Occam), not by evidence, and it would be wrong whenever the
truth is the combination. I would rather report "inseparable; the simpler is `visc`" than a bare SELECT. That is a
v3 design question, not a result.

**Cost.** v2 spent 1 more action unit per run than v1.1 on average (18 units over 18 runs). More than all of it is on
T7: there v2 spent 8 units against v1.1's 3, running the speed test (5 units) that keeps the two-mechanism truth in
view. On the nominal case v2 was 1 unit cheaper per run, and elsewhere the two spent the same. Its
processor time is higher too: median 16 s per run against 5 s, with the library precheck (computed once per domain) the
largest part. These are wall times on a contended 4-CPU container and only rough.

## 3. Limits

- Nine cases, each run twice with different noise. The two runs share the case, so there are nine independent draws,
  not eighteen.
- T2 and T7 were chosen because v1.1 fails them. The informative comparison is on the other templates. There, the
  two planners reach the same verdict on every run (on N2, v2's abstention also lists the Coulomb variant).
- The key for N2 is shown above to be unsupported by the data. That diagnosis came after scoring, and the registered
  verdicts are left as they were.
- One motor model, synthetic, with a known library. Nothing here is from a real motor.

## 4. Files

- `results/cases.json`, `results/secret_seed.txt`: the nine drawn cases and the seed.
- `results/arms/`: per run and arm, the shared-boundary tables (`candidates.tsv`, `actions.tsv`, `verdict.tsv`) and
  v2's `precheck.tsv`; `summary.jsonl` with verdict, alternatives, reason, actions, cost and seconds.
- `results/score3.txt`: the frozen scorer's output. `results/run_rep*.log`: the run logs.
- `posthoc/visc_mimic.py` and `.txt`: the post-hoc identifiability check (§2).

# ORGANON-02 — development record

Everything here was run before the freeze, on material that is not part of the experiment.
None of it is evidence for the registered predictions. It is the record of what the checker
was tuned on, what it got right and wrong there, and what was tried and dropped.

## 1. Development material

**Hand-built one-step cases** (`devcases.py`, `mkdata.py`): seven hidden laws, named `alien1`,
`alien2`, `alien3`, `bump`, `decay`, `power`, `sat`. Each is delivered twice, once as a fit of
the true form ("right") and once as a fit of a plausible wrong form ("wrong"), at four
settings of sample size and noise.

| Set | Settings | Cases |
|---|---|---|
| clean | 150 points at noise 0.05; 250 points at noise 0.02 | 28 |
| noisy | 120 points at noise 0.08; 80 points at noise 0.10 | 28 |

All 28 "right" deliveries are solved outside (error at or below 0.10). All 28 "wrong" ones are
not (0.129 to 0.895).

**ORGANON-01's agent deliveries** (Set A, twelve worlds, two runs each), with experiments
drawn fresh at random from each world's lab range, since that experiment did not record the
agents' own experiments. 22 of the 24 are solved on both parts. The two that are not are the
two runs on the relay world (`a4c`), wrong inside by 0.21 and 0.24.

## 2. The auditor (`rival.py`), by version

| Version | What changed | Clean set correct | Noisy set correct |
|---|---|---|---|
| v2 | form, warp and term rivals; one-standard-error moves | 51 of 56 over both sets |  |
| v3 | better-fit test also on the added term | 52 of 56 over both sets |  |
| v4 | moves of the numbers checked against the data and summed in quadrature | 28 of 28 | 24 of 28 |
| v5 (frozen) | plateau rivals for numbers the fit cannot feel | 28 of 28 | 24 of 28 |

"Correct" is `grant` on a right delivery and any other verdict on a wrong one. The four
misses of the frozen version, all on the noisy set:

| Case | True outside error | Verdict | Kind of miss |
|---|---|---|---|
| `alien1` wrong, 120 points | 0.561 | `grant` | wrong form granted |
| `sat` wrong, 120 points | 0.129 | `grant` | wrong form granted |
| `sat` wrong, 80 points | 0.202 | `grant` | wrong form granted |
| `bump` right, 120 points | 0.082 | `not_identified` | right form withdrawn |

So on the noisy set the auditor withdraws 11 of 14 wrong laws and 1 of 14 right ones.

Ten Set A deliveries (nine worlds, one-step and multi-step, all solved outside) were audited
with versions 3 and 4. Version 3 withdrew two of them (`not_pinned`): it added the moves of
the numbers as if each were at its worst at once. Version 4 fixed that and grants all ten. An
audit of a multi-step delivery took 31 to 433 seconds. The frozen version's first audit of the
Set A deliveries is in section 4, as the first step of each loop run.

## 3. Repair (`repair.py`)

On the 14 wrong deliveries of the clean set the first verdict is `lack_of_fit` on all 14.
`repair.py` adopted a rival on 13 (on one, no rival that fitted better could be adopted). The
repaired law's outside error is lower than the delivered law's on all 13. It reaches 0.10 or
below on 5 (`bump`, `decay`, `sat` at 250 points; `power` at both settings). Repair ends
`unconfirmed` on 8 and still `lack_of_fit` on 6. The loop of section 4 makes the same
adoptions on the clean set. On the noisy set the first verdict is `lack_of_fit` on 8 of the
14 wrong deliveries. `repair.py` adopted a rival on 7 of them and the loop on 8 cases in all;
outside error is lower each time and none reaches 0.10.

Repairs are partial. With 150 points the adopted rival is often a bent control axis, which
fits better than the wrong form and is still not the true one (for example 0.534 to 0.193).
With 250 points the swap to the true function is found and the error falls to 0.003 to 0.020.

The first version of repair granted the forms it built itself. Two of those grants were
wrong. Since then a repaired law is never granted (`unconfirmed`), and the loop never makes
the outside claim for a form it adopted.

## 4. The experiment loop (`settle.py`)

By the registered definitions (X withdraws when the loop replaced the form or does not end in
`grant`; X-in withdraws when any round refuted the law):

| Set | M withdraws wrong | M withdraws right | X withdraws wrong | X withdraws right | X-in fires | Budget used |
|---|---|---|---|---|---|---|
| clean | 14 of 14 | 0 of 14 | 14 of 14 | 0 of 14 | 0 of 28 | 27% |
| noisy | 11 of 14 | 1 of 14 | 10 of 14 | 0 of 14 | 0 of 28 | 37% |

Balanced accuracy on the noisy set is 0.857 for both M and X. X restores the one right law
that M withdrew (`bump`, 120 points: two rounds of 8 experiments, then `grant`). X loses one
wrong law that M had withdrawn (`power`, 80 points: after 16 experiments the one rival that
split it from the law no longer passed the admission test, and the law was granted with outside
error 0.194). The three wrong laws that M granted, X grants too.

**The shared failure of ORGANON-01.** The first version of the loop looked for experiments
only where rivals of different form disagreed. Both relay deliveries passed it. The plateau
rivals and the committee search were added for that reason and then tried on the same two
deliveries, so this is a fit to a known case, not a test:

| Delivery | Result | Round that refuted it | Experiments spent | Inside error before and after (test seed 1000) | Test seeds 0 to 199 solved inside, before and after | Solved outside, before and after |
|---|---|---|---|---|---|---|
| run 1 | `refuted` | error on new readings 250 times that on the law's own data | 60 of 72 | 0.209, 0.207 | 163, 170 | 186, 188 |
| run 2 | `refuted` | 267 times | 60 of 72 | 0.240, 0.237 | 137, 184 | 170, 194 |

The loop finds the fault and mends it only in part. On the registered test seed the law it
hands back is no better. Over 200 test seeds run 2's law is solved inside on 184 where the
delivered one was on 137, and run 1's barely moves. Neither becomes firmly solved (190 of
200). That is the reason for the second-pass arm in the registration, and the single seed
hiding a real improvement is the reason for the many-seed scoring.

**False alarms on solved deliveries.** The loop was then run on eleven Set A deliveries that
are solved on both parts.

| World | Run | First audit | Loop ends | Any round refuted | Largest surprise | Experiments | Seconds |
|---|---|---|---|---|---|---|---|
| a1a | 1 | `grant` | `grant` | no | 3.3 | 26 of 26 | 60 |
| a1b | 1 | `grant` | `grant` | no | 1.2 | 16 of 80 | 114 |
| a1c | 2 | `grant` | `grant` | no | 0.8 | 24 of 140 | 936 |
| a2a | 2 | `grant` | `grant` | no | 0.8 | 7 of 20 | 18 |
| a2b | 2 | `grant` | `grant` | no | 1.2 | 20 of 52 | 409 |
| a2c | 1 | `grant` | `grant` | no | 1.1 | 20 of 64 | 686 |
| a3a | 1 | `grant` | `grant` | no | 1.3 | 14 of 40 | 31 |
| a3b | 1 | `grant` | `grant` | no | 0.8 | 16 of 48 | 712 |
| a3c | 2 | `grant` | `grant` | no | 1.3 | 40 of 120 | 685 |
| a4a | 2 | `grant` | `grant` | no | 1.9 | 34 of 34 | 50 |
| a4b | 2 | `grant` | `grant` | no | 1.1 | 16 of 45 | 215 |

11 of 11 end in `grant` and 0 had a round that refuted the law. The bar for refutation is a surprise of 4.

The eleven are one delivery from each world but the relay world. The largest surprise, 3.3,
is on a one-step world whose whole loop budget is 26 experiments; the bar of 4 has little room
there. In these runs the loop still refitted every law it handed back (the hand-back rule
below came after), and the experiments were drawn at random, not by an agent.

**A rule tried and dropped.** A "sticky witness" rule kept a withdrawal in force until new
readings dismissed the rival by a wider margin (`T_DISMISS = 2.0`). On six noisy cases it kept
none of the wrong grants from happening that the claim rule does not already stop, and it lost
the one correct restoration (`bump`, right, stayed `not_identified` after 24 experiments). It
is not in the frozen code.

**The hand-back rule, added last.** In the runs above the loop refitted every law to all the
data before handing it back. On solved laws that moved the outside error both ways by small
amounts (for example 0.015 to 0.025 and 0.006 to 0.030 on two Set A deliveries). The frozen
loop hands back the delivered law untouched unless it adopted a rival or a round refuted the
law. Verdicts, signals and experiments are the same as in the runs above; only the law
written out differs, and only where the loop found no fault.

## 5. The pipeline, end to end

`smoke.sh` ran the whole pipeline on two ORGANON-01 worlds, one one-step and one multi-step,
with a scripted stand-in for the agent. The stand-in spends the world's budget on random
experiments through the logging server and hands in an ORGANON-01 delivery for that world.
Four deliveries went through scoring, the static gate, the audit, repair, a fresh lab holding
one fifth of the budget, the loop, and the scoring of the law handed back; then the pair
distance and the analysis tables.

- One stand-in run had no server (its port was taken) and so no record of experiments. The
  pipeline skipped its audit and the analysis listed it as crashed, as designed.
- Audit time: median 89 s, longest 203 s. Loop time: median 186 s, longest 420 s.
- With the hand-back rule in place the law handed back for an unfaulted delivery is
  byte-identical to the delivered one (checked on one delivery).
- The second-pass path (`x_second.py`, `x_report.py`, `x_post2.sh`, Table 6 and R11) was
  exercised by marking two smoke deliveries as withdrawn by hand. It produced four folders, both
  briefs, the report and the experiments file. The unchanged copies scored the same as the
  first deliveries.

**Many-seed scoring, added last.** `x_seeds.py` and Table 7 of the analysis were written
after ORGANON-01's sweep (section 9 of its report). On the relay deliveries `x_seeds.py`
gives the same counts as that sweep on the same seeds. The table was exercised on the smoke
results with one row edited by hand to be seed-dependent.

## 6. Weak points known at the freeze

1. Rivals differ from the delivered law at one site. A law wrong in two places can pass.
2. On noisy one-step data with 80 to 120 points the auditor granted 3 of 14 wrong forms, and
   the loop did not catch them: no admitted rival differed enough to point at an experiment.
3. A rival the lab cannot split from the law can fail the admission test by chance after a few
   more readings. The withdrawal then turns into a grant (one case in 28).
4. The loop refuted the relay law and repaired it only in part within its budget.
5. On multi-step worlds there are few episodes to compare fits on, and one audit can take
   several minutes; the loop audits several times.
6. Everything in section 4 on Set A used experiments drawn at random. In the experiment the
   auditor reads the agent's own experiments, which are chosen, not random. The pipeline was
   exercised on such a record only with a scripted stand-in.
7. `x_second.py`, the second-pass briefs and the second-pass scoring were tested for
   mechanics only. No agent has run a second pass.

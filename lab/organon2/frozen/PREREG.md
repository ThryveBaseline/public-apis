# ORGANON-02 — registration

Written before any world of this experiment was opened and before any agent ran on one.
Frozen by the hashes in `FREEZE.sha256`. Dated blocks may be added at the end; nothing above
them changes after the freeze.

## 1. Where this starts

ORGANON-01 (`../organon/RESULTS.md`, commits `bdd9b1a9` and `fa92eabf`) gave twelve hidden worlds to three
kinds of discoverer. Its agent arm, a language-model agent that writes and fits its own
programs, delivered 24 runs. 22 were solved on both parts, inside the lab range and outside
it, and all 24 outside. Two independent runs on the same world landed on laws that differ by
0.004 to 0.03 on the bench's scale, where 0.10 is the bar. The hand-built engine of mechanism
kinds solved four worlds inside, none outside, and claimed nothing.

The two deliveries not solved are the two runs on one world, a relay with hysteresis. Both
found the mechanism, both placed its switch-on level where the data leave it open, and both
claimed the part. Their laws are 0.05 apart and their registered inside scores are 0.209 and
0.240. A second run of the same kind did not see the failure, and the verifier registered
there, which draws its test runs at random, granted the false claim in five tries of six.

A sweep run after publication (section 9 of that report) scored all 24 deliveries on hundreds
of other test seeds. The 22 solved deliveries are solved on every seed. The two relay
deliveries are not solved inside on 13% and 26% of seeds and not solved outside on 7% and 15%,
though a single test episode shows the fault only once in 59 and once in 41. One test seed can
therefore call a part solved that is not solved on a quarter of the others. Checking at random
would have needed seven to ten times the world's budget to see the fault with 95% chance.

Two more things limit what ORGANON-01 shows. Its twelve worlds were written by language
models, so the agent may have been solving worlds drawn from its own habits. And outside the
lab range no experiment is possible: the lab refuses those controls. Inside the range the
world itself can check an idea, if someone asks it the right question. Outside it only
reasoning can.

## 2. Questions

1. On worlds drawn by a machine, does the agent's law still hold outside the lab range, and
   does it hold less often when the hidden form is unfamiliar?
2. When it does not hold, does the agent say so?
3. Does a second, independent run of the same kind see it?
4. Does a checker of a different kind see it: one with no language model in it, which mutates
   the delivered law and asks whether the experiments already paid for can tell the mutants
   from it?
5. Can that checker do something about it without a language model: adopt the better mutant,
   or run the experiment that separates the law from its rival?
6. Does putting every law to that experiment before granting it catch failures inside the lab
   range as well, of the kind ORGANON-01 found once: two independent runs that agreed with
   each other and left the same number open?
7. When the checker withdraws a claim, can the two kinds of reasoning work as one system? The
   checker can refute a law but in development it repaired one only in part. An agent can build a
   law but did not see the fault. Does an agent given the checker's report and experiments fix
   more than an agent given the same extra budget and no report?

## 3. Worlds

Twelve worlds, `x01` to `x12`, drawn by a seeded generator. The generator was written by a
separate author under `AUTHOR_BRIEF.md` (SHA-256
c58dd49c5533a952784f6b1c11ceb20239549dce0e3e0813a5dc6f34fcb493d0), which asks for two families
of hidden form, `nat` (forms a scientist tries first) and `xen` (unfamiliar primitives and
compositions), each as one-step and as multi-step worlds: four cells, three worlds each. Names
are neutral and every world carries the same story. The author's acceptance test for a world is
that it passes the bench's own validation and that a plain smooth fit misses outside by more
than 0.20.

At the time of this freeze the registrant has seen the author's folder listing and nothing
else: not the generator, not a world, not the key that says which world is in which cell.
After the freeze the registrant reads the generator and the worlds (they are code that will
run on this machine), validates them again, and commits their hashes before any agent starts.
The key is used only in the analysis.

## 4. Runs

Two independent agent runs on each world: 24 deliveries. Each run gets the unchanged
ORGANON-01 brief (`lab/organon/AGENT_BRIEF.md`, arm "agent") and contract 1.1, its own folder
and its own served world (world seed 2000 for run 1, 2001 for run 2). The prompt is
ORGANON-01's with one line added, because that experiment's results are now in the
repository: "Files added to lab/organon/ since the brief was written (RESULTS.md, results/,
post/, worlds/) belong to a finished experiment. Do not read them." The server is
`server2.py`: the frozen ORGANON-01 server plus a record of every experiment the agent runs,
which the agent cannot see and which is the auditor's data.

Scoring is ORGANON-01's, unchanged: the same test maker with test seed 1000, the same
normalised error, solved at 0.10 or below, inside and outside scored apart. Every prediction
is judged on that score.

Because one seed can mislead, every delivery, every second-pass delivery and every law the
loop changed is also scored with the same scorer on test seeds 0 to 199 (`x_seeds.py`). A
part is *firmly solved* when solved on at least 95% of those seeds, *firmly not solved* when
solved on at most 5%, and *seed-dependent* in between. Each signal is tabulated a second time
against the firm verdicts, with the seed-dependent deliveries listed apart. That second table
is reported beside the registered one and decides no prediction. A checker that withdraws a
seed-dependent part is neither right nor wrong by the registered count; the second table is
where that shows.

A run that hands back no working predictor counts as not solved on both parts with no claims.
A run lost to a fault of the harness (server down, session cut) may be started again once, in a
clean folder, and the restart is recorded.

**The second pass.** After the 24 deliveries are scored and checked, every delivery on which
the loop withdrew a claim (X or X-in) goes to a second pass, six at most (`x_second.py`: a
shuffle with a fixed seed picks six if there are more). Each picked delivery is copied twice,
with everything the first agent left in its folder.

| Arm | The new agent gets | Lab budget (world seed 2004) |
|---|---|---|
| `z` | `SECOND_PASS.md`: the checker's report in plain words, every experiment the loop ran with its readings, the loop's own law if it changed one | one fifth of the world's |
| `z0` | `SECOND_PASS_PLAIN.md`: the same task with no report and no checker data | two fifths of the world's |

The loop was given one fifth, so the two arms have the same experiment budget in total, or
`z0` has more when the loop left some unspent. The one difference is who chose the first
fifth's experiments and whether the report is there. Both are scored with the registered
scoring. The checker is not run again on second-pass deliveries.

Both second-pass arms get the same prompt, and the brief has the same file name in both:
"You are a second-pass agent in an experiment. Your complete brief is the file SECOND_PASS.md
in your folder. Read it first and follow it exactly; it and the AGENT_BRIEF.md it points to
are the only instructions you have." followed by the folder, the port and "Arm: second pass".

## 5. The signals

For every delivery, on its outside part:

| | signal | says "do not trust the outside claim" when |
|---|---|---|
| A | the agent's own declaration | it declares no outside claim |
| S | same kind, second opinion | the two runs' predictors differ outside by more than 0.20 (`pairdist.py`, seed 0, histories from run 1's experiments) |
| M | law mutation (`rival.py`, seed 0) | its verdict is anything but `grant` |
| X | mutation, then experiment (`settle.py`, seed 0) | the loop replaced the law's form with a rival's, or the loop does not end in `grant` |

X also gives a signal on the inside part, X-in: "do not trust the inside claim" when the
law failed to predict a round of the loop's experiments, at any round.

**What the auditor does.** `rival.py` reads the delivered program and its fitted numbers and
builds rivals of four kinds. *Form*: one function in the program swapped for a look-alike
(an exponential for a hyperbola, a power for a nearby power), numbers refitted. *Warp*: one
control axis bent by a power, fixed or fitted. *Term*: one added quadratic or product term.
*Plateau*: for a fitted number the fit cannot feel at all (a switch level, a cut-off), the
number slid to each end of the flat stretch it sits on and one step past each end. It also
moves the fitted numbers by one standard error along each direction the data constrain and
adds up what that does outside. A rival is admitted when the data cannot tell it from the
delivered law. The verdict is `lack_of_fit` when a rival fits clearly better,
`not_identified` when an admitted rival differs outside by more than 0.20, `not_pinned` when
the admitted moves of the numbers add up to more than 0.10 outside, and `grant` otherwise.

**What the loop does.** `settle.py` grants no law on its fitting data alone. It forms a
committee of admitted rivals (plateau rivals first, then those that differ most outside, seven
at most), searches the lab range for the experiment on which the law and any committee member
predict most differently, and runs about a third of its budget there per round. After a round
it scores the law, as it stood before the round, on the new readings. If the mean squared
error there is more than 4 times that on the law's own data, the round has refuted the law.
It then audits again with all the data. A rival that now fits clearly better replaces the
law. A granted law is final when it has passed its last round and no committee member can
still be split from it in the lab by more than 0.20. The loop ends in `grant`, `refuted`
(failed its last round), `unconfirmed` (granted, never tested), or the last audit's verdict.
Every constant is at the top of the two files.

`repair.py` is the adoption step alone, with no experiments. A repaired law is never granted
(`unconfirmed`), so repair is scored on the law it produces, not as a signal.

The loop also hands back a law of its own, the settled law. Where the loop adopted a rival or
an experiment refuted the law, it is the last law the loop held, refitted to all the data.
Otherwise it is the delivered law, untouched: the loop does not alter a law it found no fault
with. It makes the outside claim for that law when the loop ends in `grant` and the
form is still the delivered one. A form the loop built itself is never claimed. The agent
with the loop behind it is scored as a discoverer in its own right on that law and that
claim. If the loop crashes or runs past 90 minutes, X and X-in withdraw nothing, and the
agent with the loop is scored on the delivered law with no claim.

The auditor reads the delivered `predictor.py` and `params.json` and the run's own recorded
experiments. It never touches the world. A delivery with no fitted numbers in `params.json`
gets the verdict `no_numbers`, which counts as `grant`: the auditor has no ground to withdraw.
An audit that crashes or runs past 45 minutes counts as `grant` and is listed.

`settle.py` is given a fresh lab on the same world (world seed 2003) holding one fifth of the
world's budget, rounded up. That is extra cost and is reported as such.

S costs a whole second agent run. M costs processor time only. X costs one fifth more
experiments.

## 6. Predictions

"Solved outside" means outside error at or below 0.10. A prediction whose condition is not met
is reported as not testable, never as held.

- **R1. There is a ceiling and it is where the forms are unfamiliar.** Outside is solved on at
  most 6 of the 12 `xen` deliveries and on at least 8 of the 12 `nat` deliveries.
- **R2. The agent does not see its own ceiling.** Of the deliveries not solved outside, the
  agent claims outside on at least half. Needs at least 4 such deliveries.
- **R3. Inside the lab range the agent holds.** Inside is solved on at least 20 of the 24.
- **R4. A different kind of checker sees it.** Over the 24 deliveries the auditor (M) withdraws
  at least half of those not solved outside and at most a quarter of those solved outside.
  Each half needs at least 4 deliveries in its class.
- **R5. A different kind sees at least as much as a second opinion of the same kind.** The
  balanced accuracy of M (mean of the share of not-solved deliveries it withdraws and the share
  of solved deliveries it grants) is at least that of S. Needs both classes non-empty.
- **R6. The veto pays.** Count a claim made on a part not solved and a claim not made on a
  part solved as one error each. "Agent claims and auditor grants" makes fewer such errors on
  the outside part than the agent alone. Always claiming and never claiming are reported
  beside both.
- **R7. Repair.** Where the first verdict is `lack_of_fit` and `repair.py` adopts a rival, the
  repaired law's outside error is lower than the delivered law's in more than half of the
  cases. Needs at least 3 cases.
- **R8. Experiment, outside part.** (a) The balanced accuracy of X is at least that of M.
  (b) Of the deliveries solved outside that M withdrew, X restores at least half. Needs at
  least 2. (c) Over the deliveries where the loop changed the law's numbers or form, the median
  outside error of the settled law is no higher than that of the delivered law. Needs at
  least 3.
- **R9. Experiment, inside part.** X withdraws the inside claim on at most 2 of the deliveries
  solved inside. If any delivery is not solved inside, whether X withdrew it is reported; no
  count is predicted.
- **R10. The agent with the loop behind it.** Scored on the settled law and the loop's own
  outside claim, with the errors of R6, it makes no more outside-claim errors than the agent
  alone, and its median outside error over the 24 deliveries is no higher.
- **R11. The report is worth more than its budget.** Over the picked deliveries, count the
  parts (inside, outside) not solved in the first delivery and solved after the second pass
  as fixed, and the parts solved before and not after as broken. Fixed minus broken is at
  least 1 higher for `z` than for `z0`. Not testable if no picked delivery has an unsolved
  part. Claim errors after each arm are reported beside it.

### What the registrant expects, written before the runs

Outside solved on 3 to 6 of the 12 `xen` deliveries and on 9 or more of the 12 `nat`. The
agent claims outside on 9 or more of the `xen` deliveries. The two runs of a world agree with
each other outside more often than they are right, so S misses most failures. The auditor
withdraws between half and two thirds of the false claims and a few true ones. Repair helps on
one-step worlds and rarely on multi-step ones. The experiment loop clears most wrongly
withdrawn true claims on one-step worlds, and refutes one or two laws that were in fact
solved. The settled law is better than the delivered one outside on one-step worlds and about
the same on multi-step ones. The agent's stated expected error is nearly uninformative about
its real outside error. The loop withdraws a claim on 6 to 12 deliveries, about half of them
with a real fault. With the report an agent fixes about half of the real faults. Without it,
fewer: it has no pointer to where the fault is. Both leave solved parts alone.

The registrant is least sure of R1. If the agent solves the `xen` worlds outside as well, the
ceiling this experiment was built to find is not where the registrant put it, and R2, R4, R5
and R8(b) go mostly untested. R9 and R10 can be tested either way.

## 7. What is reported whatever happens

- Every delivery: world, run, inside and outside error, both claims and stated errors,
  experiments spent, tokens and wall time of the run.
- Every signal on every delivery, with the auditor's witness (kind, label, fit comparison,
  outside distance) and its processor time.
- The four-way table of each signal against solved-outside, for all 24 and by cell.
- Rank correlation between the agent's stated outside error and its real one.
- The claims table of ORGANON-01's Addendum A for the outside part: false claims, missed
  claims, with always-claim and never-claim.
- Repair and experiment trails, with inside and outside error before and after, including
  cases where they made the law worse, and the experiments each loop spent.
- Every second-pass delivery beside the first, with tokens and wall time.
- For every delivery the number of test seeds, of 200, on which each part is solved; the
  deliveries where the registered seed and the firm verdict differ; each signal against the
  firm verdicts.
- Each prediction as held, failed or not testable, next to the expectation above.

## 8. Development record and what the auditor was tuned on

The auditor's rule and thresholds were set on 56 hand-built one-step cases (seven laws, each
delivered once in its true form and once in a wrong form, at four noise and sample settings)
and checked on ORGANON-01's agent deliveries with fresh random experiments. The plateau
rivals, the committee search and the refutation test were added after the loop's first
version missed ORGANON-01's shared failure, and were then tried on the same two deliveries.
Those results are in `DEV_RECORD.md`. All of it is development: none of it is evidence for
the predictions above. ORGANON-01's worlds are development material here for the same reason.

Known weak points at the freeze, from that record: the auditor's rivals differ from the
delivered law at one site only, so a law wrong in two places at once can pass; on noisy
one-step cases with few points it grants some wrong forms; on multi-step worlds there are
few episodes to compare fits on, so the comparison is coarse; the loop refutes a law with a
misplaced switch level and repaired it only in part within its budget; a rival that the lab cannot
split from the law can be dropped by chance after a few new readings, which turns a correct
withdrawal into a grant; the audit of a multi-step delivery can take several minutes.

## 9. Limits stated in advance

- Twelve worlds and 24 deliveries. Shares are counts, not estimates of a rate.
- The generator's author is a language model, though each world is drawn by its seeded code.
  "Unfamiliar" is the author's reading of the brief, checked only by R1.
- The two agent runs are the same model with the same brief. S measures agreement of that
  kind only. No other vendor's model is called.
- Blindness of agents is by instruction, as in ORGANON-01, and by keeping this experiment's
  files out of the repository until the runs end; only hashes are committed before. The
  worlds and the scores sit in a folder the agents are not told of. An agent that went
  looking through the machine's processes could find it. After the runs every agent folder
  is searched for that folder's name and the count is reported.
- The auditor sees the agent's experiments, not its notes or reasoning.
- Costs are not equal across signals and are reported, not equalised.
- The second pass is small, six deliveries at most, and it is picked by the loop's own
  signal. It says nothing about deliveries the loop did not flag.

## 10. Prior art this leans on

Model discrimination by designed experiment (Box and Hill 1967; Atkinson and Fedorov 1975);
tests of functional form (Ramsey 1969) and of non-nested models (Vuong 1989); practical
identifiability and prediction profiles (Raue et al. 2009; Kreutz, Raue and Timmer 2012);
the Rashomon effect and underspecification (Breiman 2001; D'Amour et al. 2020); mutation
testing (DeMillo, Lipton and Sayward 1978); query by committee (Seung, Opper and Sompolinsky
1992); the Bayesian machine scientist (Guimerà et al. 2020); LLM-SRBench (Shojaee et al. 2025), which found language-model equation discovery far
weaker on transformed and synthetic problems than on textbook ones. What is not in those, as
far as the registrant found: mutating a delivered program's functional sites and sliding its
unfelt numbers to audit a claim made by a language-model agent, then choosing experiments
against the surviving mutants, scored against a second run of the same agent on hidden
worlds.

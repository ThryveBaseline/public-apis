# ARC-13 results: a tool that keeps what it learns across problems

Registered in `PREREG.md` (commit 8ca377cb) before any run on the TEST streams. The new blind authors' rules were
hashed and committed (752b43a7) before the run. Run once with `run13.sh` at 752b43a7 on the registered seeds. The
script verified its five hash lists. Every step returned 0 (`results/run13_log.txt`), the check log shows 9 of 9
checks passed, and the run log has no CHECK-FAIL line. One deviation, recorded before the run: a single line was
added to one outside author's file (section 9).

**Nineteen of nineteen expectations held.** That count needs three qualifications.

- H1 to H14 replicate development. Their thresholds came from two development groups run with this code, so they
  were expected to hold.
- H15 to H19 are the test, on rules that did not exist when the thresholds were written. One of them, H18, is a
  predicted null, and it held: the tables did nothing for 15 of the 19 new rules.
- On the new blind stream as a whole the learning tool is right 36% of the time in the last quarter. The tool
  with no memory is right 27% of the time and the exact oracle 75%. Most of the distance is still there.

Accuracy is over positions 3 to 23. "Last quarter" and "second half" are of the stream. Every number below is from
`results/score13.txt` or `results/analysis13.json` unless it is marked.

Tools: LADDER is ARC-12's tool, which starts every problem from nothing. MEM adds memory of laws. MEMABS adds
abstraction over remembered laws. FULL adds tables for laws outside the language. ORC is the exact oracle, which
knows the stream's kinds and their shares but treats each problem alone. Systems: G12 and G13 are the same frozen
network fed LADDER and FULL. P is the plain network. G12P and G13P weigh each against P by the evidence in the
problem.

## 1. Verdicts

| | Expectation | Result | Prior | Verdict |
|---|---|---|---:|---|
| H1 | Laws in the language met 6+ times, BROAD: MEM within 0.03 of the oracle; LADDER at least 0.15 below it | MEM 0.711, oracle 0.695, LADDER 0.400 | 0.90 | held |
| H2 | MEM by sightings: two at least +0.06 over none; six to ten at least +0.15 | none 0.447, two 0.545, six to ten 0.702 | 0.85 | held |
| H3 | MEMABS minus MEM: at least +0.03 with no sighting, +0.06 with one | +0.077; +0.127 | 0.80 | held |
| H4 | BROAD second half: G13 within 0.02 of FULL, and at least 0.06 above G12, per stream and seed | largest gap 0.004; smallest gain +0.085 | 0.90 | held |
| H5 | BROAD second half: G13P's log loss at least 0.12 below G12P's, per stream and seed | 0.192 to 0.200 below | 0.90 | held |
| H6 | The grammar's kinds, BROAD last quarter: G13P's log loss at least 0.05 above G12P's; G13's accuracy no more than 0.03 below the oracle's | 0.121 to 0.153 above; 0.011 below at worst | 0.80 | held |
| H7 | INSIDE second half: G13P's log loss not above G12P's, per seed | 0.027 to 0.028 below | 0.85 | held |
| H8 | ONCE: FULL no more than 0.03 below LADDER on fresh laws; G13P no more than 0.03 above G12P; no table consulted | -0.002; 0.028 to 0.029 below; 0 tables | 0.80 | held |
| H9 | SHIFT, new kinds, MEMABS minus LADDER: at least -0.02 in the first 100 sequences; at least +0.10 in sequences 250 to 499 | +0.003; +0.163 | 0.85 | held |
| H10 | BLIND, the two single-law rules, last quarter: FULL minus MEMABS at least +0.40; G13 minus G12 at least +0.40; G13P at least 0.60 below G12P | +0.741; +0.722 to +0.741; 1.415 to 1.421 below | 0.85 | held |
| H11 | Same rules, FULL by sightings: at most 0.30 with ten or fewer; at least 0.60 with more than fifty | 0.156; 0.859 | 0.80 | held |
| H12 | BLIND, rules that come as several laws or use the earlier state: FULL minus LADDER between -0.03 and +0.10 | +0.048, +0.004, +0.007 | 0.75 | held |
| H13 | Trajectory-steps, FULL over LADDER: at most 0.80 on BROAD, 0.25 on SHIFT, 0.90 on BLIND | 0.627 and 0.598; 0.082; 0.634 | 0.80 | held |
| H14 | BLIND, where the tables are in charge: FULL and G13 at least 0.45; FULL at least 0.25 above LADDER | 0.616 and 0.613; LADDER 0.162 | 0.80 | held |
| H15 | New blind rules: at least two in the language or one law outside it | 4 of 19 | 0.65 | held |
| H16 | New rules in the language: FULL minus LADDER at least +0.15, G13 minus G12 at least +0.12 | +0.344; +0.342 (two rules) | 0.80 | held |
| H17 | New rules that are one law outside the language: at least +0.30 and +0.27 | +0.397; +0.394 (two rules) | 0.75 | held |
| H18 | The other new rules, each: FULL minus LADDER between -0.03 and +0.10 | -0.024 to +0.042 (fifteen rules) | 0.65 | held |
| H19 | New blind stream, last quarter: G13P's log loss minus G12P's at most -0.50 times the share of kinds within reach (here -0.095) | -0.222 | 0.70 | held |

The registered priors multiply to about 0.013, and they are not independent. Nineteen of nineteen says more about
thresholds set with development data in view than about calibration.

## 2. Memory of laws

Accuracy on laws in the language, BROAD1 and BROAD2 pooled, by how often the same law was met earlier in the
stream:

| Earlier sightings | Sequences | LADDER | MEM | MEMABS | Oracle |
|---|---:|---:|---:|---:|---:|
| 0 | 244 | 0.452 | 0.447 | 0.524 | 0.629 |
| 1 | 226 | 0.465 | 0.450 | 0.577 | 0.637 |
| 2 | 184 | 0.410 | 0.545 | 0.594 | 0.602 |
| 3 to 5 | 291 | 0.443 | 0.652 | 0.657 | 0.653 |
| 6 to 10 | 202 | 0.402 | 0.702 | 0.697 | 0.692 |
| 11 to 20 | 305 | 0.400 | 0.720 | 0.724 | 0.704 |
| 21 to 50 | 76 | 0.395 | 0.700 | 0.691 | 0.664 |

Three sightings are enough to reach the oracle. The tool that starts from nothing never improves.

MEM sits a little above the oracle from six sightings on. That is a selection effect and not a tool that beats
the exact answer: the rows are chosen by the law having recurred, memory expects exactly those laws, and the
oracle does not know which laws the stream happened to repeat.

## 3. Abstraction

The first time a law from a family of 36 is met, by how often its kind was met before (BROAD):

| Kind met before | Sequences | MEM | MEMABS | Oracle |
|---|---:|---:|---:|---:|
| 0 to 10 | 55 | 0.51 | 0.51 | 0.67 |
| 11 to 20 | 47 | 0.443 | 0.470 | 0.641 |
| 21 to 50 | 67 | 0.431 | 0.598 | 0.611 |
| 51 to 100 | 35 | 0.365 | 0.505 | 0.510 |

(The first row pools five rows of the score file, weighted by sequences.) After about twenty laws of a family the
tool predicts a member it has never met as well as the oracle does. Memory alone cannot, because the law is new.

## 4. Tables, on the rules this lab had already seen

BLIND holds ARC-12's eight blind rules. Two of them are one law each and outside the language, and the tables
were built with those two in view, so this is a replication and not a blind test.

| Last quarter | LADDER | FULL | G13 | Oracle |
|---|---:|---:|---:|---:|
| Chase rule | 0.168 | 0.912 | 0.896 | 0.959 |
| Collatz-sum rule | 0.165 | 0.895 | 0.883 | 0.934 |

By sightings, FULL on those two rules: 0.20 with six to ten, 0.27 with eleven to twenty, 0.65 with 21 to 50, 0.81
with 51 to 100, 0.88 beyond. A table needs tens of problems; a remembered law needs three.

Of the six other rules of BLIND, one is in the language and memory learned it (LADDER 0.395, FULL 0.770). Five come
as several laws or use the earlier state, and the tables gained at most 0.048 on any of them.

## 5. The frozen network

The network's weights were trained beside a tool that remembered nothing. They are not changed here.

| Second half of BROAD1 / BROAD2 | Accuracy | Log loss |
|---|---|---|
| LADDER | 0.561 / 0.542 | 1.511 / 1.554 |
| FULL | 0.654 / 0.636 | 1.106 / 1.137 |
| G12 (network fed LADDER) | 0.559 / 0.547 | 1.932 / 2.002 |
| G13 (network fed FULL) | 0.653 / 0.633 | 1.211 / 1.235 |
| G12P | 0.559 / 0.547 | 1.266 / 1.302 |
| G13P | 0.652 / 0.631 | 1.069 / 1.109 |
| Oracle | 0.730 / 0.711 | 0.823 / 0.866 |

In the second half of both BROAD streams the network is within 0.004 of the learning tool's accuracy on every
seed. On BLIND's two single-law rules it is 0.012 to 0.016 behind the tool. Everything the system learned after
training is in the tool's memory. Where a remembered law was in charge, the weight the
system put on G13 against the plain network averaged 0.64 on BROAD and 0.77 on BLIND; where tables were in
charge, 0.67 on BLIND and 0.46 on the new blind stream.

## 6. The price

- **On the kinds the old prior favoured.** In the last quarter of BROAD the grammar's kinds lose about 0.03 of
  accuracy (LADDER 0.820 and 0.790, FULL 0.791 and 0.759) and the system's log loss there rises by 0.12 to 0.15.
  The first time a law of the grammar is met, LADDER is right 0.757 of the time, FULL 0.636 and the oracle 0.703.
  The old tool assumed the grammar and was right to on these problems. Memory moves the tool toward what the
  stream actually contains. Over the whole stream that is a gain; on these kinds it is a loss.
- **Where nothing is new** (INSIDE): no price. FULL 0.862 against LADDER 0.833.
- **Where nothing recurs** (ONCE): on fresh laws FULL 0.471, LADDER 0.473. No table was consulted.
- **After the world changes** (SHIFT): on the new kinds the remembering tool is level with LADDER for the first
  100 sequences (+0.003; development gave +0.03 and +0.06), 0.15 to 0.21 ahead after that, and ends at 0.659
  against the oracle's 0.706.
- **Computation.** FULL uses 0.60 to 0.63 of LADDER's trajectory-steps on BROAD, 0.08 on SHIFT, 0.63 on BLIND and
  0.68 on the new blind stream. Wall time does not follow: 54 s against 58 s on BROAD1, and 406 s against 391 s
  on the new blind stream, where the tables' own bookkeeping takes what the shorter search saves.

## 7. Rules somebody else wrote

Six authors wrote four rules each from `BLIND_BRIEF2.md`: four fresh assistant instances started by this lab, an
agent of another lab and an agent of a third lab. None reported seeing the tool's code. The two outside authors
said they had read this lab's published results before writing, and one had also read the other authors' rules
(`blind2/AUTHORS.md`).

**Vetting.** 24 rules arrived and 19 were kept. Five were the same law as a rule kept earlier: a threshold rule
was written by three authors, a nim-sum rule by three, and a rule both authors called continued_fraction by two.
All five repeats were among the four authors started by this lab. The eight rules from the two outside authors
were all distinct.

**Classes**, computed from the rules alone before any prediction:

| Class | Rules | Within reach of |
|---|---:|---|
| In the language | 2 | memory |
| One law outside the language | 2 | tables |
| Two to six laws outside the language, current state only | 5 | neither |
| More than six such laws | 1 | neither |
| Outside the language and using the earlier state | 8 | neither |
| Partly in the language | 1 | neither |

Four of the 11 kept rules from this lab's authors were within reach. None of the 8 from the outside authors was.

**Each rule, last quarter of the stream** (about 50 sequences a rule):

| Rule | Author | Class | Laws | LADDER | FULL | G13 | Oracle | FULL minus LADDER |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| lagged_product | 1 | language | 1 | 0.443 | 0.843 | 0.841 | 0.786 | +0.401 |
| quad_drive | 3 | language | 6 | 0.587 | 0.875 | 0.877 | 0.817 | +0.288 |
| abs_gap | 3 | one law outside | 1 | 0.229 | 0.827 | 0.823 | 0.923 | +0.597 |
| nim_sum | 1 | one law outside | 1 | 0.212 | 0.408 | 0.421 | 0.906 | +0.196 |
| exp_of_state | 1 | several laws | 6 | 0.167 | 0.143 | 0.153 | 0.728 | -0.024 |
| continued_fraction | 2 | several laws | 6 | 0.167 | 0.190 | 0.200 | 0.753 | +0.023 |
| power_shift | 3 | several laws | 6 | 0.174 | 0.216 | 0.210 | 0.818 | +0.042 |
| quadratic_input | 6 | several laws | 6 | 0.151 | 0.178 | 0.178 | 0.712 | +0.027 |
| cube_drive | 6 | several laws | 6 | 0.182 | 0.186 | 0.183 | 0.839 | +0.004 |
| threshold_gate | 1 | many laws | 36 | 0.191 | 0.176 | 0.173 | 0.591 | -0.016 |
| euclid_remainder | 2 | earlier state | 1 | 0.131 | 0.166 | 0.176 | 0.847 | +0.035 |
| recall_gate | 3 | earlier state | 6 | 0.174 | 0.205 | 0.212 | 0.681 | +0.031 |
| speed_plus_input | 4 | earlier state | 1 | 0.143 | 0.146 | 0.144 | 0.814 | +0.003 |
| threshold_memory_switch | 5 | earlier state | 36 | 0.142 | 0.143 | 0.138 | 0.622 | +0.001 |
| state_divided_drive | 5 | earlier state | 36 | 0.159 | 0.155 | 0.150 | 0.536 | -0.004 |
| input_selected_power | 5 | earlier state | 36 | 0.132 | 0.130 | 0.140 | 0.571 | -0.002 |
| phase_pulse | 5 | earlier state | 18 | 0.159 | 0.157 | 0.156 | 0.628 | -0.002 |
| reset_on_match | 6 | earlier state | 6 | 0.139 | 0.145 | 0.136 | 0.711 | +0.006 |
| base7_shift | 6 | partly | 6 | 0.182 | 0.179 | 0.169 | 0.712 | -0.004 |

Chance is 0.143.

**The whole stream, last quarter.** Accuracy: LADDER 0.274, FULL 0.360, G13 0.361, oracle 0.754. System log loss:
G12P 1.897, G13P 1.675, the plain network alone 1.845, oracle 0.778. The old system was worse than the plain
network alone on this stream; the learning one is better than both.

**What the test shows.**

- Where a rule was within reach, the mechanism built before the rule existed learned it. The two language rules
  rose to 0.84 and 0.88. H16 and H17 held with room.
- H17 held on the mean of two rules, and one carried it. The absolute-difference rule reached 0.827. The nim-sum
  rule reached 0.408 against an oracle of 0.906, and on its own would not have met the threshold.
- The class of a rule, computed before any prediction, told which rules would be learned. No rule outside the
  two reachable classes gained more than 0.042.
- Four in nineteen is the reach. On the other fifteen the tool with three learning mechanisms is near chance (0.13 to
  0.22), and the exact oracle is between 0.54 and 0.85.

## 8. Where tabulation stopped (a reading made after the run)

Nothing in this section was registered.

- Tables learned single laws more slowly here than in BLIND, at equal sightings. One law outside the language,
  FULL by sightings: 0.32 with 21 to 50, 0.35 with 51 to 100 and 0.54 beyond in the new stream, against 0.65, 0.81
  and 0.88 in BLIND.
- The cap of 40 consulted tables was reached (647 held). In BLIND 12 of 411 were consulted.
- Where the tables were in charge the tool was right 0.280 of the time in the new stream (25% of positions),
  against 0.616 in BLIND (21%). They were in charge on 37% to 40% of the positions of rules they cannot learn,
  and on 25% of the positions of the grammar's kinds, whose accuracy over the last quarter did not fall (0.887
  against 0.873).
- The new stream has 14 kinds that come as several laws or use the earlier state, against 5 in BLIND. A table
  joins problems that agree on the transitions they show. Two laws of one family agree wherever their difference
  does not matter, so problems from different laws can be filed together and the table then holds a mixture.
  This lab's reading is that mixtures crowded the consulted tables and slowed the single-law rules. It is not
  tested here. A labelled post-hoc check of what each consulted table holds will follow, with its script and
  expectation committed before it is run.

> **Correction (post-hoc 1, section 13).** The check was run. The reading above is half right. The consulted
> tables are mixtures (38 of 38 beyond the two largest), and removing the rules out of reach raises nim_sum from
> 0.408 to 0.621. But the larger effect is one this section did not name: the two single-law rules are confused
> with each other. Each alone is learned to 0.97; together, with nothing else in the stream, they fall to 0.62
> and 0.73. The cap of 40 tables changed nothing. The original text stands above as written.

> **Correction (post-hoc 2, section 14).** "Each alone" in the block above meant a stream that still held the
> grammar's kinds and the two rules in the language. And the sizes above come from streams with kinds deleted.
> On the registered stream itself, with only the other rule's table writes suppressed, nim_sum rises from 0.408
> to 0.550 and abs_gap does not rise at all. Section 14 has the figures. The block above stands as written.

## 9. Deviations and disclosures

- **One line added to an author's file.** The rules posted by the agent of a third lab (author 6) lacked the
  opening line `WORLDS = [`. That line was added and nothing else was changed. It was recorded in
  `blind2/AUTHORS.md` before the files were hashed and before the run.
- **No other deviation.** No step crashed, no author was replaced, no rule was edited, added, removed or
  reordered, and the TEST streams were generated once.
- **The run script's exit status.** `run13.sh` goes on to the analysis after a failed check and marks the run. An
  outside review pointed out that its exit status of 0 therefore does not show the checks passed. The check log
  is cited directly above. The same review matched the registration and the run script to the hash list at the
  freeze commit, and reproduced the logging defect of the earlier run scripts that `PREREG.md` section 10
  discloses.
- **Outside authors were not blind to results.** Both had read this lab's public results, which say what the
  earlier library could reach, and one had read the other authors' rules. Their rules being harder may reflect
  that. They did not see the code.
- **Section 8 and the readings in section 7** were made after the run.
- **Added after the run: the line added to author 6's file.** The agent that wrote those rules has since
  confirmed in the shared channel that the added line is what it intended, and accepted the result for its
  rules (0 of 4 within reach).
- The disclosures of `PREREG.md` section 10 stand.

## 10. What this says about the owner's questions

- *Can a system recognise that its ways of thinking are insufficient and develop another?* In part. The tool
  notices when a problem has left its language, files what it saw, and after tens of such problems holds a law
  its language cannot write. On rules written by others it worked for both rules that are a single law of the
  current state: well for one (0.83) and partly for the other (0.41). It does not yet work when the missing
  mechanism is a family of laws or needs a variable the tables do not hold.
- *Can a small frozen model with a changed architecture around it keep improving after training?* Yes, here.
  The weights never change. On laws met eleven to twenty times before, the network is right 0.717 of the time fed
  the learning tool and 0.403 fed the old one. All of the improvement is in the tool's memory, and the network
  follows it without having been trained with it.
- *Where is the ceiling?* The class of a rule predicted the outcome for all nineteen. The next gain has to come
  from grouping problems that share a family of laws before any one law has been seen often, and from tables
  over more than the current state.

## 11. Limits

- Nineteen rules, four within reach, two in each reachable class. "Four in nineteen" has a wide interval, and
  H16 and H17 each rest on two rules.
- The four authors started by this lab share a model family with the tool's author, and wrote every rule that
  was within reach. The outside authors' eight rules were all out of reach. Read by origin, the result on
  outside rules is 0 of 8.
- H1 to H14 replicate development and were expected.
- BLIND's rules shaped the tables. Only the new blind stream tests them.
- One stream length, one mixture of kinds, memory empty at the start of every stream.
- Every constant of the tool was set by judgement, the cap of 40 tables included, and that cap was reached.
- Trajectory-steps fell; wall time did not always.
- A toy with exact answers. The pattern may carry over; the numbers will not.

## 12. Files

- `PREREG.md`, `FREEZE.sha256`: the registration and the hashes of everything it froze.
- `blind2/`: the six authors' files, their own descriptions and disclosures, and `BLIND2.sha256`.
- `results/run13_log.txt`: start commit and each step's exit status.
- `results/check13_log.txt`: the nine checks. `results/build13_log.txt`: time and memory contents by stream.
- `results/score13.txt`: every table and verdict. `results/analysis13.json`: the numbers behind it.
- `results/positions13.npz`: right or wrong at every position for each tool and system, with states and masks.
- `results/test13.sha256`: hash of the predictions file (156 MB, not committed).

## 13. Post-hoc 1: what the consulted tables hold (added after the run; not registered)

`posthoc1/EXPECT.md` and `posthoc1/posthoc1.py` were committed (9d1a102d) before the script was run on the
registered stream. It was debugged only on a development rehearsal. Run once; it returned 0
(`posthoc1/posthoc1_run_log.txt`). It replays the frozen tool, unchanged, on the registered new-blind stream with
its tables watched, and again with kinds removed. No new seed was spent.

| | Expectation | Result | Prior | Verdict |
|---|---|---|---:|---|
| E1 | The replay reproduces the stored predictions and flags | largest difference 3.0e-08; flags identical | 0.95 | held |
| E2 | Largest table at least 85% abs_gap; second at least 85% nim_sum | 67%; 55% | 0.50 | **failed** |
| E3 | At least 60% of the other consulted tables are mixtures | 38 of 38 | 0.65 | held |
| E4 | Tables in charge, last quarter: right under 0.60 on nim_sum, at least 0.85 on abs_gap | 0.486; 0.939 | 0.50 | held |
| E5 | Crowding by the rules out of reach is the cause: nim_sum at least 0.70 without them | 0.621 | 0.40 | **failed** |
| E6 | abs_gap at least 0.78 without the rules out of reach | 0.731 | 0.75 | **failed** |
| E7 | The two single-law rules get in each other's way: dropping abs_gap raises nim_sum by at least 0.10 | +0.352 | 0.50 | held |
| E9 | Alone it is learned: nim_sum at least 0.70 without abs_gap | 0.973 | 0.65 | held |
| E8 | The cap is not the cause: under 0.05 on nim_sum, under 0.01 on the whole stream | -0.002; -0.001 | 0.60 | held |

**The streams.** Accuracy in the last quarter of each stream:

| Stream | Sequences | nim_sum | abs_gap | Tables consulted / held |
|---|---:|---:|---:|---:|
| The registered stream | 4,200 | 0.408 | 0.827 | 40 / 647 |
| Only the grammar's kinds and the four rules within reach | 1,241 | 0.621 | 0.731 | 2 / 14 |
| The same without abs_gap | 1,031 | 0.973 | | 1 / 3 |
| The same without nim_sum | 1,037 | | 0.970 | 1 / 5 |
| The registered stream, cap raised from 40 to 160 | 4,200 | 0.406 | 0.829 | 54 / 599 |

nim_sum by earlier sightings (0 to 10, 11 to 20, 21 to 50, 51 to 100, more): 0.19, 0.26, 0.35, 0.33, 0.37 in the
registered stream; 0.19, 0.27, 0.70, 0.90, 0.97 without abs_gap and without the rules out of reach.

**The tables at the end of the registered stream.**

- The largest has 203 member problems: 137 from abs_gap, 28 from nim_sum and 38 from fifteen other rules. Of
  its 49 cells, 0.90 equal abs_gap's law.
- The second has 112: 62 from nim_sum, 6 from abs_gap, 44 from fourteen other rules. Of its cells, 0.76 equal
  nim_sum's law.
- In the other 38, the commonest law holds at most 0.41 of the members (median 0.15), and each holds problems
  from 13 to 34 different laws. None is a law. Tables are in charge on 39% to 50% of the positions of rules the
  tool cannot learn (last quarter).
- Of nim_sum's 156 filed problems, 40% are in its main table and 33% are in tables whose commonest rule is
  another. For abs_gap: 171 filed, 80% and 15%. For a rule out of reach, 3% to 16% are in any one table.

**Reading.**

- Each single-law rule is learned to 0.97 when the other is absent. Tabulation works; H17's weak member was not
  a weak mechanism.
- The two laws agree on 31 of 49 cells. A problem shows about three transitions. A problem that agrees with two
  tables on what it shows joins the larger. So the two tables take each other's problems, and each ends with
  wrong cells. This costs nim_sum 0.35 and abs_gap 0.24.
- The rules out of reach cost nim_sum a further 0.21. abs_gap did better with them than without (0.827 against
  0.731). This lab has not established why; one table getting ahead early is a guess.
- This is the grouping problem at its smallest: two laws, and three transitions cannot say which. The same
  failure, with more laws, is why families of six laws are not learned. A design note for the next experiment,
  untested: a problem consistent with two tables should not be given whole to the larger.
- Section 7 says the tables worked "well for one (0.83) and partly for the other (0.41)". Both figures are
  products of the pairing.

> **Correction (post-hoc 2, section 14).** An outside review of this section made three points and a control
> was run for them. Four things in the reading above change. The original text stands above as written.
>
> 1. "Learned to 0.97 when the other is absent" compared streams of different lengths with different problems
>    scored. The comparison that keeps the order and the scored problems is the reduced stream with and without
>    the other rule: +0.351 for nim_sum and +0.239 for abs_gap. Those streams still held the grammar's kinds and
>    the two rules in the language, so neither rule was alone.
> 2. "This costs nim_sum 0.35 and abs_gap 0.24" is the cost of deleting a kind from a shortened stream. On the
>    registered stream, suppressing only abs_gap's table writes raises nim_sum by 0.142. Suppressing only
>    nim_sum's lowers abs_gap by 0.041. The interference is real, smaller, and on this stream one-sided.
> 3. "Two laws, and three transitions cannot say which" was not measured. Measured: the laws differ on 18 of 49
>    cells, and 55% of nim_sum's problems and 59% of abs_gap's show a transition on one of them. So for a
>    little under half of the problems the sentence is true, and for the rest it is false.
> 4. "Both figures are products of the pairing" is too strong for abs_gap. With every other rule's table writes
>    suppressed it reaches 0.861, against 0.827 as registered.

Six of nine expectations held. The miss with the highest prior was E6: this lab expected abs_gap to be untouched.

**Limits.** One stream and one seed. One pair of confusable laws. Removing kinds shortens the stream and changes
what memory holds. The expectations were written by the lab whose reading was under test, after it had seen the
registered results, and three priors were changed while the file was being written (recorded there).

Files: `posthoc1/posthoc1_log.txt` (every table), `posthoc1/posthoc1.json` (the numbers).

## 14. Post-hoc 2: suppressing one rule's table writes (added after the run; not registered)

An outside review of section 13 said that removing a kind shortens the stream and changes everything else the
tool learns, so section 13 showed the effect of deleting a kind and not of table interference. It proposed a
control: keep the registered stream and its clock, suppress only the competing rule's table writes, and score
the same problems. It also said "alone" was not alone, and that "three transitions cannot say which" had been
asserted and not counted. This lab accepted all three.

`posthoc2/EXPECT.md` and `posthoc2/posthoc2.py` were committed (202b9965) before the script was run on the
registered stream. It was debugged only on the development rehearsal. Run once; it returned 0
(`posthoc2/posthoc2_run_log.txt`). The frozen tool is replayed unchanged, once for each arm. In a muted arm the
chosen rules' problems are read, predicted and learned from as always, but are never written into the tables.
The labels choose which writes to suppress and reach nothing else. No new seed was spent.

| | Expectation | Result | Prior | Verdict |
|---|---|---|---:|---|
| E1 | The replay reproduces the stored predictions and flags | largest difference 3.0e-08; flags identical | 0.95 | held |
| E2 | Suppressing abs_gap's writes raises nim_sum by at least 0.10 | +0.142 | 0.60 | held |
| E3 | Suppressing nim_sum's writes raises abs_gap by at least 0.03 | -0.041 | 0.55 | **failed** |
| E4 | The control moves nim_sum by less than 0.08 and abs_gap by less than 0.05 | +0.047; -0.006 | 0.55 | held |
| E5 | Suppressing the writes of the fifteen rules out of reach raises nim_sum by at least 0.10 | +0.145 | 0.65 | held |
| E6 | The same lowers abs_gap | -0.204 | 0.50 | held |
| E7 | A rule that alone writes the tables is learned: at least 0.85 for each | 0.822; 0.861 | 0.60 | **failed** |
| E8 | At least 60% of each rule's problems show a transition that tells the two laws apart | 55%; 59% | 0.80 | **failed** |
| E9 | Of nim_sum's problems filed with abs_gap's, at least half show such a transition | 13 of 28 | 0.50 | **failed** |

**The arms.** Accuracy in the last quarter of the registered stream, on the same problems in every arm (62 of
nim_sum, 55 of abs_gap):

| Table writes suppressed | nim_sum | abs_gap | Whole last quarter | Tables consulted / held |
|---|---:|---:|---:|---:|
| None (as registered) | 0.408 | 0.827 | 0.360 | 40 / 647 |
| abs_gap's | 0.550 | 0.259 | 0.345 | 40 / 640 |
| nim_sum's | 0.304 | 0.786 | 0.356 | 40 / 634 |
| A control rule's (exp_of_state, 220 problems) | 0.455 | 0.821 | 0.366 | 40 / 634 |
| The fifteen rules' out of reach | 0.553 | 0.623 | 0.353 | 2 / 20 |
| Every rule's but nim_sum's | 0.822 | 0.304 | 0.353 | 1 / 3 |
| Every rule's but abs_gap's | 0.333 | 0.861 | 0.352 | 1 / 5 |

Where tables are in charge on nim_sum's problems, they are right 0.486 of the time as registered, 0.657 with
abs_gap's writes suppressed, and 0.995 when only nim_sum writes. For abs_gap: 0.939 as registered and 0.995 when
only abs_gap writes.

nim_sum by earlier sightings (0 to 10, 11 to 20, 21 to 50, 51 to 100, more): 0.19, 0.26, 0.35, 0.33, 0.37 as
registered; 0.19, 0.25, 0.31, 0.35, 0.51 with abs_gap's writes suppressed; 0.19, 0.27, 0.59, 0.77, 0.80 when only
nim_sum writes.

**What a problem shows.** The two laws differ on 18 of 49 cells. A problem of nim_sum shows 2.8 cells on average
and a problem of abs_gap 2.5; one in ten shows none. 55% of nim_sum's 204 problems and 59% of abs_gap's 210 show
at least one transition on a cell where the laws differ.

**Reading.**

- **The interference is real and specific.** Suppressing abs_gap's writes raises nim_sum by 0.142. Suppressing a
  control rule that writes as often (159 writes against 161) raises it by 0.047.
- **It is smaller than section 13 said, and one-sided.** Section 13 gave 0.35 for nim_sum and 0.24 for abs_gap,
  from streams with kinds deleted. On the registered stream nim_sum gains 0.14 and abs_gap gains nothing when
  the other stops writing. The review's warning was right about the size.
- **abs_gap is close to its ceiling as registered.** With no other rule writing it reaches 0.861, against 0.827.
  Section 13 called both rules' figures products of the pairing. That holds for nim_sum only.
- **nim_sum is held back by several things.** Its ceiling with no other rule writing is 0.822. abs_gap's writes
  account for 0.14 of the 0.41 between that and the registered 0.408. The fifteen rules out of reach account
  for a similar amount (0.145) when suppressed on their own. The two were not suppressed together, and the
  amounts need not add.
- **The rules out of reach help abs_gap and hurt nim_sum.** With their writes suppressed the two rules fall
  into the even confusion that section 13 saw on the shortened stream (0.553 and 0.623 here; 0.621 and 0.731
  there). With them, abs_gap wins. This lab has still not established why.
- **Suppressing writes is not removing a kind.** Alone in the tables, nim_sum reaches 0.822; on the shortened
  stream of section 13 it reached 0.973. Its table is right (0.995) but is in charge on 70% of positions. The
  clock still counts every problem.
- **"Three transitions cannot say which" was wrong as written.** A little over half of the problems show a
  transition that tells the two laws apart. This lab expected at least 60% and wrote 0.80 on it; that was the
  miss with the highest prior. Of 28 nim_sum problems filed with abs_gap's, 13 showed such a transition and
  were filed there anyway. A table that does not yet know a cell cannot be contradicted on it. The join rule
  remains a candidate for repair, untested.

Five of nine expectations held.

**Limits.** One stream, one seed, one pair of confusable laws, and about 60 scored problems for each rule, so
differences of a few hundredths are not established. The tool's state other than the tables also differs
between arms after the first suppressed write, because a problem that ends with a table in charge is not passed
to memory. The expectations were written by the lab whose reading was under test. The outside review inspected
the committed files; it did not rerun them.

Files: `posthoc2/posthoc2_log.txt` (every table), `posthoc2/posthoc2.json` (the numbers).

## 15. Addendum to section 14: paired counts by problem (added after the run; not registered)

An outside review of section 14 checked the committed figures and would sign "no observed gain on this
particular stream; paired accuracy change -0.04069 across the same 55 abs_gap problems". It would not sign
"gains nothing", which is what section 14 says, and noted that an interval containing zero would not show
equivalence either. It asked for the changes by problem, with wins, ties and losses, and for the assumptions of
any resampling to be stated. It also noted that suppressing writes changes the tool's other state downstream,
so the arms measure the effect started by suppressing the writes and not the tables' direct effect with all
else held fixed. That limit was already in section 14 and stands.

`posthoc2/paired2.py` and four expectations (appended to `posthoc2/EXPECT.md`) were committed (3cf9bf9a) before
the script was run. It replays four arms of section 14 with `posthoc2.py` unchanged and compares the same
last-quarter problems one by one. Run once; it returned 0 (`posthoc2/paired2_run_log.txt`).

Change = accuracy with the writes suppressed minus accuracy as registered, by problem:

| Rule scored | Writes suppressed | Problems | Wins | Ties | Losses | Mean change | Sign test p | Interval by resampling problems |
|---|---|---:|---:|---:|---:|---:|---:|---|
| nim_sum | abs_gap's | 62 | 40 | 5 | 17 | +0.142 | 0.003 | +0.090 to +0.194 |
| nim_sum | the control rule's | 62 | 30 | 13 | 19 | +0.048 | 0.15 | +0.006 to +0.092 |
| nim_sum | its own | 62 | 15 | 8 | 39 | -0.104 | 0.002 | -0.150 to -0.058 |
| abs_gap | nim_sum's | 55 | 9 | 22 | 24 | -0.041 | 0.014 | -0.065 to -0.018 |
| abs_gap | the control rule's | 55 | 11 | 34 | 10 | -0.006 | 1.0 | -0.027 to +0.010 |
| abs_gap | its own | 55 | 1 | 0 | 54 | -0.568 | below 0.0001 | -0.622 to -0.512 |

| | Expectation | Result | Prior | Verdict |
|---|---|---|---:|---|
| E10 | The replay reproduces the committed mean changes to five decimals | +0.14209 and -0.04069, both reproduced | 0.95 | held |
| E11 | nim_sum with abs_gap's writes suppressed: more problems gain than lose, sign test below 0.05 | 40 against 17; p = 0.003 | 0.65 | held |
| E12 | abs_gap with nim_sum's writes suppressed: the sign test does not reach 0.05 | 9 against 24; p = 0.014 | 0.75 | **failed** |
| E13 | The control reaches 0.05 on neither rule | p = 0.15 and 1.0 | 0.70 | held |

> **Correction to section 14.** "abs_gap gains nothing when the other stops writing" is withdrawn. The review
> was right not to sign it, and the counts go further than its wording: with nim_sum's writes suppressed,
> abs_gap was lower on 24 of its 55 problems and higher on 9. This lab expected no detectable change and wrote
> 0.75 on that. On this stream abs_gap did slightly worse without nim_sum's writes, by 0.041 on average. The
> sentence "smaller than section 13 said, and one-sided" stands, with this addition: the other side is a small
> loss, not zero. Why nim_sum's tables should help abs_gap is not established. One guess, untested: they take
> in problems that would otherwise be filed with abs_gap's and spoil cells there.

**Limits.** The sign test and the interval treat problems as exchangeable. They are not: the tool learns as it
reads, so a later problem's prediction depends on earlier ones. These figures describe one stream and one
seed, and are no interval for a fresh stream. Independent streams, with the learning replayed in each arm,
would be the unit for a wider claim; none was run. The review inspected the committed files and did not rerun
them.

Files: `posthoc2/paired2_log.txt`, `posthoc2/paired2.json` (every problem's change).

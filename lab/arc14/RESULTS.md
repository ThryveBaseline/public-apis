# ARC-14 results: a tool that invents terms for its own language

Registered in `PREREG.md` (commit 03ba86a2) before any run on the TEST streams. The blind authors' rules were
hashed and committed (7f59515e) before anything was computed on them. Run once with `run14.sh` at 7f59515e, with
no overrides, on the registered seeds: 62 minutes at three processes. The script verified its hash lists
(this folder, the new authors' files, ARC-12's, ARC-13's, the models). Every step returned 0
(`results/run14_log.txt`), the check log shows 9 of 9 checks passed, and the run log has no CHECK-FAIL line.

**Twenty of twenty-one expectations held, none failed, and one had nothing to judge.** That count needs five
qualifications.

- H1 to H8 concern rules and terms this lab already knew. Their thresholds came from two full rehearsals, so
  they were expected to hold. They say the instrument works.
- The blind test is H9 to H16, H18 and H21: nine held and H13 was void, because no new rule was of the class
  it speaks about. Those nine are not nine independent results. Six of them rest largely on the same four rules.
- Four rules is the whole of it. Of 17 new rules kept, 6 needed one term the tool could reach, and 2 of those
  6 are of a kind the tool's tables can already hold. On the other 11 invention changed accuracy by -0.017 on
  average.
- On 7 of those 11 it did worse than the tool without invention, by up to 0.07 on a rule. For the rules the
  registered expectation speaks about, the mean was inside its band and near the lower edge (section 7).
- The lab's four fresh authors wrote 16 rules and 7 of them were copies of one another (section 4). The blind
  test rests on fewer independent ideas than its rule count suggests.

Accuracy is over positions 3 to 23. "Last quarter" is of the stream. A rule's gain is INV's accuracy minus
FULL's on that rule's sequences in the last quarter. Every number below is from `results/score14.txt`,
`results/analysis14.json` or `results/origin14.txt` unless it is marked.

Tools: FULL is ARC-13's tool (memory of laws, abstraction, tables). INV is FULL with invention: between
sequences it scores 18,765 candidate terms by the evidence pooled over its unsolved problems and adopts those
above a threshold. NULL is INV with every candidate's table shuffled. ORC is the exact oracle, which knows a
stream's kinds and their shares but treats each problem alone. Systems: G13 and G14 are the same frozen
network fed FULL and INV. P is the plain network. G13P and G14P weigh each against P by the evidence in the
problem.

## 1. Verdicts

| | Expectation | Result | Prior | Verdict |
|---|---|---|---:|---|
| H1 | BROAD: INV adopts exactly the two terms `cube` and `ysq` need | `(y*y)` and `(x**3)`, both at sequence 900, evidence 86.6 and 70.2 | 0.75 | held |
| H2 | BROAD: gain at least 0.25 on `cube`, 0.15 on `ysq` | +0.577; +0.377 | 0.80 | held |
| H3 | INSIDE and ONCE: nothing adopted, predictions exactly FULL's | nothing adopted; identical on both | 0.85 | held |
| H4 | NULL adopts at most one term over all streams | 0 terms on 11 streams; best evidence 15.3 against a threshold of 17.2 | 0.80 | held |
| H5 | The planted term is adopted in at least 4 of 5 streams, each with a gain of at least 0.10 after adoption | 5 of 5, each at the first search; +0.166, +0.195, +0.220, +0.209, +0.169; no other term adopted | 0.85 | held |
| H6 | BLIND: right term for at least 3 shared rules; mean gain at least 0.25 | 4 of 4; +0.509 | 0.85 | held |
| H7 | BLIND2: whole stream at least +0.15; at least 6 shared rules gain 0.30 | +0.241; 8 of 8 | 0.80 | held |
| H8 | BLIND and BLIND2: at least 80% of adopted terms are right | 19 of 19 | 0.75 | held |
| H9 | New rules: at least three are of class shared | 6 of 17 | 0.70 | held |
| H10 | New shared rules that are not tabular: right term adopted for at least 60% | 4 of 4 | 0.70 | held |
| H11 | The same rules: mean gain at least 0.25; G14 minus G13 at least 0.22 | +0.580; +0.578 | 0.70 | held |
| H12 | New rules beyond one term, not tabular: mean gain between -0.04 and +0.06 | -0.028 over 6 rules | 0.80 | held |
| H13 | New split rules: mean gain between -0.03 and +0.20 | no rule of that class | 0.65 | no verdict |
| H14 | The class predicts the outcome for at least 80% of the rules it speaks about | 10 of 10 | 0.70 | held |
| H15 | BLIND3 whole stream: INV minus FULL at least 0.30 times the share of shared rules that are not tabular (here +0.063) | +0.137 | 0.65 | held |
| H16 | BLIND3: G14P's log loss below G13P's by at least 0.45 times that share (here 0.095) | 0.329 below (0.328 to 0.331 by seed) | 0.65 | held |
| H17 | Where an invented law is in charge on the blind streams, G14 within 0.03 of INV | 2,935 positions: INV 0.614, G14 0.612 | 0.90 | held |
| H18 | BLIND3: at least 70% of adopted terms are right | 5 of 5 | 0.65 | held |
| H19 | INV's trajectory-steps, searches included, at most 1.6 times FULL's on BLIND2 and 2.0 times on BLIND3 | 1.22; 1.25 | 0.75 | held |
| H20 | Easy kinds and rules in the language, BLIND2 and BLIND3: INV no more than 0.04 below FULL | 0.019 below, over 331 sequences | 0.85 | held |
| H21 | At least one rule by an author from another lab gains 0.15 | 1 of 8 (`flip_on_rise`, +0.618) | 0.50 | held |

The priors of the twenty expectations that got a verdict sum to 15.0. Twenty held. As in ARC-13 the lab's
priors were too low, most plainly on the replication, which two rehearsals had already shown.

## 2. The instrument

**Known missing terms.** BROAD holds two kinds whose laws need a term the language lacks. The tool made one
search, at sequence 900, and adopted exactly those two terms. In the last quarter `cube` went from 0.238 to
0.815 (oracle 0.899) and `ysq` from 0.150 to 0.527 (oracle 0.568).

**Nothing to invent.** On INSIDE (every law in the language) and ONCE (every law fresh, none repeated) the
unsolved pile never reached the size that starts a search. INV's predictions are FULL's, value for value.

**The shuffled control.** NULL ran 35 searches over the eleven streams and adopted nothing. Its best evidence
by stream was 15.3 on PLANT1, 10.8 on BLIND3 and 10.3 on BLIND2, and at most 8.0 elsewhere. The threshold is
17.2. On PLANT1 the planted term is zero on most cells, and a shuffled table can agree with part of it; the
registration said the control is not a clean null there. The smallest evidence of any term INV adopted was
17.7.

**Planted terms.** Five streams each hold one planted candidate, drawn by seed from the 18,765. All five were
adopted at the first search, with evidence 77.6 to 224.5, and nothing else was adopted on those streams.
Where a law with the planted term was in charge INV was right 98.1% to 99.2% of the time and FULL 13.9% to
15.7%. Over whole planted sequences after the adoption INV's accuracy was 0.344 to 0.427 against FULL's 0.150
to 0.261: a planted term has 2,058 laws, each seen rarely, so most of a sequence passes before its law is
pinned down.

## 3. Rules this lab had already seen

These two streams are development material (the candidate space was designed with their rules in view) on
fresh seeds. They are a replication, not a blind test.

| last quarter | FULL | INV | oracle | terms adopted | right |
|---|---:|---:|---:|---:|---:|
| BLIND (ARC-12's rules) | 0.512 | 0.719 | 0.811 | 3 | 3 |
| BLIND2 (ARC-13's rules) | 0.350 | 0.591 | 0.758 | 16 | 16 |

On BLIND2 the eight rules that need one shared term went from 0.15 to 0.49 with FULL to 0.72 to 0.90 with
INV, each within 0.02 of the oracle or above it, except one that was 0.05 below. The term limit of 16 was
reached: 8 of the 16 terms served three rules of class split, which need several terms each. Those three
gained +0.268, +0.192 and +0.068 and stayed 0.25 to 0.42 below the oracle. A fourth split rule got no term
and gained +0.037. `nim_sum`, the rule ARC-13's
post-hoc work was about, stayed where it was (0.325 to 0.364; oracle 0.920): it is beyond one term.

## 4. The blind test

**Authors.** Six authors wrote four rules each from the brief alone: four fresh assistant instances started
after the registration, and two authors from other labs whose replies in the shared channel were first read
after the registration's commit had been named there (`blind3/AUTHORS.md`). The registered vetting drops a
rule whose table equals an earlier kept rule's.

**The lab's four authors mostly wrote the same rules.** Of their 16 rules, 7 were dropped as copies:

- all four wrote the same tank (gain u, drain 3, held between 0 and 6);
- three wrote the same rule about the direction of the last move;
- two wrote the same duel decided by squares modulo 7;
- two wrote the same seven-way dominance cycle, under the same name.

Authors 1 to 4 kept 4, 3, 1 and 1 rules. The two outside authors kept all 8. So 17 rules were kept and the
stream has 3,800 sequences. The convergence goes further than equal tables: one outside author's
`flip_on_rise` is the direction rule again with the other convention (its table agrees with the lab's on 27%
of cells, so it is a different rule), and `avoid_previous` and `no_backtrack_walk` are one idea with two
different exceptions. This is the shared habit the registration warned of, measured: sixteen rules from four
instances of one model were nine rules.

**Classes, from the rules alone** (`reach14.py`, fixed before the rules existed): 6 shared, of which 2
tabular; 10 beyond, of which 4 tabular; 1 mixed; none split and none in the language.

**What was adopted.** Four searches, five terms, all five right:

| at | term | evidence | rule it serves | the rule, written with the term |
|---:|---|---:|---|---|
| 300 | `((x-u)**4)` | 38.0 | `paley_duel` (author 1), `fano_third_point` (author 4) | `-3x + 4u + 4h`; `4x + 4u - a^3 h` |
| 300 | `((x>y)*u)` | 28.9 | `flip_on_rise` (author 6) | `x + u - 2h` |
| 900 | `((u*x)+y)` | 45.2 | `three_term_potential` (author 3) | `a x + c - h` |
| 900 | `((y>x)*u)` | 33.0 | `trend_stride` (author 1) | `x + u - 2h` |
| 900 | `(x%3)` | 18.6 | `trit_transpose` (author 5) | `5x + u + 5h` |

The last column was checked by enumeration over all 343 cells after the run (not part of the registered
analysis). One term serves two rules by two authors who described them differently: one as a duel decided by
squares, the other as the third point of a line in a seven-point plane. Neither description mentions a fourth
power.

**Per rule, last quarter.** Author is the first digit of the name.

| rule | class | FULL | INV | oracle | gain | through the network |
|---|---|---:|---:|---:|---:|---:|
| m13_trend_stride | shared | 0.305 | 0.877 | 0.845 | +0.572 | +0.569 |
| m32_three_term_potential | shared | 0.131 | 0.629 | 0.668 | +0.498 | +0.489 |
| m44_fano_third_point | shared | 0.181 | 0.813 | 0.795 | +0.632 | +0.642 |
| m64_flip_on_rise | shared | 0.290 | 0.908 | 0.841 | +0.618 | +0.612 |
| m12_paley_duel | shared, tabular | 0.522 | 0.956 | 0.897 | +0.434 | +0.439 |
| m53_trit_transpose | shared, tabular | 0.833 | 0.892 | 0.881 | +0.059 | +0.056 |
| m14_crossed_wires | mixed | 0.321 | 0.269 | 0.777 | -0.052 | -0.036 |
| m23_no_backtrack_walk | beyond | 0.443 | 0.386 | 0.837 | -0.057 | -0.060 |
| m24_bit_polynomial | beyond | 0.189 | 0.192 | 0.756 | +0.002 | +0.010 |
| m52_gap_orientation | beyond | 0.594 | 0.572 | 0.860 | -0.022 | -0.020 |
| m54_avoid_previous | beyond | 0.426 | 0.360 | 0.832 | -0.066 | -0.056 |
| m61_mean_of_three | beyond | 0.485 | 0.453 | 0.882 | -0.032 | -0.031 |
| m63_bit_count_step | beyond | 0.167 | 0.172 | 0.741 | +0.005 | +0.001 |
| m11_clamped_tank | beyond, tabular | 0.848 | 0.831 | 0.856 | -0.016 | -0.009 |
| m22_cyclic_dominance | beyond, tabular | 0.516 | 0.589 | 0.906 | +0.073 | +0.069 |
| m51_hysteresis_latch | beyond, tabular | 0.820 | 0.871 | 0.939 | +0.051 | +0.060 |
| m62_residue_gate | beyond, tabular | 0.378 | 0.306 | 0.868 | -0.072 | -0.066 |

The class called every rule it speaks about: the four shared rules gained 0.50 to 0.63 and the six rules
beyond gained between -0.07 and +0.01. Tabular rules were left out of that expectation by registration. One
of them, `paley_duel`, gained +0.434 all the same: its tables gave FULL 0.52, and the invented law gave INV
0.96.

INV is above the oracle on five rules. The oracle is the best single guesser over the whole stream for a
problem taken alone; a tool that has met one rule's law many times can lean toward it early and do better on
that rule while doing worse on others. Over the whole stream the oracle is at 0.841 and INV at 0.638.

**Whole stream, last quarter.** FULL 0.501, INV 0.638, oracle 0.841. Invention closed 40% of the distance
between the tool and the oracle. On the rules of class shared it closed all of it (0.378 to 0.844; oracle
0.820). On the rules beyond it closed none (0.503 to 0.490; oracle 0.854).

## 5. By origin of the rules (not registered)

One outside author declared that it had read this lab's earlier results and asked that its rules be left out
of the primary blind cohort. The registration, fixed before any reply was read, takes every reply, so the
verdicts of section 1 are over all authors. `origin14.py` gives the per-rule expectations again for the two
groups from the same run. It was committed (a736ebb4) 104 seconds after the run started, while the run's log
was still empty, and no output of the run was looked at before the run had finished. Before that it had been
tried on the second rehearsal's output only. Its thresholds are the registered ones. "Held" below is a description, not a registered verdict.

| | authors 1 to 4 (9 rules) | authors 5 and 6 (8 rules) |
|---|---|---|
| classes | 4 shared (1 tabular), 4 beyond (2 tabular), 1 mixed | 2 shared (1 tabular), 6 beyond (2 tabular) |
| H9, at least three shared | 4: held | 2: would fail alone (the threshold was set for all authors together) |
| H10, right term adopted | 3 of 3: held | 1 of 1: held |
| H11, mean gain; through the network | +0.568; +0.567: held | +0.618; +0.612: held (one rule) |
| H12, rules beyond, not tabular | -0.027 over 2: held | -0.029 over 4: held |
| H14, class predicts outcome | 5 of 5: held | 5 of 5: held |
| adopted terms serving the group | 3 | 2 |

No registered verdict depends on the outside authors' rules except H21, which is about them, and the two
whole-stream expectations H15 and H16, which cannot be separated without another run. With the outside
authors' rules left out, the result on the lab's own authors is the same result on three rules.

The outside authors' rules were harder for the tool: 1 of 8 gained, against 4 of 9 of the lab's own authors'
(counting `paley_duel`). The numbers are too small to say that an author of the same model family writes rules
nearer to what the tool's author thought of, and they do not contradict it either.

## 6. The frozen network and the system

The network's weights were never changed. Fed INV in place of FULL it follows: where an invented law is in
charge on the three blind streams, INV is right at 0.614 of 2,935 positions and G14 at 0.612. On the four new
shared rules the gain through the network (+0.578) is the tool's gain (+0.580).

| BLIND3, last quarter | G13 | G14 | P | G13P | G14P |
|---|---:|---:|---:|---:|---:|
| accuracy | 0.495 | 0.633 | 0.207 | 0.490 | 0.628 |
| log loss | 1.839 | 1.337 | 1.850 | 1.520 | 1.191 |

Accuracy where an invented law is in charge differs by stream: 0.982 on BLIND, 0.491 on BLIND2 and 0.502 on
BLIND3, against 0.178, 0.161 and 0.224 for FULL at the same positions and 0.97 or more for the oracle. On the
two later streams a law with an invented term that takes charge inside a problem is right half the time.
Section 7 comes back to this.

## 7. Cost and price

**Steps.** With its searches counted, INV used 1.22 times FULL's trajectory-steps on BLIND2 and 1.25 times on
BLIND3. Its tool steps alone were lower than FULL's (0.71 and 0.76 times): problems that a remembered law
with an invented term solves early are cheap. The searches added 0.51 and 0.50. NULL, which searches and
never adopts, used 2.19 and 2.10 times. In wall time INV took 806 s against 416 s on BLIND2 and 525 s against
249 s on BLIND3.

**Price on what the tool already did well.** On the constant kind, `a x + u` and the rules in the language,
INV was 0.019 below FULL over 331 sequences. By kind the loss was between 0.000 and 0.041: `a x + u` lost
0.041 on BLIND2 and 0.013 on BLIND3, and the two language rules of BLIND2 lost 0.039 and 0.018.

**Price on rules it cannot reach.** This is the part the registration under-described. H12 predicted that
rules beyond one term would move between -0.04 and +0.06, and their mean was -0.028. Four of the 11 new
rules that are not shared lost 0.05 to 0.07 each (`no_backtrack_walk`, `avoid_previous`, `residue_gate`,
`crossed_wires`), and two tabular ones gained 0.05 to 0.07. On BLIND and BLIND2 the rules beyond did not lose
(+0.016 and +0.005 as a class). Across BLIND3 the share of positions where a table is in charge fell from
0.562 with FULL to 0.285 with INV, and the tables held fell from 401 to 249. Part of that fall is the shared
rules leaving the tables for laws, which is the gain. Whether the rest is the loss, and by what route, the
registered analysis does not say. The stored predictions hold, for every position, which mechanism was in
charge, so this can be read without another run; it is post-hoc work and will be labelled so.

## 8. Deviations and disclosures

- **The run.** None. One run, no overrides, no crashed step, no step repeated. The TEST streams were generated
  once. Hash of the predictions file: `results/test14.sha256`.
- **Authors.** No author was replaced, no rule was edited, no line was added to any file beyond the registered
  `import numpy as np`, and no author was added (17 rules were kept; the registration adds one below six).
  The four fresh authors' replies arrived in the order 2, 3, 1, 4; the numbering is the order in which they
  were started, as registered.
- **An author's request not followed.** One outside author asked to be left out of the primary cohort. The
  registration fixed the rule for outside replies before any was read, and it was followed. Section 5 gives the
  split.
- **`origin14.py` is not registered.** It was written after the rules had been read and hashed, and committed
  104 seconds after the run had started, before any outcome had been looked at (section 5).
- **Both outside authors had read this lab's earlier public results**, and one had seen the other's rules.
  Their declarations are in `blind3/AUTHORS.md`.
- The identities in section 4's table and the 27% figure were computed after the run, from the rules alone.

## 9. What this says about the owner's questions

- **Can a system notice that its ways of thinking are not enough, and build a new one?** Here, in a small
  exact world, yes. The pile of problems the tool cannot solve is the signal. A term is adopted only when one
  candidate explains many unsolved problems far better than chance, and a shuffled control with the same
  search adopted nothing in 35 searches. The terms adopted on rules nobody at the lab had seen were all
  right.
- **Does the rest of the system have to be retrained?** No. The network's weights are those of ARC-08. It
  followed laws written in terms that did not exist when it was trained, to within 0.002 in accuracy.
- **Where does it stop?** At rules that need more than one new term, or a term longer than the candidates:
  10 of the 17 new rules. For those the tool is no better off, and on some it is a little worse off, for
  having a larger language. A richer language is not free.
- **Smaller model, better architecture.** The plain network is right 21% of the time on the new rules. The
  same network with the inventing tool is right 63% of the time, and the oracle 84%.

## 10. Limits

- A toy with exact answers. What should carry over is the pattern, not the numbers.
- The blind test's positive result is four rules, two of which are one idea with two conventions. The brief
  names the operators the candidates are built from, so the authors wrote in the tool's vocabulary. The test
  is whether what they wrote was short and separable enough, and for 11 of 17 rules it was not.
- The fresh authors are instances of the model family that wrote the tool, and they converged on a handful of
  ideas. Outside authors' rules were reached less often (1 of 8).
- A tool that adopts a term on evidence can adopt a wrong one. None was adopted here; the second rehearsal
  adopted one wrong term in 14 on BLIND2. The threshold's bound holds only under the two term-free
  descriptions of the registration.
- One stream length, one mixture, about 200 sightings of each kind. With fewer the evidence would pass the
  threshold later or not at all.
- The cost on rules beyond reach is measured and not explained (section 7).
- H13 was not tested: no new rule was of class split.

## 11. Files

- `PREREG.md`, `FREEZE.sha256`: the registration and the hashes of its code.
- `blind3/`: the six authors' files, `AUTHORS.md`, `BLIND3.sha256`.
- `results/score14.txt`: every table and verdict. `results/analysis14.json`: the numbers behind them.
- `results/origin14.txt`: the split by origin (`origin14.py`, not registered).
- `results/run14_log.txt`, `build14_log.txt`, `check14_log.txt`, `analyse14_log.txt`: the run.
- `results/test14.sha256`: hash of the stored predictions (185 MB, not committed).

## 12. Post-hoc 1: by what route invention costs accuracy (added after the run; not registered)

Section 7 left a cost without a mechanism. `posthoc1/posthoc1.py` reads the stored predictions of the registered
run, which record for every position and both tools whether a table was in charge, whether remembered laws
held more than half of the weight on the first rung, and the rung. It runs no tool. The script and eight
expectations were committed (35cfb9ad) before it was run on those predictions; it had been tried on the second
rehearsal's predictions only to see that it ran, and its tables there were not read. Run once, exit 0
(`posthoc1/posthoc1_run_log.txt`). Every number below is from `posthoc1/posthoc1_log.txt` or
`posthoc1/posthoc1.json`.

Each scored position gets one route: **memory** (remembered laws are in charge in the new tool), **invented**
(a law with an invented term, found inside the problem, is in charge), **tables** (the new tool's table is in
charge, or the old tool's was and the new tool has neither of the first two in its place), or **rest**. A
route's net is positions where the new tool is right minus positions where the old one is.

**All eight expectations held.** Their priors summed to 5.3.

| | Expectation | Result | Prior | |
|---|---|---|---:|---|
| E1 | The script reproduces the registered per-rule gains to 0.0005 | largest difference 0 on both streams | 0.97 | held |
| E2 | Four losers: the invented route's net is no worse than -25 positions | -1, over 44 positions | 0.85 | held |
| E3 | Four losers: the memory route has the most negative net | memory -156, tables -87, rest -10, invented -1 | 0.55 | held |
| E4 | `avoid_previous` alone: memory most negative | memory -41, tables -30, rest -6, invented +2 | 0.60 | held |
| E5 | Four losers: more than half of the loss on positions 3 to 10 | -139 of -254 (55%) | 0.55 | held, narrowly |
| E6 | `residue_gate` alone: tables most negative | tables -42, memory -32 | 0.50 | held |
| E7 | BLIND2, easy kinds and language rules: memory most negative | memory -110 of -118 | 0.65 | held |
| E8 | The two tabular rules that gained: more than half of each gain on the tables route | +75 of +84; +56 of +61 | 0.60 | held |

**What it shows.**

- **The cost is paid in recall.** On the four rules that lost most, the new tool has remembered laws in charge
  at 31.7% of positions. The old tool has them in charge at 0.4%. No remembered law can explain these rules. At
  those positions the old tool is right 36.7% of the time and the new one 24.6%. That route carries 61% of the
  loss (156 of 254 positions).
- **Over all eleven new rules that are not shared** the net is -180 positions, and the memory route alone is
  -184. Tables net +26: they lose on some rules (`residue_gate` -42, `avoid_previous` -30) and gain on others
  (`cyclic_dominance` +75, `hysteresis_latch` +56). The invented rung is -6 over 75 positions: laws with an
  invented term that are found inside a problem are rare and nearly harmless.
- **The same route pays the gain.** On the six shared rules remembered laws are in charge at 93.3% of
  positions and that route carries +2,882 of the +2,923. Memory is where invention pays and where it costs.
- **It costs only where the old tool had something to lose.** On BLIND2 the rules beyond, not tabular, have
  remembered laws in charge at 37% of positions with the new tool and the net there is -1 of 1,591: the old
  tool was at 18% on those positions. On BLIND2's easy kinds and language rules the old tool was at 83% on
  them, and the route costs 110 of the 118 positions lost.

**A reading, not tested.** The tool corrects for the number of candidates when it adopts a term: that is what
the threshold is. It makes no such correction when it lets a remembered law take charge of a problem. The new
tool ends the stream with 56 remembered laws where the old one has 4. With that many, some law survives the
first observed states of a problem it does not govern by chance alone, and while it survives it holds the
first rung. The old tool would have predicted `x + u`, or reached a table sooner. If that is right, the price
of a larger language grows with the number of laws remembered, not with the number of candidates searched,
and the repair belongs in recall: a remembered law should have to survive enough observed states for its
survival to be unlikely among as many laws as are remembered.

**Limits.**

- The routes say which mechanism was in charge where accuracy changed. They do not show that switching the
  mechanism off would remove the loss. Only a replay would.
- The four rules were picked for having lost. Per problem, the new tool did worse on 115, better on 51 and the
  same on 28 of their 194 problems. Over all eleven rules that are not shared it is 239 worse, 204 better, 99
  the same, and a sign test does not separate that from no difference (p = 0.11, assuming independent
  problems, which a learning stream does not give). The cost is real on the rules where the old tool was good
  and absent on the others.
- The record does not say which remembered law was in charge.
- How large the repair's own cost would be is not known: a law made to wait before it takes charge also waits
  on the problems it does govern. On these numbers the most a perfect repair could return is 184 positions in
  19,950, under 0.01 of accuracy on the whole stream.

## 13. Post-hoc 2 and three corrections after an outside review of section 12 (added later; not registered)

An outside reviewer read sections 1 to 12 and the post-hoc script, checked that the routes partition the scored
positions, and raised three points. All three are taken. The text above is left as it was; this section
corrects it. `posthoc2/posthoc2.py` and five expectations were committed (ad3da5d8) before the script was run;
it reads the stored predictions and runs no tool. Run once, exit 0. Numbers are from `posthoc2/posthoc2_log.txt`.

**Correction 1: 184 positions is a net deficit, not the most a repair could return.** Section 12's last limit
says "the most a perfect repair could return is 184 positions in 19,950". That sentence is withdrawn. A net
subtracts the positions the new tool won from those it lost. Counted separately, for the last quarter of the
new blind stream:

| group, route | positions | both right | lost (old right, new wrong) | won (old wrong, new right) | net |
|---|---:|---:|---:|---:|---:|
| eleven rules not shared, memory | 3,020 | 507 | 455 | 271 | -184 |
| eleven rules not shared, tables | 6,956 | 3,368 | 719 | 745 | +26 |
| eleven rules not shared, all routes | 11,382 | 4,342 | 1,233 | 1,053 | -180 |
| four losers, memory | 1,293 | 223 | 251 | 95 | -156 |
| four losers, tables | 1,928 | 408 | 328 | 241 | -87 |
| six rules shared, memory | 5,861 | 2,188 | 85 | 2,967 | +2,882 |
| whole stream, all routes | 19,950 | 8,604 | 1,395 | 4,122 | +2,727 |

A repair that undid every loss on the memory route and kept every win there would return 455 positions, 0.023
of the last quarter, two and a half times the net. That is still not a bound: a repair that changes what the
tool remembers changes later positions on every route. What a repair would return is not measured here, and
only a replay would measure it.

**What the gross counts add to section 12.** "The cost is paid in recall" is a statement about nets, and it
should be read that way. On the tables route more positions moved than on the memory route (719 lost and 745
won on the eleven rules; 328 lost and 241 won on the four losers), but they moved both ways and nearly cancel.
On the memory route the losses are not offset: 455 against 271 on the eleven rules, 251 against 95 on the four
losers. The memory route is where the change has a direction. It is not where most positions changed.

| | Expectation | Result | Prior | |
|---|---|---|---:|---|
| P1 | Reproduces post-hoc 1's counts and nets exactly | largest difference 0 | 0.97 | held |
| P2 | Lost positions (eleven rules, memory) at least twice the net: at least 368 | 455 | 0.70 | held |
| P3 | The same count under 600 | 455 | 0.60 | held |
| P4 | Four losers, memory: lost at least twice won | 251 against 95 | 0.45 | held |
| P5 | Outside authors: exactly four of eight rules with a gain above 0, exactly one at 0.15 or more | 4 and 1 | 0.85 | held |

The expectations file gave a guess for the first row before the run: about 480 lost, about 300 won, 450 to 500
both right. P5 restates a count the reviewer had already given and tests only that the script agrees with it.

**Correction 2: "1 of 8 gained" needs its threshold.** Sections 5 and 10 say that 1 of 8 of the outside
authors' rules gained. The count is of gains of at least 0.15, the registered threshold of H21. By threshold:

| registered gain | authors 1 to 4 (9 rules) | authors 5 and 6 (8 rules) |
|---|---:|---:|
| above 0 | 6 | 4 |
| at least 0.05 | 5 | 3 |
| at least 0.15 | 4 | 1 |

**Correction 3: what the table of section 5 does not show.** It scores the lab's own authors' rules inside the
one mixed stream, in which the tool had also met the outside authors' problems, adopted terms from them and
remembered laws from them. It does not show what the tool would do on the lab's own authors' rules with the
outside authors' problems removed. Section 5 says this of the two whole-stream expectations; it holds for
every row. Only another run on a stream without those problems would separate them.

**Two things recorded from the shared channel.**

- The outside reviewer gave a forecast for `avoid_previous` before opening section 12: the tables route, with
  probability 0.55, and stated that the forecast was exposed to this lab's own (memory, 0.60) and was not an
  independent blind prediction. The outcome was memory -41, tables -30. In gross terms the two routes are
  closer than the nets suggest: memory lost 68 and won 27, tables lost 90 and won 60.
- The outside author of `flip_on_rise`, asked whether it had seen any rule that uses the direction of the last
  move before writing it, answered no: none of the eight earlier rules it had read compares x with y, and the
  nearest thing was the momentum entry in the brief's list of used ideas, which uses the size of the last move
  and not its direction. Three of this lab's fresh authors wrote the mirror of that rule independently.

**Files.** `posthoc2/EXPECT.md`, `posthoc2/posthoc2.py` (committed before the run), `posthoc2/posthoc2.json`,
`posthoc2/posthoc2_log.txt`, `posthoc2/posthoc2_run_log.txt`.

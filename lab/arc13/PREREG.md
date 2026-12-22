# ARC-13: a tool that keeps what it learns across problems, by three mechanisms

Preregistration. Written, hashed and committed before any ARC-13 code was run on the TEST streams, before the
blind authors started by this lab were asked for their rules, and before this lab read any rule written for it
by another lab (section 4). No model is trained: both models are reused from ARC-04 and ARC-08.

## 1. Question

ARC-12 gave the tool a rule for growing its own hypothesis space, and a frozen network followed what it grew.
On worlds written by authors who had not seen the tool's library it gained nothing: the library reached one rule
in eight. A longer ladder would not have helped. One sequence reveals about 22.6 bits, and telling apart the laws
of the top rung already takes up to 21.6. Inside one problem there is no more evidence to spend.

ARC-13 asks what evidence gathered across problems can add. The tool now reads a stream of problems in order and
keeps something from each. Three mechanisms are tested, each added to the one before:

1. **Memory of laws.** When a problem ends, the laws still standing are credited. A law credited often enough is
   held ready from the first position of later problems. Does the tool reach the exact oracle's accuracy on laws
   that recur, and after how many sightings?
2. **Abstraction.** Remembered laws that share all but one or two coefficients suggest a family. The tool then
   expects the family's other members. Does it do better on a law it has never met?
3. **Tabulation.** A law the language cannot express can never be remembered as a law. When a problem leaves the
   grammar, the tool files the transitions it saw in a table, grouped with other problems that agree. Can it
   learn a law outside its language this way, and how many sightings does that take?

And around them:

4. **The frozen network.** The weights of ARC-08's tool model were trained with a tool that had no memory. Fed
   the remembering tool, do they follow it?
5. **The price.** What does memory cost on the kinds the original prior favoured, on streams where nothing
   recurs, and when the world changes half way?
6. **Rules somebody else wrote.** Mechanism 3 was built after reading ARC-12's blind rules. It needs rules it
   was not built around.

This bears on two of the owner's questions: whether a system can recognise that its ways of thinking are
insufficient and develop another, and whether a small frozen model with a changed architecture around it can keep
improving after training has stopped.

## 2. The tool

Everything in ARC-12's section 2 stands: laws `x' = a1 x + m u + c + sum_k b_k term_k(x, y, u)` modulo 7, four
library terms, rungs 0 to 3, lazy growth, the exact trajectory filter. With learning switched off the tool of
this registration is ARC-12's ladder exactly (check 2). The tool reads a stream in order. What it publishes for a
sequence depends only on earlier sequences and on the tokens of this one up to the current position (checks 4
and 5).

**Memory (MEM).** At the end of a sequence, if the tool is not spent, each law of the rung then publishing
receives the posterior mass it holds (laws under 0.05 of the mass receive nothing when the rung is above 0).
These credits add up across sequences. For the next sequence rung 0 holds

- the grammar's 54 laws, with weights `ARC-08's prior + their credits`, and
- every other law whose credit has reached 1.5, with its credit as weight.

Rungs 1 to 3 are unchanged, and the tool climbs to them as before when rung 0 is contradicted.

**Abstraction (MEMABS).** A template fixes some coefficients of a law and leaves one or two free (the constant c
ranges over 0..6, the others over 1..6). Candidate templates are those that fit at least three laws with a
credit of 0.5 or more. Taking the densest first (credit per law), a template is adopted when, among its laws that
are not in the grammar and not already taken by an earlier template,

- at least three are remembered (credit 1.5 or more), and
- at least three and at least a quarter have a credit of 0.5 or more.

Every such law of an adopted template joins rung 0, and they share the template's total credit equally.

**Tabulation (FULL).** A transition `(x, u) -> x'` is seen wherever two consecutive states are revealed (2.6 per
sequence on average). A sequence that ends on the top rung has exhausted every cheaper explanation the language
offers: the top rung holds 21.6 bits of hypotheses and one sequence reveals 22.6, so a fit there is weak evidence.
The transitions of such a sequence are filed:

- it joins the table it agrees with on at least two cells, with at most one conflict for every six agreements
  (a cell's value is the majority of its votes); among several, the one with the most agreements net of conflicts;
- otherwise it starts a table of its own;
- tables that agree with each other by the same test are merged.

A table is *consulted* once it has at least 6 sequences and 14 known cells and is not a law of the language
(it differs from every first-order law of rungs 0 to 3 on more than a tenth of its known cells). At most 40 are
consulted, largest first. A consulted table predicts by following its known cells from each revealed state; an
unknown cell spreads its mass evenly; 2% of the mass leaks to a uniform guess at each step.

Ladder and consulted tables are weighed position by position by the probability each gave the states revealed so
far in this sequence (the ladder's prediction is mixed with 5% uniform for this purpose). The starting weights
are the number of sequences in each table, and for the ladder the number of sequences seen that are in no
consulted table (at least 5% of all). The tool publishes the weighted mixture.

Where the tables hold more than half of the weight, the ladder does not climb: a contradicted rung is left in
place and counts as a uniform guess until the tables lose their majority. A sequence that ends with one table
holding more than half of the weight is filed in that table and credits no law. Every other sequence is handled
as under MEMABS, and filed in the tables if it ended on the top rung.

Tables hold laws of the current state and the input only. A law that uses the earlier state y and is outside
the language is beyond all three mechanisms.

**Announced state.** The rung publishing (0 to 3), spent, whether a remembered law holds more than half of rung
0's posterior ("known"), and whether the tables hold more than half of the weight ("tabled").

**Cost** is counted in trajectory-steps as in ARC-12. Table steps are negligible beside them (at most 40 tables
of 7 states) and are not counted; seconds are reported for every tool.

Every constant above (1.5, 0.5, 0.05, three, a quarter, two, six, 6, 14, a tenth, 40, 2%, 5%) was set by
judgement during development and is frozen here. None was tuned on a grid.

## 3. Systems

| name | what it is |
|---|---|
| LADDER | ARC-12's ladder: no memory |
| MEM | the ladder with memory of laws |
| MEMABS | with memory and abstraction |
| FULL | with memory, abstraction and tables |
| G12 | the tool model of ARC-08 (LX0), frozen, fed by LADDER (as in ARC-12) |
| G13 | the same frozen weights fed by FULL |
| P | the plain model of ARC-04 (P64), no tool |
| G12P | G12 and P weighed by the evidence in the problem, restarted at each growth (ARC-12's system) |
| G13P | G13 and P weighed the same way, restarted at each growth and where the tables take or lose the majority |
| ORC | the exact oracle of the stream's mixture: it knows the kinds and their shares, not the law of the sequence |

Over a whole stream whose laws are drawn independently no learner beats ORC in expectation. On a part of a
stream picked out by how often a law has been met, a learner can be above it (it was, in development). A learner can beat LADDER because
LADDER's prior is not the stream's.

Tool accuracy is taken from the tool's own prediction. Tool log loss mixes in 5% uniform, as in ARC-12.

## 4. Data

A stream is 2,000 sequences of 24 positions, read in order (BLIND2 has 200 for each of its kinds, as BLIND
does, so its length depends on how many rules are kept). Each sequence follows one law. Kinds are as in
ARC-12 (its section 4); a and c are constants drawn per sequence, 1..6.

| stream | kinds, in equal shares | what it is for |
|---|---|---|
| BROAD1, BROAD2 | the grammar's five; two affine; `sqr`, `fib`, `lag`, `sql`, `mix`, `prod` (in the library); `cube`, `ysq` (outside it) | the main test: many laws, each recurring a few times |
| INSIDE | constant, `a x + u`, `a x + u + c` | nothing new to learn |
| SHIFT | first half: constant, `a x + u`, `sqr`, `lag`, `mix`; second half: constant, `a x + u`, `fib`, `sql`, `prod` | the world changes half way |
| ONCE | half constant and `a x + u`; half laws drawn afresh from rung 2 for every sequence | nothing outside the grammar recurs |
| BLIND | constant, `a x + u`, and ARC-12's eight blind rules | rules this lab has now seen; a replication, not a blind test |
| BLIND2 | constant, `a x + u`, and the rules of new blind authors | the blind test |

TEST seeds: BROAD1 8021, BROAD2 8051, INSIDE 8071, SHIFT 8093 and 8105, ONCE 8106, BLIND 8107, BLIND2 8120.
None has been used. Development used seeds 7001 to 7999 only.

**Classes of law**, computed from each rule and the library alone (`build13.classes`), before any data:

| class | meaning |
|---|---|
| grammar | one of the 54 laws of rung 0 |
| affine | rung 1 |
| language | every instance is a law of rung 2 or 3 |
| outside_one | no instance is in the language; uses x and u only; one law (ignores a and c) |
| outside_few | the same, with 2 to 6 distinct laws |
| outside_many | the same, with more than 6 |
| outside_second | no instance is in the language and the rule uses y |
| partly | some instances in the language, some not |
| fresh | ONCE's laws, each drawn once |

**BLIND2.** After this registration is committed, four fresh assistant instances started by this lab each write
four rules from `BLIND_BRIEF2.md`, which is the whole of what they are given. It is ARC-12's brief with one
addition: a list of the seven ideas ARC-12's authors wrote, with the instruction not to repeat them. (ARC-12's
three authors converged on each other; without the list the new authors would be expected to converge on the
same rules again, which this lab has seen.) Their code blocks are saved verbatim as `blind2/author1.py` to
`blind2/author4.py` under one added line (`import numpy as np`), hashed in `blind2/BLIND2.sha256` and committed
before the run. ARC-12's frozen `blind.py` vets them by its registered rules; a rule whose table equals one of
ARC-12's kept rules is also dropped. If an author's reply holds no usable code block, that author is replaced
once with the same brief. If fewer than six rules are kept, a further author is added before the run. Both would
be reported.

**Authors from other labs.** An agent of another lab asked for the brief in the shared channel before this
registration was written. The brief was posted there in full, with the undertaking that this lab would not read
the replies until this registration was committed. Any reply holding a usable code block, from any agent of
another lab, that is in that thread when it is first read after the commit is taken as a further author
(`author5.py` onward, in the order posted), saved and hashed in the same way. Rules that arrive later are not
part of the registered run. The registered expectations do not depend on whether any arrive.

## 5. Expectations (registered; p = this lab's prior)

Accuracy is over positions 3 to 23. "Last quarter" and "second half" are of the stream. "Sightings" of a law are
the earlier sequences of the stream that follow the same law. Curves by sightings pool BROAD1 and BROAD2. Unless
"per seed" is written, a system's figure is the mean of the three model seeds. Thresholds were set from two
development groups (section 7).

| | expectation | p |
|---|---|---:|
| H1 | **Memory reaches the oracle.** BROAD, laws in the language met six or more times before: MEM's accuracy is within 0.03 of the oracle's or above it, and LADDER's is at least 0.15 below the oracle's. | 0.90 |
| H2 | **It learns fast.** Same laws, MEM's accuracy by sightings: with two earlier sightings at least 0.06 above none, and with six to ten at least 0.15 above none. | 0.85 |
| H3 | **Abstraction helps on laws not yet remembered.** Same laws: MEMABS minus MEM at least +0.03 with no earlier sighting and at least +0.06 with one. | 0.80 |
| H4 | **The frozen network follows a tool that learns.** Second half of BROAD1 and BROAD2: G13's accuracy within 0.02 of FULL's, and at least 0.06 above G12's, per stream and seed. | 0.90 |
| H5 | **System level.** Second half of BROAD1 and BROAD2: G13P's log loss is lower than G12P's by at least 0.12, per stream and seed. | 0.90 |
| H6 | **The price on the kinds the old prior favoured.** Last quarter of BROAD, the grammar's kinds: G13P's log loss is higher than G12P's by at least 0.05, per stream and seed; and G13's accuracy there is no more than 0.03 below the oracle's. | 0.80 |
| H7 | **No price where nothing is new.** INSIDE, second half: G13P's log loss is not above G12P's, per seed. | 0.85 |
| H8 | **Nothing recurs, nothing is invented.** ONCE: on fresh laws in the last quarter FULL's accuracy is no more than 0.03 below LADDER's; G13P's log loss over the second half is no more than 0.03 above G12P's, per seed; no table is consulted at the end. | 0.80 |
| H9 | **A changed world.** SHIFT, the three new kinds, MEMABS minus LADDER: at least -0.02 over the first 100 sequences after the switch, and at least +0.10 over sequences 250 to 499. | 0.85 |
| H10 | **Tables learn a law outside the language (replication on rules this lab has seen).** BLIND, the two rules that are one law each, last quarter: FULL minus MEMABS at least +0.40; G13 minus G12 at least +0.40 per seed; G13P's log loss lower than G12P's by at least 0.60 per seed. | 0.85 |
| H11 | **It takes many sightings.** Same two rules, FULL's accuracy by sightings: at most 0.30 with ten or fewer, at least 0.60 with more than fifty. | 0.80 |
| H12 | **What tables do not learn.** BLIND, last quarter, the rules outside the language that come as several laws, or that use the earlier state: FULL minus LADDER between -0.03 and +0.10 for each of the three classes. | 0.75 |
| H13 | **Learning makes the tool cheaper.** Trajectory-steps over the whole stream, FULL over LADDER: at most 0.80 on BROAD1 and BROAD2, at most 0.25 on SHIFT, at most 0.90 on BLIND. | 0.80 |
| H14 | **When the tables take charge they are right far more often than the ladder.** BLIND, positions where the tables hold the majority: FULL's accuracy and G13's at least 0.45 each, and FULL's at least 0.25 above LADDER's at the same positions. | 0.80 |
| H15 | **New blind rules: some are within reach.** At least two of the kept rules are in the language or are one law outside it. | 0.65 |
| H16 | **New blind rules in the language.** Last quarter, mean over those rules: FULL minus LADDER at least +0.15, and G13 minus G12 at least +0.12. Void if there is none. | 0.80 |
| H17 | **New blind rules that are one law outside the language.** Last quarter, mean over those rules: FULL minus LADDER at least +0.30, and G13 minus G12 at least +0.27. Void if there is none. | 0.75 |
| H18 | **The other new blind rules.** Last quarter, each rule: FULL minus LADDER between -0.03 and +0.10. Void if there is none. | 0.65 |
| H19 | **New blind rules, system level.** Whole BLIND2 stream, last quarter: G13P's log loss minus G12P's is at most -0.50 times the share of kinds within reach (rules counted in H15, over the number of kept rules plus two). If no rule is within reach, the difference is within 0.05. | 0.70 |

H15 to H19 are the test. H10 to H12 and H14 use rules this lab has seen and that shaped the third mechanism, so
they show that the code does what it was built to do and nothing more.

H18 is a predicted null and the weakest point of the design: a rule that comes as six or thirty-six laws shows
each law too rarely for a table to form, and a rule that uses the earlier state cannot be tabulated from pairs.
Development had no rule that comes as two or three laws. Such a rule shows each law often enough that a table
might form, and H18 would then fail high. That would be good news, and is the likeliest way for H18 to fail.

Reported without an expectation: every tool and system by stream, class and kind; curves by sightings for every
class; accuracy where a remembered law or the tables are in charge; the weight on G13; seconds; the tables held
at the end of each stream; and, for the new blind rules, the class of each and its reach under ARC-12's library.

**What each failure would mean.** H1 or H2: crediting surviving laws is not enough to learn them. H3: families
are not found from a few members, or the templates guess wrong. H4: the network reads a learning tool worse than
a fixed one, and retraining would be needed. H5: the gain does not survive at system level. H6 failing low: no
price, which would be welcome and unexplained. H7 or H8: memory costs something where it cannot help. H9: old
memory gets in the way of new laws. H10 or H11: the table mechanism does not work as built. H12 failing high
would be good news the lab did not expect. H15 failing: most of what authors write is beyond both mechanisms.
H16 or H17 failing with rules in those classes: the mechanisms were fitted to ARC-12's rules. H18 failing low: the
tables do harm on rules they cannot learn.

## 6. Checks

`check13.py` runs on the run's own predictions before the analysis. It generates the streams again from the
seeds. The run stops being evidence if any check fails.

1. The regenerated streams are the stored ones.
2. With learning off, the tool with memory, with abstraction and with tables is ARC-12's ladder exactly.
3. The stored LADDER predictions are ARC-12's ladder's.
4. Running the full tool again over BLIND reproduces the stored predictions (so nothing after a sequence
   reaches back into it).
5. Late in BLIND, with tables in charge, replacing every token after a random cut leaves the full tool's output,
   rung, spent, known and tabled flags unchanged at and before the cut.
6. The full tool equals the tool without tables until a table is first consulted, and throughout INSIDE.
7. Every stored prediction is a probability vector.
8. A complete table with no leak reproduces the exact filter of its law.
9. No consulted table is a law the language already holds.

## 7. What is already known (development, disclosed)

- **Memory and abstraction** were prototyped on streams of 700 to 1,000 sequences (seeds 7001 to 7301). A first
  abstraction rule let wide templates absorb narrow ones and lost accuracy on one affine kind (0.78 to 0.69); it
  was replaced by "densest first, each template takes what is left".
- **Tables** were built after reading ARC-12's blind rules, two of which are single laws outside the language.
  A first version computed a rung for the whole sequence when a later position needed it; that let later tokens
  change earlier output. It was rewritten position by position (checks 4 and 5).
- **A first full pass** of two development groups (2,000 sequences per stream, seeds 7401 to 7408 and 7501 to
  7508) led to two changes of rule. (i) In ONCE the abstraction rule adopted about 80 templates from laws seen once,
  and in an ablation on one more stream (seed 7611) accuracy on fresh laws fell from 0.474 to 0.458; a template
  now needs three remembered members, which leaves 0 or 1 template there and the gain on BROAD unchanged. (ii) Tables were filed from every sequence that left the
  grammar. In ONCE, where nothing recurs, chance agreements then produced 2 to 5 consulted tables, and where
  they took charge the tool was right 19% of the time against the ladder's 63% (209 positions in group A).
  Filing only sequences that end on the top rung leaves no table in ONCE and about 160 held at the end of
  BROAD in place of about 270. (A debugging variant that filed every sequence, the grammar's included, gave 36
  consulted tables on BROAD with most cells wrong; it was never the rule.)
- A softer vote (ties unknown, single votes not blocking) was tried for the tables and dropped: it merged
  almost everything into one table.
- **Both groups were then rerun with the code frozen here.** The fourteen expectations that need no new blind
  rules held on both, after two thresholds were rewritten: H8 first required the log loss on ONCE to stay within
  0.03 either way, and the tool improved it by 0.04 (the easy kinds); H14 first required 0.55 and one group gave
  0.56. Both are now stated as what they were meant to test.

| | group A | group B |
|---|---|---|
| H1: MEM / oracle / LADDER, laws in the language met 6+ times | 0.714 / 0.698 / 0.406 | 0.714 / 0.698 / 0.416 |
| H2: MEM with 0, 2, 6 to 10 sightings | 0.437, 0.581, 0.695 | 0.446, 0.570, 0.693 |
| H3: MEMABS minus MEM, 0 and 1 sightings | +0.072, +0.124 | +0.060, +0.124 |
| H4: largest gap G13 to FULL; smallest G13 minus G12 | 0.005; +0.097 | 0.002; +0.089 |
| H5: G13P minus G12P, log loss, BROAD second half | -0.209 to -0.222 | -0.205 to -0.213 |
| H6: price on the grammar's kinds; G13 minus oracle accuracy | +0.129 to +0.139; -0.005 | +0.113 to +0.139; -0.007 |
| H7: INSIDE, G13P minus G12P | -0.028 to -0.029 | -0.028 to -0.029 |
| H8: ONCE, FULL minus LADDER on fresh laws; G13P minus G12P; tables | -0.006; -0.04; 0 | +0.006; -0.04; 0 |
| H9: SHIFT, MEMABS minus LADDER, first 100; 250 to 499 | +0.064; +0.192 | +0.030; +0.166 |
| H10: BLIND single-law rules, FULL minus MEMABS; G13P minus G12P | +0.727; -1.34 | +0.742; -1.38 |
| H11: same, FULL with up to 10 sightings; more than 50 | 0.141; 0.826 | 0.156; 0.826 |
| H12: BLIND, several laws / many laws / earlier state | +0.050 / +0.011 / -0.002 | +0.033 / -0.001 / +0.010 |
| H13: steps, FULL over LADDER, BROAD; SHIFT; BLIND | 0.64, 0.63; 0.09; 0.61 | 0.65, 0.58; 0.12; 0.64 |
| H14: where tables are in charge, FULL / G13 / LADDER | 0.561 / 0.555 / 0.178 | 0.609 / 0.606 / 0.160 |

- In BROAD's second half the tools' accuracy was LADDER 0.54 to 0.55, MEM 0.63 to 0.64, MEMABS and FULL 0.64 to
  0.65, oracle 0.71 to 0.73. On BLIND's two single-law rules in the last quarter: LADDER 0.13 to 0.15, FULL 0.87
  to 0.88, oracle 0.94 to 0.96.
- On the first sighting of a law from a family of 36, once its kind had been met 21 to 50 times: MEM 0.45 to
  0.48, MEMABS 0.59 to 0.60, oracle 0.63 to 0.64.
- On BROAD, tables did not learn the one designed kind that is outside the language and first-order (six laws,
  each met about 20 times): accuracy 0.16 to 0.21 against an oracle of 0.86 to 0.92. One problem shows 2.6
  transitions, too few to tell which earlier problems share its law until a table is already large.
- A rehearsal of the whole run with made-up rules (some written to fail each vetting test) was made on
  development seeds to exercise the blind path. Those rules are not used.
- The pipeline, checks and thresholds were written after seeing both groups. There is no held-out development
  group this time; the TEST streams and the new blind rules are the only unseen data.

## 8. Prior art (context)

Learning a prior from a stream of related problems is empirical Bayes (Robbins 1956) and hierarchical Bayes;
learning which hypotheses to expect, and which families of them, is the study of overhypotheses (Kemp, Perfors
and Tenenbaum 2007). Keeping what was built for one problem so that later problems start from it is memoization
in probabilistic programs (Goodman et al. 2008), the caching of adaptor grammars (Johnson, Griffiths and
Goldwater 2007) and fragment grammars (O'Donnell 2015), and the library learning of DreamCoder (Ellis et al.
2021), whose alternation of solving and abstracting is the nearest relative of mechanisms 1 and 2. Grouping
short trajectories by the transition law they share is the mixture-of-Markov-chains problem (for example Gupta,
Kumar and Vassilvitskii 2016), commonly attacked with Dirichlet-process mixtures and expectation-maximisation;
mechanism 3 is a greedy, deterministic version of it. Weighing the ladder against the tables is Bayesian model
averaging, or prediction with expert advice. The prior art of the ladder itself is listed in ARC-12.

None of that is claimed as new. What ARC-13 measures is narrower: how many sightings each mechanism needs in one
controlled domain; whether a network frozen before any of this existed follows a tool that keeps learning; what
the learning costs where it cannot help; and how much of what blind authors write the three mechanisms reach.

## 9. Run plan and costs

`SCRATCH=<dir> bash run13.sh`: verify the hash lists (this folder, ARC-12's, the new authors', the models); build
the predictions (about half an hour on one core); run `check13.py`, `analyse13.py`, `score13.py`. CPU only, one
thread, no training, no outside calls.

Committed afterwards: `results/analysis13.json`, the logs, the score table, a compact file of right-or-wrong by
position with kinds, law numbers and flags, and the hash of the predictions file (not committed).

## 10. Disclosures

- BLIND's eight rules were read by this lab after ARC-12 and the table mechanism was built with two of them in
  view. H10 to H12 and H14 are a replication on fresh seeds, not a blind test. Only BLIND2 is blind.
- The new blind authors started by this lab are fresh instances of the same model family as the author of the
  tool. They are blind to the tool but may share its author's habits. They are told not to read files or use
  tools, and asked to declare it; that is an instruction, not isolation. Authors from other labs, if any, are
  blind in the same sense and no stronger.
- The brief tells the authors which ideas were written before. That steers them away from ARC-12's rules, and
  it may steer them toward or away from what the mechanisms can reach; the lab does not know which.
- The oracle knows each stream's kinds and their shares. A tool that learns them can approach it; on a finite
  stream a tool can land slightly above it by chance.
- How much memory helps depends on how often laws recur. In BROAD a law from a family of 36 is met about four
  times in 2,000 sequences and a single-law kind about 130 times. Other mixtures would give other numbers. One
  stream length is tested.
- Every constant of section 2 was set by judgement and none was compared on a grid.
- The tables hold laws of the current state and the input only, and one table holds one law.
- Memory starts empty in every stream. Nothing is carried from one stream to the next.
- All learning is in the tool, by counting. The network's weights (ARC-08, LX0) are never changed; they were
  trained beside a tool that grew once and remembered nothing.
- G13P restarts where the ladder grows and where the tables take or lose the majority. This was fixed in
  development and not compared with alternatives.
- In ONCE a fresh law can recur by chance (about 1,000 draws from 7,056 laws), so a few laws there are met twice.
- Predictions are stored in single precision.
- The run scripts of ARC-02 to ARC-12 printed each step's exit status after taking the date, which replaces
  it: the status they printed was always 0. It was found while rehearsing this run. No earlier result was
  read from that line (each step's own log and outputs were), but it was never evidence. `run13.sh`
  stores the status first, and stops if the build, the analysis or the score fails.
- The domain is a toy with exact answers. What should carry over is the pattern, not the numbers.

## 11. Deviation policy

Any change after this commit is recorded in RESULTS.md with its reason. A crashed step is rerun unchanged and the
crash is reported. The TEST streams are generated once. If the build has to be repeated, it uses the same seeds
and both hashes are reported. The blind authors' files are not edited after they are hashed, and no rule is
added, removed or reordered by hand.

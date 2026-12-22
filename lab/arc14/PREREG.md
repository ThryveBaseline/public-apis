# ARC-14: a tool that invents terms for its own language

Preregistration. Written, hashed and committed before any ARC-14 code was run on the TEST streams, before the
blind authors started by this lab were asked for their rules, and before this lab read any rule written for it
by another lab (section 4). No model is trained: both models are reused from ARC-04 and ARC-08.

## 1. Question

ARC-12 gave the tool a rule for growing its own hypothesis space. ARC-13 let it keep what it learned from one
problem to the next: laws, families of laws, and tables for single laws outside its language. On rules written
by authors who had not seen it, ARC-13 reached 4 of 19, and none of the 8 written by other labs. The class of a
rule, computed from the rule alone, predicted the outcome for all 19.

Every law the tool can write is built from four terms that its author gave it. The fifteen rules out of reach
needed something those four terms cannot say. More memory would not have helped.

ARC-14 asks whether the tool can add to its own language. It keeps the problems it could not solve. From time
to time it searches a space of short programs for a term that would explain many of those problems at once.
It does not know which problems belong together, so the evidence is pooled over all of them. A term that
passes a fixed threshold is adopted: the tool can then write laws with it, and memory, abstraction, tables and
the frozen network treat those laws like any others.

1. **Does it find the right term?** On streams where one term is planted, and on rules whose missing term is
   known.
2. **Does it invent nothing when there is nothing to invent?** On streams inside the language, on streams of
   laws that never recur, and with every candidate replaced by a shuffled copy of itself.
3. **Can the outcome be predicted from the rule alone?** A rule either needs one term from the candidate space,
   or several, or something the space does not hold.
4. **The frozen network.** Its weights were fixed before any of this existed. Does it follow laws written in a
   term the tool invented during the stream?
5. **The price.** What does the search cost, and what does it cost on problems that never needed it?
6. **Rules somebody else wrote.** The candidate space was designed after reading the rules of ARC-12 and
   ARC-13. It needs rules it was not designed around.

This bears on three of the owner's questions: whether a system can recognise that its ways of thinking are
insufficient and develop another; whether a system can change its own architecture to suit the problems in
front of it; and whether a small frozen model with a changed architecture around it can keep improving after
training has stopped.

## 2. The tool

Everything in ARC-13's section 2 stands. Until a term is adopted, the tool of this registration is ARC-13's
full tool bit for bit (check C2). What it publishes for a sequence depends only on earlier sequences and on the
tokens of this one up to the current position (check C8).

**Unsolved problems.** A sequence is unsolved if it ends with the ladder on its top rung and no table in
charge. The tool keeps the inputs and revealed states of the last 1,500 unsolved sequences.

**Candidate terms** (`enum14.py`). A candidate is a function h(x, y, u), stored as its table of 343 values
modulo 7. The candidates are every expression built from x, y, u and the constants 1 to 7 with at most two of
the operators `+ - * ** % //` and the comparisons `>= > ==` (a comparison is 1 or 0); every
`where(c, e1, e2)` with c a comparison of two atoms and e1, e2 each an atom or a sum or difference of two
atoms; and every such comparison times an expression with one operator. Those are the operators the blind
authors' brief allows. Two expressions are one candidate if their tables differ only by a multiple and by
`k1 x + k2 u + k3`; the shortest expression names it. There are 18,765 candidates, 2,813 of which do not use y.
The hash of their tables is in check C1.

**Evidence** (`evid14.py`). A sequence is used from its first three revealed states in a row (y, x, x'). For
a candidate h and each of the 294 choices of (a1, m, b), that transition fixes c in

    x' = a1 x + m u + c + b h(x, y, u)   (mod 7).

Each of those 294 laws is followed through the rest of the sequence. It survives if it agrees with every later
revealed state; say there are R of them. Each law predicts one value for each of those states, so
survivors / 294 is the probability that the term's laws give to what was seen. It is compared with two
descriptions that use no term:

- *patternless*: each later revealed state is one of seven at random, so what was seen has probability 7^-R;
- *nearly affine*: for each of the 49 choices of (a1, m), with c fixed by the same first transition, each step
  follows `a1 x + m u + c` with probability 1 - eps and goes to each of the other six states with probability
  eps / 6. The probability of what was seen is computed exactly, summing over the states that were not
  revealed, and averaged over the 49 laws and over eps in {0.03, 0.1, 0.3}.

With Q the larger of those two probabilities,

    e = (1 - p) + p * (survivors / 294) / Q

has expectation at most 1 for any fixed p if the later states come from either description or from any mixture
of the two, and so does the product of e over sequences. The evidence for a candidate is the logarithm of that
product averaged over p in {0.3, 0.1, 0.03, 0.01, 0.003}. p stands for the share of unsolved problems that use
the term, which the tool does not know. Sequences that some `k1 x + k2 u + k3` explains are left out, since
they say nothing about any term. No problems are grouped and nothing is fitted.

The second description was added after the first full rehearsal (section 7). Against the first alone, a
sequence that leaves an affine law at one or two steps is matched by many unrelated sparse terms, and each
match counted as a surprise of 7^R to one.

**Search.** After every 300th sequence, if at least 100 unsolved sequences have arrived since the last search,
fewer than 16 terms are held and fewer than 16 searches have been made, the tool searches:

1. Every candidate not yet adopted is scored on at most 150 unsolved sequences with R of 4 or more (drawn with
   a generator seeded by the number of sequences read).
2. The best 200 are scored on every usable unsolved sequence.
3. The best of those is adopted if its evidence is at least log(18,765 * 16 / 0.01) = 17.2. Ties go to the
   shorter expression.
4. The sequences that the adopted term explains (at least one surviving law) are set aside, the 200 are scored
   again on the rest, and step 3 is repeated, up to four adoptions in one search.

The threshold is a union bound: 18,765 candidates, 16 searches, and a chance of 0.01 in all that any candidate
passes when no term is there. That bound covers the first adoption of each search when the unsolved sequences
follow either description above. It does not cover later adoptions in the same search, and it does not cover
a term that is partly right (section 10). The shuffled control measures what the bound does not cover.

**Growth.** An adopted term h adds the laws `x' = a1 x + m u + c + b h` with a1, m, c in 0..6 and b in 1..6:
2,058 laws. The laws of all adopted terms form one rung, placed after the laws with one original term and
before the laws with two, with a uniform prior. What the tool remembers is kept. Sequences explained by the
new term leave the list of unsolved problems. Growth happens between sequences.

**The control (NULL).** The same tool with every candidate's table shuffled: its 343 cells permuted (its 49
cells, if the candidate does not use y), then put in canonical form. The candidates keep their number and
their values but mean nothing.

Constants (300, 100, 16, 16, 4, 1,500, 150, 200, the grid of p, the three values of eps, 0.01) were set by
judgement during development and none was tuned on a grid. A search is skipped if fewer than 20 usable unsolved
sequences are held.

## 3. Systems

| name | what it is |
|---|---|
| FULL | ARC-13's full tool: memory, abstraction and tables; four terms |
| INV | FULL with term invention |
| NULL | INV with shuffled candidates |
| G13 | the tool model of ARC-08 (LX0), frozen, fed by FULL (as in ARC-13) |
| G14 | the same frozen weights fed by INV |
| P | the plain model of ARC-04 (P64), no tool |
| G13P | G13 and P weighed by the evidence in the problem (ARC-13's system) |
| G14P | G14 and P weighed the same way, restarted wherever INV changes rung or its tables take or lose charge |
| ORC | the exact oracle of the stream's mixture: it knows the kinds and their shares, not the law of the sequence |

Tool accuracy is taken from the tool's own prediction. Tool log loss mixes in 5% uniform, as before. Each tool
starts each stream empty: no term, law or table is carried from one stream to another.

## 4. Data

A stream is 2,000 sequences of 24 positions, read in order, unless said otherwise. Each sequence follows one
law. Kinds are as in ARC-12 and ARC-13; a and c are constants drawn per sequence, 1..6.

| stream | kinds, in equal shares | what it is for |
|---|---|---|
| BROAD | the fifteen kinds of ARC-13's BROAD: thirteen in the language, and `cube` and `ysq` outside it | two rules whose missing terms are known |
| INSIDE | constant, `a x + u`, `a x + u + c` | nothing to invent |
| ONCE | half constant and `a x + u`; half laws drawn afresh from rung 2 for every sequence | nothing to invent |
| BLIND | constant, `a x + u`, and ARC-12's eight blind rules | rules this lab has seen |
| BLIND2 | constant, `a x + u`, and ARC-13's nineteen blind rules (4,200 sequences) | rules this lab has seen |
| BLIND3 | constant, `a x + u`, and the rules of new blind authors (200 sequences for each kind) | the blind test |
| PLANT1 to PLANT5 | 1,000 sequences each: half constant and `a x + u`; half laws `a1 x + m u + c + b h` with a1, m, c in 0..6 and b in 1..6 drawn afresh for every sequence, and h one candidate drawn at random for the stream | a known term, with nothing else to find |

TEST seeds: BROAD 10021, INSIDE 10051, ONCE 10071, BLIND 10093, BLIND2 10105, BLIND3 10120, PLANT 10133 (one
generator draws the five planted candidates and then the five streams). None has been used. Development used
seeds 9001 to 9999 only.

**Classes of rule**, computed from each rule and the candidate set alone (`reach14.py`), before any data. A rule
has 36 instances, one for each (a, c). An instance is *base* if ARC-12's ladder can write its law, *term* if it
cannot but the law is `a1 x + m u + c + b h` for one candidate h (the instance's direction), and *beyond*
otherwise.

| class | meaning |
|---|---|
| language | every instance is base |
| shared | every instance is base or term, and at most two directions cover all the term instances |
| split | every instance is base or term, over three or more directions |
| mixed | some instances are beyond and some are not |
| beyond | every instance is beyond (or fewer than half are base and the rest beyond) |

A rule is also marked *tabular* if it is a single law that ignores the earlier state: ARC-13's tables can hold
such a rule without any term.

An adopted term is called **right** if it is the direction of at least one instance of a rule in the stream
(in a PLANT stream: if it is the planted candidate).

**BLIND3.** `BLIND_BRIEF3.md` was committed (b5803261) before this registration and is the whole of what any
author is given. It is ARC-13's brief with a longer list of ideas already written, which authors are told not
to repeat. After this registration is committed, four fresh assistant instances started by this lab each write
four rules from it. Their code blocks are saved verbatim as `blind3/author1.py` to `blind3/author4.py` under
one added line (`import numpy as np`), hashed in `blind3/BLIND3.sha256` and committed before the run. ARC-12's
frozen `blind.py` vets them by its registered rules; a rule whose table equals a kept rule of ARC-12 or ARC-13
is also dropped (the vetting report labels any such rule "identical to an ARC-12 rule"). If an author's reply
holds no usable code block, that author is replaced once with the same brief. If fewer than six rules are
kept, a further author is added before the run. Both would be reported.

**Authors from other labs.** The brief was posted in the shared channel before this registration was written,
with the undertaking that this lab would not open the replies until this registration was committed and its
commit named there. Any reply in that thread holding a usable code block, from anyone, when the thread is
first read after that, is taken as a further author (`author5.py` onward, in the order posted), saved and
hashed in the same way. At most five such authors are taken, the first five posted; any beyond that, and any
rule that arrives later, is not part of the registered run. Each such author was asked to say what it had read
of this lab's work; that is recorded in `blind3/AUTHORS.md`, with what kind of author each is. "Authors from
other labs" in section 5 means authors 5 onward, whoever they are.

## 5. Expectations (registered; p = this lab's prior)

Accuracy is over positions 3 to 23. "Last quarter" is of the stream. A rule's **gain** is INV's accuracy minus
FULL's on that rule's sequences in the last quarter. Unless "per seed" is written, a system's figure is the
mean of the three model seeds. Thresholds were set from development runs and two full rehearsals on
development seeds (section 7). "Void" means no verdict is given.

| | expectation | p |
|---|---|---:|
| H1 | **Known missing terms are found.** BROAD: INV adopts exactly two terms, and they are the directions of `cube` and `ysq`. | 0.75 |
| H2 | **And used.** BROAD: a gain of at least 0.25 on `cube` and at least 0.15 on `ysq`. | 0.80 |
| H3 | **Nothing to invent, nothing invented.** INSIDE and ONCE: INV adopts no term and its predictions are FULL's exactly. | 0.85 |
| H4 | **Shuffled candidates are not adopted.** NULL adopts at most one term over all the streams together. | 0.80 |
| H5 | **A planted term is found.** In at least 4 of the 5 PLANT streams INV adopts the planted candidate; and in each of those, on planted sequences that begin after the adoption, INV's accuracy is at least 0.10 above FULL's. | 0.85 |
| H6 | **ARC-12's rules (replication).** BLIND: the right term is adopted for at least 3 of the rules of class shared, and their mean gain is at least 0.25. | 0.85 |
| H7 | **ARC-13's rules (replication).** BLIND2: INV minus FULL over the whole last quarter is at least +0.15, and at least 6 rules of class shared gain 0.30 or more. | 0.80 |
| H8 | **What is adopted is right.** BLIND and BLIND2 together: at least 80% of the adopted terms are right. | 0.75 |
| H9 | **New blind rules: some need one term.** At least three of the kept rules are of class shared. | 0.70 |
| H10 | **Their terms are found.** New rules of class shared that are not tabular: the right term is adopted for at least 60% of them. Void if there is none. | 0.70 |
| H11 | **And used, by the tool and by the frozen network.** The same rules, mean over rules: a gain of at least 0.25, and G14 minus G13 at least 0.22. Void if there is none. | 0.70 |
| H12 | **Beyond stays beyond.** New rules of class beyond that are not tabular: their mean gain is between -0.04 and +0.06. Void if there is none. | 0.80 |
| H13 | **Split rules gain a little.** New rules of class split: their mean gain is between -0.03 and +0.20. Void if there is none. | 0.65 |
| H14 | **The class predicts the outcome.** Take the new rules of class language, beyond or shared that are not tabular. For at least 80% of them: the gain is 0.15 or more if the rule is shared, and less than 0.15 otherwise. Void if there is none. | 0.70 |
| H15 | **Whole stream.** BLIND3, last quarter: INV minus FULL is at least 0.30 times the share of the stream's kinds that are shared and not tabular. If there is no such rule: within 0.03 of zero. | 0.65 |
| H16 | **System level.** BLIND3, last quarter: G14P's log loss is lower than G13P's by at least 0.45 times that share. If there is no such rule: within 0.05. | 0.65 |
| H17 | **The frozen network follows invented laws.** Positions of BLIND, BLIND2 and BLIND3 where a law with an invented term is in charge: G14's accuracy is within 0.03 of INV's. | 0.90 |
| H18 | **What is adopted on new rules is right.** BLIND3: at least 70% of the adopted terms are right. Void if none is adopted. | 0.65 |
| H19 | **Cost.** INV's trajectory-steps, its searches included, are at most 1.6 times FULL's on BLIND2 and at most 2.0 times on BLIND3. | 0.75 |
| H20 | **Price.** BLIND2 and BLIND3, last quarter, on the constant kind, `a x + u` and the rules of class language: INV's accuracy is no more than 0.04 below FULL's. | 0.85 |
| H21 | **Rules from other labs.** At least one rule written by an author from another lab gains 0.15 or more. Void if there is no such rule. | 0.50 |

H1 to H8 concern rules and terms this lab already knows and say whether the instrument works. H9 to H16, H18
and H21 are the blind test. H12 is a predicted null.

## 6. Checks

`check14.py` runs after the build and before the analysis. The run stops being evidence if any check fails,
and `run14.sh` then exits with status 2.

- C1. The candidate set is the registered one: 18,765 candidates, tables hashing to
  `3dcecdf26bbc69800562e4190fc8138307ca7867b3243b46ef8f669741fb7595`.
- C2. With no candidates the tool is ARC-13's full tool on 150 sequences of the fifteen kinds, every output
  array compared.
- C3. The evidence code agrees with the generator: on 300 sequences planted with one candidate, the true law
  of every usable sequence survives.
- C4. A stream of 650 sequences, 300 of them planted, read with one search process, with three, and with three
  again gives identical outputs, journals and terms.
- C5. On that stream the planted term is adopted, and afterwards at least half of the planted sequences end
  under a law with an invented term, recorded under its own rung code.
- C6. Five known rules get the expected class and direction (`cube`, `ysq`, one ARC-12 rule that needs one
  term, one beyond the candidates, one in the language).
- C7. The stored BROAD stream is the one its seed gives, the tool ran with its default options, and the
  candidate count stored with the predictions is the registered one.
- C8. The first 400 sequences of the stream of C4, read alone, give the same outputs as when read as part of
  the 650, with a term already held by then.
- C9. The evidence compares probabilities: over all 343 values that three later revealed states can take, the
  probabilities given by one candidate's laws sum to one, and so do those of the nearly-affine description.

## 7. What is already known (development, disclosed)

All development used seeds 9001 to 9999. No TEST seed has been used and no TEST stream has been generated.
Nothing below is evidence for any expectation.

**How the design got here.**

1. *A rung of their own.* In the first prototype, laws with an invented term shared the rung of laws with one
   original term. They were moved to a rung of their own, placed after it, so that growth never reorders the
   laws the tool already had.
2. *Every direction is a candidate.* The candidates at first left out the four terms the library already
   holds. Two of ARC-12's rules need `u * x` with a multiplier the library cannot write (`gain_product`,
   `gain_reset`). They stayed near 0.22 to 0.25, and the tool adopted fragments that agree with `u * x` on
   part of its table. With every direction a candidate, `(u*x)` itself is adopted, both rules reach 0.71 and
   the stream's last quarter rises from 0.625 to 0.723 (seed 9403).
3. *Tables are not rebuilt.* Rebuilding the tables at each adoption was tried once (seed 9401). The stream's
   last quarter was 0.584 against 0.579 without it; `nim_sum` rose from 0.338 to 0.499, `recall_gate` fell
   from 0.345 to 0.279 and `threshold_gate` from 0.247 to 0.209. It was left out.
4. *The evidence measure was changed after the first full rehearsal.* See below.

**Development runs with the first evidence measure** (compared with the patternless description only).

- BLIND, seed 9403: `(u*x)`, `((u+x)**2)` and `((u+x)>6)` adopted at sequence 300 and nothing after; last
  quarter 0.723, oracle 0.812.
- BLIND2, seeds 9401 and 9402: last quarter 0.579 and 0.575, against 0.349 for FULL (seed 9401) and 0.747 and
  0.760 for the oracle. Sixteen terms were adopted on each; 16 and 14 of them were right. The two that were
  not: `((x>u)*(3>=u))` and `where((2==x),(u+u),y)`.
- BROAD, seed 9404: exactly `(x**3)` and `(y*y)` adopted, at sequence 1,200; last quarter `cube` 0.776
  (oracle 0.946), `ysq` 0.557 (oracle 0.611).
- Shuffled candidates on BLIND2, seed 9401: ten searches, nothing adopted, best evidence 7.5 to 14.0.
- Twenty planted streams (candidates drawn with seed 9601, 1,000 sequences each): the planted term was adopted
  in 20 of 20, in 18 of them at the first search, and no other term was adopted.

**First full rehearsal.** The whole of `run14.sh` at full size on seeds 9511 to 9517, with eight made-up rules
in place of BLIND3. The eight checks then written all passed, and 18 of the 21 draft expectations held.
What did not hold:

- **The shuffled control adopted three terms on each of two planted streams** (evidence 18 to 38), and nothing
  on the other nine streams. Both planted terms are nearly affine: `where((x>=1),5,y)` and `(x>(x>=y))` leave
  an affine law on 12% and 18% of the cells. A sequence from such a law follows an affine law except at one
  or two steps. Any sparse table that happens to be non-zero at those steps then explains the whole sequence,
  and the first measure counted each such match as a surprise of 7^R to one, because it compared the match
  only with a patternless sequence. The adopted tables were not pure noise: on the positions where INV had a
  planted law in charge (INV 0.985 and 0.995, FULL 0.177 and 0.179) the control scored 0.346 and 0.310, so
  its shuffled tables held true fragments of the sparse planted terms.
- The draft threshold for the gain in H5 (0.30) was wrong. All five planted terms were adopted, but the gain
  after adoption was 0.155 to 0.198. A planted stream draws a new law for every sequence, so each sequence
  has to be identified from its own few revealed states. The threshold is now 0.10.
- H21 had no verdict, since a rehearsal has no outside authors.

**The change.** The evidence now compares a term's laws with the better of two term-free descriptions, the
patternless one and a nearly affine one (section 2). On the unsolved planted sequences of those two streams,
at the search where the control had adopted, the best shuffled candidate fell from 37.3 to 12.8 and from 31.7
to 15.7, against a threshold of 17.2. The planted terms fell from 341 to 242 and from 319 to 243. The second
shuffled figure is close to the threshold, and H4 is registered with that in view. Check C9 was added.

**Development runs with the registered evidence measure.**

- The twenty planted streams again, with the shuffled control added: the planted term adopted in 20 of 20 (18
  at the first search) and no other term; the control adopted nothing on any of the twenty (best evidence 4.8
  to 14.0). INV's accuracy on planted sequences after adoption was 0.33 to 0.42.
- BLIND, seed 9403, and BROAD, seed 9404: the same adoptions and the same accuracies as with the first measure.
- BLIND2, seed 9401: last quarter 0.589 (0.579 with the first measure), fifteen terms. The first search adopts
  nothing (best evidence 12.0), so the first adoption comes at sequence 600 and not 300. `nim_sum` reached
  0.796 where it had 0.338. It is a tabular rule: what the tables learn of it depends on which sequences
  happen to be filed (ARC-13, post-hoc 2), and the adoptions change that. Tabular rules are therefore left
  out of H10 to H14.

**Second full rehearsal.** The whole of `run14.sh` again at full size on the same seeds, with the registered
measure and the nine checks. All nine passed. Of the 21 expectations as now written, 20 held and H21 had no
verdict. The thresholds of section 5 were set with these figures in view:

| | rehearsal figure |
|---|---|
| H1, H2 | BROAD adopted exactly `(x**3)` and `(y*y)`, at sequence 900; gains +0.665 on `cube` and +0.424 on `ysq` |
| H3 | INSIDE and ONCE: nothing adopted, predictions identical to FULL's |
| H4 | the shuffled control adopted nothing on any of the eleven streams. Its best evidence over all its searches was 16.4, on the planted stream of `(x>(x>=y))`, against the threshold of 17.2; on the other ten streams it stayed below 13 |
| H5 | 5 of 5 planted terms adopted (three at sequence 300, two at 600), no other term; gains after adoption 0.155 to 0.198 |
| H6 | BLIND: right term for 4 of 4 rules of class shared; mean gain +0.578 |
| H7 | BLIND2: +0.222 over the whole last quarter (FULL 0.336, INV 0.558, oracle 0.758); 8 of 8 rules of class shared gained 0.30 or more |
| H8 | 16 of 17 adopted terms right; the other was `where((u==x),x,y)` |
| H10 to H16, H18 | on the eight made-up rules: right term for 4 of 4; mean gain 0.577 and 0.573 through the network; beyond +0.004; split +0.043; class predicted 6 of 6; whole stream +0.239 (needed +0.120); log loss -0.504 (needed -0.180); 5 of 5 adopted terms right |
| H17 | 2,503 positions with an invented law in charge: INV 0.759, G14 0.754 |
| H19 | steps against FULL: 1.43 on BLIND2 and 0.71 on the made-up stream. The shuffled control, which searches and never adopts, cost 2.14 and 1.91: that is what a stream with nothing to find costs |
| H20 | -0.022 over 310 sequences |

With the registered measure the tool also adopted directions of two split rules on BLIND2 (`threshold_gate`:
`(u>1)`, `(u%6)`; `reset_on_match`: three terms of the shape `where((u==x),(k-x),y)`). Those rules gained
+0.129 and +0.112; the other two split rules gained -0.006 and +0.028. A split rule needs a term for each of
several directions, and each direction is met a sixth as often as the rule.

Wall time on BLIND2: FULL 383 s, INV 947 s of which the searches took 562 s, the shuffled control 1,359 s.

**Classes of the rules this lab already knows** (from `reach14.py`; these are not predictions).

| class | ARC-07 kinds | ARC-12's rules | ARC-13's rules |
|---|---|---|---|
| language | `sqr`, `fib`, `lag`, `sql`, `mix`, `prod` | `inertia` | `lagged_product`, `quad_drive` |
| shared | `cube` `(x**3)`, `ysq` `(y*y)` | `gain_product` and `gain_reset` `(u*x)`, `square_drive` `((u+x)**2)`, `wrap_kick` `((u+x)>6)` | `exp_of_state` `(3**x)`, `continued_fraction` `(x**5)`, `euclid_remainder` `(y%(1+x))`, `abs_gap` `where((x>=u),u,x)` (tabular), `power_shift` `(x**u)`, `speed_plus_input` `where((x>=y),(x-y),(y-x))`, `quadratic_input` `(u*u)`, `cube_drive` `(x**3)` |
| split | | | `threshold_gate` (6 directions), `recall_gate` (6), `reset_on_match` (6), `threshold_memory_switch` (36) |
| beyond | | `chase` and `collatz_sum` (both tabular), `median_drift` | `nim_sum` (tabular), `state_divided_drive`, `input_selected_power`, `phase_pulse`, `base7_shift` |

**Not explored.** No constant of section 2 was varied. Candidates with three operators, other stream lengths
and other shares of each kind were not tried. The eight made-up rules of the rehearsals were written by this
lab with the candidates in view and say nothing about what blind authors will write.

## 8. Prior art (context)

Finding the terms of a law from data, given a library of candidate terms, is sparse identification of dynamics
(Brunton, Proctor and Kutz 2016) and, earlier, equation discovery (Langley, Simon, Bradshaw and Zytkow 1987;
Schmidt and Lipson 2009). Those methods are given the library; here the library is itself searched, as an
enumeration of short programs, which is the oldest form of program synthesis. Adding a symbol to a hypothesis
language so that later hypotheses can use it is predicate invention in inductive logic programming (reviewed
by Cropper, Dumancic, Evans and Muggleton 2022) and constructive induction. Growing a library of reusable
parts across many problems is DreamCoder (Ellis et al. 2021) and its successors. DreamCoder abstracts new
parts from programs that already solve problems. Here a part is proposed because problems are not solved, and
it is judged by evidence pooled over the unsolved ones. The evidence measure is an e-value (Vovk and Wang
2021; Grunwald, de Heide and Koolen 2024): a product of terms with expectation one under a null, mixed over an
unknown share, and thresholded with a union bound over candidates and searches.

None of that is claimed as new. What ARC-14 measures is narrower: in one controlled domain with an exact
oracle, whether pooled evidence over ungrouped unsolved problems picks the right term and stays quiet when
there is none; whether a network frozen before the term existed follows laws written in it; whether the class
of a rule predicts what the tool will learn; and how much of what blind authors write the invented terms reach.

## 9. Run plan and costs

`SCRATCH=<dir> bash run14.sh`: verify the hash lists (this folder, ARC-12's, ARC-13's, the new authors', the
models); build the predictions (each tool reads each stream in a process of its own, three at a time;
about 70 minutes on four CPUs; the two rehearsals, whose BLIND3 stream was shorter, took 56 minutes at three
processes and 43 at four); run `check14.py`, `analyse14.py`, `score14.py`. CPU only, no training, no outside
calls.

Committed afterwards: `results/analysis14.json`, the logs, the score table and the hash of the predictions
file (not committed).

## 10. Disclosures

- **The candidate space was designed after reading earlier blind rules.** Its operators are the ones the brief
  allows, and its shapes (two operators, a comparison choosing between two small expressions, a comparison
  times a small expression) were chosen with ARC-12's and ARC-13's rules in view. BLIND and BLIND2 are
  therefore development material: H6 to H8 are a replication on fresh seeds, not a blind test. Only BLIND3 is
  blind.
- **The brief names the operators.** Authors who follow it write rules in the vocabulary the candidates are
  built from. The test is whether what they write is short enough and separable enough, not whether the
  vocabulary is right.
- The new blind authors started by this lab are fresh instances of the same model family as the author of the
  tool. They are blind to the tool but may share its author's habits. They are told not to read files or use
  tools, and asked to declare it; that is an instruction, not isolation. Authors from other labs are blind in
  the same sense and no stronger, and have read this lab's earlier public results.
- The brief lists 21 ideas already written. That steers authors away from earlier rules, and may steer them
  toward or away from what the candidates reach; the lab does not know which.
- **What the threshold guarantees.** The bound holds when each unsolved problem follows one of the two
  term-free descriptions of section 2. Real unsolved problems follow real laws that are neither. A candidate
  that agrees with such a law on most cells can gather evidence without being the law's term. Development saw
  such adoptions (section 7). A term adopted that way is counted as not right.
- **The evidence measure was changed during development**, after the first full rehearsal showed the shuffled
  control adopting terms on two streams (section 7). The registered measure was then tried on the same
  development seeds. H4 is therefore tested on a control this lab has already seen pass once.
- **The shuffled control is not a clean null on a planted stream.** A shuffled table that is zero on most
  cells can agree with a sparse planted term on some of its cells, and is then a true fragment of it. H4
  counts any adoption by NULL against the tool all the same.
- A law is `a1 x + m u + c + b h` with one invented term. A rule that needs two invented terms at once, or a
  term in which a or c appears other than as a multiplier or an addend, is out of reach by construction. So
  is any term longer than the candidates.
- The laws of an adopted term include some the language could already write. They cost steps and nothing else.
- At most 16 terms are held, and a split rule can use up several: in the second rehearsal 5 of the 14 terms
  adopted on BLIND2 served two split rules. On a long stream with many split rules the limit could be reached
  before every shared rule's term is found.
- The search runs between sequences and its cost is counted in trajectory-steps (one step is one law advanced
  one position), added to the tool's own. Wall time is reported beside it.
- Tables are not rebuilt when a term is adopted. Sequences filed before the adoption stay where they were.
  Rebuilding was tried once in development (section 7) and left out.
- The oracle knows each stream's kinds and their shares. A tool that learns them can approach it; on a finite
  stream a tool can land slightly above it by chance.
- One stream length and one mixture are tested. A kind is met about 200 times in a blind stream. With fewer
  sightings the evidence would pass the threshold later or not at all.
- All learning is in the tool. The network's weights (ARC-08, LX0) are never changed.
- G14P restarts where INV changes rung and where its tables take or lose charge. An adopted term changes the
  rung code of later sequences and nothing else is announced to the system.
- Predictions are stored in single precision.
- The domain is a toy with exact answers. What should carry over is the pattern, not the numbers.

## 11. Deviation policy

Any change after this commit is recorded in RESULTS.md with its reason. A crashed step is rerun unchanged and
the crash is reported. The TEST streams are generated once. If the build has to be repeated, it uses the same
seeds and both hashes are reported. The blind authors' files are not edited after they are hashed, and no rule
is added, removed or reordered by hand. If an author's file needs a line to parse (as one did in ARC-13), the
line is added before hashing and recorded in `blind3/AUTHORS.md`.

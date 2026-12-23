# ARC-15: invention outside the toy

Preregistration. Written, hashed and committed before any ARC-15 code was run on the TEST seeds and before any
quantity written by a blind author was run through any code (section 4).

Nothing is trained. There is no network in this experiment: ARC-12 to ARC-14 showed that a frozen network follows
what the tool finds, and that part is not repeated here. ARC-15 is about the tool.

## 1. Question

In ARC-14 a tool added terms to its own language. It kept the problems it could not solve, searched short programs
for a term that would explain many of them at once, and adopted a term when evidence pooled over those problems
passed a fixed threshold. It worked: planted terms were found, a shuffled control was not adopted, and on rules
written by blind authors the four that needed one reachable term got it. The first limit in that report, and in
every report since ARC-12, is that the domain is a toy: arithmetic modulo 7, noise-free, where a law either
reproduces the states or is dead.

ARC-15 takes the mechanism out of the toy. A **system** is a hidden real-valued law observed at eight points with
noise. The tool's language is a sparse quadratic. Some systems follow a law with a term the language lacks: a rate
law, a saturation, a resonance. Eight noisy points cannot say what that term is. The tool meets a **fleet** of such
systems, each with its own coefficients, and has to work out the missing term from all of them together and then
predict each system where that system was never measured.

Three things the toy could not ask are asked here.

1. **Noise and misfit.** With noise, "the language is wrong" and "this term is right" are different statements,
   and a measure that confuses them adopts anything (section 7 records the first prototype doing so). Does pooled
   evidence still find planted terms and still refuse shuffled ones?
2. **A constant of nature or a property of the system.** A term can carry a dial. The dial may be one number for
   the whole fleet, or differ from system to system. Does the tool tell which, and find the number when there is
   one?
3. **What a fleet can identify.** Inside one measured window different terms can fit almost equally well and part
   company outside it. The streams are read in two ways: every system measured in the same window, or every
   system in a window of its own. Does identifying a law need a fleet whose members have seen different
   conditions, or does pooling many systems measured under the same conditions already tell such terms apart?
   The lab first forecast the former. Its rehearsal said the latter (section 7), and the latter is what is
   registered, as a predicted null (H11) and on terms chosen because they have a look-alike (H10).

And the questions carried over from ARC-14:

4. **Nothing to invent, nothing invented.** A fleet inside the language; a shuffled control on every stream.
5. **Pooling.** Is it the pooling that does the work? One arm weighs every candidate for each system by itself.
6. **The price.** What the search costs, and what a larger language costs systems that never needed it.
7. **Quantities somebody else wrote.** Eight blind authors, two of them from other labs, wrote 32 quantities from
   a brief that shows them neither the tool nor its candidates. A class computed from each formula alone, before
   any prediction, says whether the candidates reach it.

This bears on the owner's questions: whether a system can recognise that its ways of thinking are insufficient and
develop another; whether the same pattern holds when the evidence is noisy and the answer is not exact; and what a
population of small observers can establish that none of them can alone.

## 2. The tool

`tool15.py`. The file has not changed since before the brief for blind authors was committed.

**A system** has three measured quantities x1, x2, x3, each between 0.5 and 3 (the box), and a response

    y = c0 + (0 to 3 features of a quadratic in x1, x2, x3) + c * h(x1, x2, x3) + noise

The noise is Gaussian with a known instrument size (0.1 unless a stream says otherwise). Every feature and every
term is scaled to mean 0 and spread 1 on a fixed sample of 6,000 points of the box, so that coefficients are
comparable. The tool sees 8 noisy points of each system, all inside a cube of side 1.5 (the system's window), and
is asked for the system's clean response at 10 points inside the window and 10 points outside it.

**The mixture.** The tool's prediction for a system is a mixture over classes of models.

- *Language.* An intercept and at most three of the nine quadratic features: 130 models, each a Bayesian linear
  regression with a Gaussian prior (spread 1 on a coefficient, 3 on the intercept).
- *Nonparametric.* An intercept, the three linear features and a smooth kernel, at nine settings of the kernel. It
  can follow a response inside the window. It cannot extrapolate. A base tool without it would be a strawman
  inside the window.
- *Adopted.* One class for each hypothesis adopted from the fleet (below): the adopted term, an intercept and at
  most two quadratic features.

Every model has a noise scale of its own: the variance is the instrument's times one of 1, 2, 4, ..., 16384, with
half the prior on 1. The prior on coefficients scales with it, so one factorisation serves every scale. This is
what stops "the language is wrong" from being read as "this term is right": a system the language cannot explain
is explained by a larger noise, at a price, and an extra term must beat that.

The share of each class, the number of features a model has, and the members used in an adopted class are learned
from the fleet as it is read (posterior weights added up, starting from one each). A system's prediction depends
on the systems read before it and on its own 8 points (check C8).

**Candidate terms.** A candidate is a function of x1, x2, x3 built from an argument (one of x1, x2, x3, or the sum,
difference, product or either ratio of two of them: 18 arguments), a function of it, and optionally a multiplier
x1, x2 or x3. Five functions carry a dial t and make a **family**: `v^t`, `exp(-t v)`, `v / (t + v)`, `sin(t v)`,
`cos(t v)`, each on a grid of eight dial values. Eight have no dial: `v`, `log v`, `tanh v`, `exp(-v^2)`, `|v|`,
`v log v`, `1 / (1 + v^2)`, `exp(v)`. A candidate is dropped if it is not finite on the box, if any value is more
than 12 spreads from its mean, if the quadratic library explains all of it but a millionth, or if it repeats an
earlier candidate once the library is taken out (correlation above 0.9999 in size). That leaves 2,701 candidates in
698 families, 307 of which have a dial with at least two members. Their names hash to the value in check C1.

**Invention.** After every 100 systems the tool looks at the training points of the last 400 systems. For a
candidate h and a system i it computes a Bayes factor: the probability of the system's 8 points under models that
contain h (with an intercept and at most two features) over their probability under the present mixture. It does
not know which systems belong together, so the evidence for h is pooled over all of them:

    evidence(h) = log of the mean, over the share p of systems that use h, of the product over systems of
                  (1 - p) + p * (Bayes factor of system i)

with p on a grid from 0.02 to 1. Two hypotheses are scored for a family with a dial:

- **TERM**: one member for the whole fleet. Its evidence is the log of the mean over the family's members of the
  member's evidence. If adopted, the dial is then tuned between the neighbours of the best member by a golden-section
  search on the evidence.
- **FAMILY**: a dial for each system. The Bayes factor of a system is the mean over members of the member's. If
  adopted, the class holds the eight members the fleet uses most, with a learned prior over them.

The twelve families with the most evidence go on a short list and are scored again on a finer grid of the dial
(three values between neighbours). The best hypothesis on the short list is adopted if its evidence is at least
T = log(1005 x 24 / 0.01) = 14.7 (698 TERM and 307 FAMILY hypotheses, 24 searches allowed for, a 1% level by the
union bound) **and** exceeds by T the evidence of every shuffled twin on the short list: each short-listed
family again, eight times, with its members' values permuted across the 8 points of each system. The second
condition is there because the bound behind the first one assumes that the present mixture describes the systems
that do not use h, and in a fleet that is missing a term it does not. After an adoption the class shares and
priors are refitted on the window (50 rounds), and the search repeats, up to four adoptions a search and eight in
all.

Nothing in the tool is fitted by gradient descent, and nothing in it was fitted to the TEST seeds.

## 3. Arms

Every arm reads the same streams in the same order with the same seeds.

| arm | what it is |
|---|---|
| BASE | the tool with invention off: language and nonparametric classes only |
| INV | the tool of section 2 |
| NULL | INV with every candidate's values permuted across the 8 points of each system before it is scored |
| BIG | no pooling: each system weighs all 2,701 candidates by itself, as one more class. Nothing is adopted |
| GIVEN | BASE with the right classes present from the first system: each kind's true term, or its true family on the finer grid. Not defined for quantities the lab did not write |
| ORC | an oracle: for each system, a regression on exactly its true features and its true term with its true dial |

BIG asks whether pooling matters: it has the same candidates and the same eight points, and no fleet. GIVEN is what
INV could reach if it found every term at once. ORC is the ceiling set by eight noisy points when the form of the
law is known.

## 4. Data

`build15.py`. A **stream** is a fleet of 600 systems read in order. Three kinds in every stream are laws inside the
language, with one, two or three quadratic features. The other kinds add one term the language lacks to zero, one or
two features. A system's kind is drawn uniformly, its features at random, its intercept uniformly between -1 and 1,
and every coefficient with a size between 0.5 and 2 and a random sign.

| stream | kinds beside the three inside the language |
|---|---|
| INSIDE | none |
| BROAD | `1/x1`, `x1/x2`, `x2 exp(-x1)`; and `1/(x1+x2+x3)`, which no candidate equals |
| DIAL | three families whose dial is drawn afresh for every system: `exp(-t x1)`, `x2^t`, `x3/(t+x3)` |
| CONST | three terms whose dial is one number for the fleet, off the search grid: `exp(-1.7 x1)`, `x2^0.4`, `sin(3.3 x3)` |
| PLANT1 to PLANT3 | two terms (a dial drawn once) and two families (a dial for every system), drawn at random from the candidates |
| NOISElo, NOISEhi | CONST at noise 0.03 and 0.3 |
| AMBIG1, AMBIG2 | four terms that have a **twin**, drawn at random |
| BLINDa, ... | the blind authors' quantities |

**Two window modes.** Every stream is read twice.

- `shared`: every system is measured in the same window, [0.5, 2] on each coordinate. Its outside points have every
  coordinate in [2, 3]: conditions no system of the fleet was measured in.
- `spread`: each system is measured in a window of its own, [lo, lo + 1.5] with lo drawn uniformly from [0.5, 1.5]
  for each coordinate. Its outside points have every coordinate outside its own window and inside the box:
  conditions this system was not measured in and other systems were.

The two modes do not have the same test geometry. An outside point is on average 0.5 beyond the window on each
coordinate under `shared` and about a third under `spread` (check C6 reports both). Levels of accuracy are therefore
not compared across modes. Each mode is compared with its own BASE, GIVEN and ORC, and the modes are compared on
which term was adopted, which does not depend on the test points.

**Twins.** A twin of a term is a member of another family, on the finer grid of its dial, that is the same function
as the term up to scale and offset inside the shared window (squared correlation at least 0.995) and is not on the
box (at most 0.9). A term qualifies for the AMBIG streams if it has a twin and the library leaves at least 0.2 of
it unexplained on the box and 0.1 in the shared window. Sixteen candidates in thirteen families qualify. Each AMBIG
stream draws four from different families. The definition was changed during development (section 7).

**Blind quantities.** `BLIND_BRIEF.md` was committed (`04431e2d`) before any author was asked. It describes the
setting in one paragraph and asks for four quantities h(x1, x2, x3, a), each with a parameter that is absent, one
number for every system, or a range to be drawn from for each system. It does not show the tool, the library's
scaling, the candidates or any earlier quantity. Eight authors replied before this registration: six fresh
assistant instances started by this lab (cohort `lab`; five were given a field to draw from, one was not), and
agents of two other labs asked in the shared channel (cohort `outside`). `blind/AUTHORS.md` gives every reply whole
with its author's statement of what it had read, and `blind/BLIND.sha256` lists the files. No quantity was run
through any code before the freeze file was committed. The lab read the replies; section 10 says what it saw and
what it changed afterwards.

`build15.py` drops a blind quantity that is not finite on the box, that has a value more than 12 spreads from its
mean, that the library explains, or that repeats an earlier author's quantity once the library is taken out
(correlation above 0.9999 in size). Each cohort's kept quantities are split into the fewest streams of at most six,
of sizes as equal as possible, in order of author. Nothing is added, removed or reordered by hand.

**The class of a blind quantity** is computed by `analyse15.py` from the formula alone, on the box, as squared
correlations of functions (so up to scale and offset), at the worst of seven dial values across a quantity's
range:

- `language`: some single quadratic feature reaches 0.99;
- `term`: otherwise, some single candidate on the finer grid reaches 0.99;
- `family`: otherwise, the dial differs by system and some family reaches 0.99 with a member for each dial value;
- `near`: otherwise, the best of those reaches 0.95;
- `beyond`: otherwise.

The thresholds are a priori. At 0.99 a term with a unit coefficient is off by 0.1, the size of the noise; at 0.95 by
0.22, about the tolerance used for a hit. They were not fitted: development had six made-up quantities to go on.

**Measures.** All on the second half of a stream (systems 301 to 600), by kind.

- *Hit*: the share of test points predicted within 0.25 of the clean response, inside and outside the window.
  **Outside** is the headline.
- *Gain* of an arm: its outside hit rate minus BASE's, with an interval from resampling systems.
- *Log loss* outside, on fresh noisy observations: the median over systems.
- *Right*: for a kind that misses a term, the adopted member that stands best for the true term on the box, and
  its squared correlation with the true term on the box and in the shared window. For a kind with a dial per
  system this is done for five draws of the dial and the median is taken; every draw is in the analysis file. A
  kind is **identified** when that figure is at least 0.98 on the box.
- *Seconds* of each arm, searches included.

**TEST seeds**, never used in development: 1501, 1502, 1503, 1504, 1520, 1540, 1560, 1580 (INSIDE, BROAD, DIAL,
CONST, PLANT, NOISE, AMBIG, BLIND). Streams of one group take consecutive seeds from its base. PLANT and AMBIG
draw their kinds with those seeds and their data with the seed plus 10, so the seeds in use are 1501 to 1504,
1520 to 1522, 1530 to 1532, 1540, 1541, 1560, 1561, 1570, 1571, and 1580 upward for the blind streams.

## 5. Expectations (registered; p = this lab's prior)

All figures are on the second half of a stream. A kind's **gain** is INV's outside hit rate minus BASE's on that
kind's systems; "kinds that miss a term" pools them. **Identified** is defined in section 4. A stream-mode is one
stream read in one window mode. Thresholds were set from the rehearsal on development seeds (section 7). "Void"
means no verdict is given.

| | expectation | p |
|---|---|---:|
| H1 | **Nothing to invent, nothing invented.** INSIDE: INV adopts nothing in either mode and its scores are BASE's exactly. | 0.85 |
| H2 | **Shuffled candidates are not adopted.** NULL adopts at most one hypothesis over all stream-modes together. | 0.80 |
| H3 | **A constant of nature is found.** CONST and NOISElo, both modes: at least 10 of the 12 kinds are identified, and the dial adopted for `sin(3.3 x3)` is within 0.03 of 3.3 in at least 3 of the 4 stream-modes. | 0.75 |
| H4 | **And used.** CONST: a gain of at least 0.20 on the kinds that miss a term, in both modes. | 0.85 |
| H5 | **Planted terms are found.** PLANT1 to PLANT3, both modes: at least 9 of the 12 planted single terms are identified. | 0.80 |
| H6 | **Planted families are found.** Same streams: for at least 8 of the 12 planted families, INV adopts a FAMILY hypothesis of that family. | 0.70 |
| H7 | **A constant is told from a property of the system.** Among the kinds whose dial is one number for the fleet (CONST, NOISElo, planted terms; 24 with both modes), the class that holds the best member is a TERM in at least 20. Among those with a dial for each system (DIAL, planted families; 18), it is a FAMILY in at least 12. | 0.70 |
| H8 | **Pooling adds to what one system can do alone.** Over BROAD, DIAL, CONST and PLANT1 to PLANT3 in both modes, on the kinds that miss a term: INV's mean gain is at least 0.15, and it is at least 0.07 above BIG's. | 0.80 |
| H9 | **Most of what being told would give.** Over BROAD, DIAL, CONST and PLANT1 to PLANT3 in both modes, the mean gain of INV on the kinds that miss a term is at least 0.70 of GIVEN's. | 0.70 |
| H10 | **Twins are told apart.** AMBIG1 and AMBIG2: at least 11 of the 16 kinds (both modes) are identified, and at least 5 of the 8 with a shared window. | 0.75 |
| H11 | **The window modes do not differ in what is identified** (a predicted null, against this lab's own earlier forecast). Over the 35 kinds the lab wrote that have a true term, the number identified with a shared window and the number with windows spread differ by at most 4. | 0.65 |
| H12 | **Noise.** In both modes the gain on the kinds that miss a term is largest at noise 0.03, smaller at 0.1, smaller again at 0.3 and still above zero; and `sin(3.3 x3)` is identified at 0.3 in both modes. | 0.70 |
| H13 | **Price.** Kinds inside the language, over the stream-modes of the lab's own streams other than INSIDE: the mean of INV minus BASE is between -0.03 and +0.03, and no stream-mode is below -0.10. | 0.75 |
| H14 | **A quantity no candidate equals** (`1/(x1+x2+x3)` in BROAD): its gain is between -0.10 and +0.05 in both modes. | 0.75 |
| H15 | **Blind quantities within reach are identified.** Blind kinds of class `term` or `family`: at least half are identified, in each mode. Void if there are fewer than three. | 0.60 |
| H16 | **And gain.** The same kinds: a mean gain of at least 0.10 in each mode. Void if there are fewer than three. | 0.65 |
| H17 | **Beyond stays beyond.** Blind kinds of class `beyond`: a mean gain between -0.08 and +0.08 in each mode. Void if there are fewer than three. | 0.70 |
| H18 | **The class predicts the outcome.** Take the blind kinds of class `term`, `family` or `beyond` in each mode. For at least 65% of those kind-modes the gain is 0.10 or more exactly when the kind is within reach. Void if either group has fewer than three kinds. | 0.60 |
| H19 | **Whole blind streams.** The streams of the lab's authors: the gain on the kinds that miss a term, averaged over those streams, is at least 0.05 in each mode. | 0.65 |
| H20 | **Quantities from other labs.** At least one quantity written by an author of another lab gains 0.10 or more in some mode, with its interval above zero. Void if none is kept. | 0.60 |
| H21 | **Invention makes the tool overconfident where it cannot reach.** Blind kinds of class `near` or `beyond`: INV's log loss outside is worse than BASE's in more than half of the kind-modes. Void if there are fewer than three kinds. | 0.55 |

H1 to H14 concern kinds the lab wrote and were all seen to hold in the rehearsal on other seeds: they say whether the
instrument works and replicates. H15 to H21 are the blind test. H11, H14 and H17 are predicted nulls. H21 is a
predicted cost.

Reported without a verdict: every table of `score15.py`, including every blind kind with its class, cohort, both
modes, the adopted member and its agreement; the same tables split by cohort; the seconds of every arm; and for
every blind kind the descriptive reach once the library is taken out (section 10).

## 6. Checks

`check15.py` runs after the build and before the analysis. The run stops being evidence if any check fails, and
`run15.sh` then exits with status 2.

- C1. The candidate set is the registered one: 3,456 raw members, 698 families, 2,701 members, names hashing to
  `fa1778b753ebdfbf1b7cb111e7b32ca4d1c6be67053a341492a569ab14deaa36`.
- C2. The marginal likelihood of a linear model, as the tool computes it with the noise scale mixed out, equals
  the Gaussian density of the data under the model's covariance summed over the noise scales directly.
- C3. The rank-one update the search uses for a candidate column equals the marginal likelihood of the model with
  that column added.
- C4. With invention off the tool does not depend on the candidates: identical predictions with all but one family
  removed.
- C5. Both shuffles permute: every candidate keeps its values within every system.
- C6. In both window modes every training and inside point is inside the system's window, and every outside point
  has every coordinate outside it and inside the box. The mean distance beyond the window is reported for both.
- C7. A stored stream is the one its seed gives, and a stored accuracy can be recomputed from the stored
  predictions.
- C8. What the tool says about a system does not depend on any later system: the first 140 systems of a stream,
  with a search between them, read alone give the stored predictions.
- C9. Every twin of the AMBIG streams, recomputed on fresh points, agrees with its term in the shared window
  (at least 0.99) and not on the box (at most 0.92).

## 7. What is already known (development, disclosed)

Everything in this section was seen before registration, on development seeds (1 to 4, 11 to 14, 20 to 22, 30 to 32,
40, 41, 50, 60, 61, 70, 71) and on quantities the lab made up. None of it used a TEST seed or a blind author's
quantity.

**The naive transplant failed its shuffled control.** The first prototype carried ARC-14's measure over with the
noise level taken as known. Pooled evidence ranked the true term first at 300 systems for ten of ten terms at
three noise levels, where a single system named it between 0% and 79% of the time. But a candidate whose values
were shuffled within each system scored up to 6,105 against a threshold near 13. With the noise fixed, a system
the language cannot explain pays a large factor to any extra degree of freedom. An unknown noise scale for every
model brought the shuffled scores down to between -0.2 and 17.

**An all-language fleet still adopted a term.** A candidate that was nearly zero everywhere scored 106 on a fleet
with nothing missing: its class had fewer and smaller models than the language class, and the fleet's laws were
smaller than the tool's prior on size expected. Three changes followed: the size prior is learned from the fleet
and the term counts as a feature; candidates more than 12 spreads from their mean are dropped; and a hypothesis
must beat its own shuffled twins by the threshold. A nonparametric class was added so that the base tool is not a
strawman inside the window.

**Families.** With a dial on a grid, a family paid for its dial in every system as if each had its own, and a
single-member look-alike won (`x2/(1+x1^2)` for `x2 exp(-x1)`). Scoring two hypotheses for each family, one
dial for the fleet or one for each system, fixed that case. Fitting the priors with 50 rounds instead of 5 was
needed for a constant to show as one.

**Windows.** With every system in one window and constants off the grid, one development stream adopted three
look-alikes that fitted inside the window. That prompted the two window modes, and an early forecast that windows
spread over the box would identify terms far more often. Short-listing by coarse hypothesis then lost the right
family when no grid value was near its constant; the short list is now by family and both hypotheses are scored on
the finer grid.

**That forecast did not survive the rehearsal.** A full rehearsal on development seeds (every stream of section 4,
both modes, with six made-up quantities standing in for the blind ones) gave, for kinds that miss a term, outside
hit rate in the second half:

| stream | shared: BASE, BIG, INV, GIVEN, ORC | INV-BASE | spread: BASE, BIG, INV, GIVEN, ORC | INV-BASE |
|---|---|---:|---|---:|
| BROAD | 0.188, 0.285, 0.378, 0.456, 0.741 | +0.191 | 0.217, 0.275, 0.313, 0.356, 0.764 | +0.096 |
| DIAL | 0.192, 0.308, 0.445, 0.492, 0.805 | +0.254 | 0.225, 0.268, 0.455, 0.458, 0.760 | +0.230 |
| CONST | 0.161, 0.227, 0.500, 0.511, 0.718 | +0.339 | 0.196, 0.260, 0.549, 0.571, 0.801 | +0.353 |
| PLANT1 | 0.240, 0.367, 0.480, 0.553, 0.814 | +0.241 | 0.219, 0.342, 0.493, 0.567, 0.809 | +0.274 |
| PLANT2 | 0.126, 0.323, 0.440, 0.468, 0.714 | +0.314 | 0.314, 0.392, 0.404, 0.458, 0.784 | +0.090 |
| PLANT3 | 0.226, 0.320, 0.401, 0.416, 0.724 | +0.175 | 0.252, 0.300, 0.381, 0.419, 0.822 | +0.129 |
| NOISElo | 0.278, 0.402, 0.842, 0.865, 0.965 | +0.563 | 0.253, 0.340, 0.822, 0.817, 0.945 | +0.569 |
| NOISEhi | 0.123, 0.166, 0.241, 0.244, 0.385 | +0.118 | 0.160, 0.157, 0.223, 0.244, 0.476 | +0.063 |
| AMBIG1 | 0.148, 0.459, 0.604, 0.609, 0.800 | +0.456 | 0.137, 0.424, 0.663, 0.687, 0.852 | +0.526 |
| AMBIG2 | 0.160, 0.372, 0.519, 0.537, 0.749 | +0.359 | 0.171, 0.352, 0.568, 0.579, 0.852 | +0.397 |
| six made-up quantities | 0.147, 0.226, 0.295, -, 0.713 | +0.147 | 0.222, 0.287, 0.345, -, 0.829 | +0.123 |

- INSIDE: nothing adopted in either mode (best evidence 3.4 and 5.5 against 14.7), predictions identical to BASE.
- NULL finished on 13 of the 24 stream-modes before registration (INSIDE, BROAD, DIAL, CONST, PLANT1 and AMBIG1 in
  both modes, AMBIG2 shared; 78 searches). It adopted nothing; its best evidence was 6.2 against 14.7. The other 11
  were stopped unread to free the machine.
- The constant of `sin(3.3 x3)` came out as 3.305, 3.302, 3.301 and 3.298 in the four streams that carry it at
  noise 0.1 and 0.03, shared window included. The look-alike of the earlier development stream did not recur.
- Planted single terms: 12 of 12 identified (agreement 0.997 or more). Planted families: the right family adopted
  as a FAMILY in 11 of 12. The eight members a family keeps do not cover a wide dial range well: over five draws of
  the dial the median agreement was below 0.98 for seven of the twelve (least 0.848), and the worst draw was below
  0.9 for most. The registration first drafted "identified" for such kinds on the worst draw; it now uses the
  median (section 4), a choice made after seeing this.
- A number for the fleet was read as a TERM in 23 of 24 cases; a dial per system as a FAMILY in 15 of 18
  (`x2^t` with t between -1.8 and -0.3 was read as one term in both modes).
- Over the 35 lab-written kinds that have a true term: 30 identified with a shared window, 28 with windows spread.
- Terms with a twin: all 16 identified, 8 of 8 with a shared window. In one case of 16 the member adopted was not
  the term itself: `1/(1+(x1-x3)^2)` stood for `exp(-(x1-x3)^2)`, which it matches to 0.997 on the box.
- BIG, which has no pooling, got a mean gain of +0.093 on BROAD, DIAL, CONST and PLANT1 to PLANT3 against INV's
  +0.224 and GIVEN's +0.264; on the twin streams +0.247 against +0.434. The lab had drafted the expectation that
  BIG would get under a third of INV's gain. The rehearsal said about four tenths, and H8 was rewritten as
  registered.
- Kinds inside the language: INV minus BASE between -0.060 and +0.054 over 20 stream-modes, mean -0.004.
- The quantity no candidate equals (`1/(x1+x2+x3)`): -0.049 and -0.035.
- The six made-up quantities: four within reach by the classes of section 4 gained +0.04 to +0.41 (mean +0.21 in
  each mode); two beyond reach changed by -0.08 to +0.07, and their log loss outside got worse in all four cases.

**The witness changed.** Until the rehearsal, "right" was measured once the library was taken out of both the true
term and the adopted one. By that measure `tanh(x1)` adopted for `exp(-1.7 x1)` looked like an impostor (0.988). As
functions on the box the two agree to 0.999 up to scale and offset, and predictions made with either are the same.
The registered witness compares the functions whole; the earlier measure is still reported beside it.

**Twins changed.** The first twin streams defined a twin by agreement once the library was taken out. A short run
(140 systems) picked the right member for three of four such pairs under a shared window, so the definition was
tightened to the one in section 4 and the streams were drawn again.

**Seconds.** Per part of 600 systems, on a loaded four-CPU machine: BASE 1 to 2, GIVEN 2 to 35, BIG 32 to 50, INV
229 to 489, NULL 256 to 610.

**The run order was rehearsed** from the first step to the last with the files of this registration on streams of
200 systems, other development seeds and the six made-up quantities in two pretend cohorts. Every step ended with
status 0 and 9 of 9 checks passed. Its shuffled control adopted nothing in 52 searches (best evidence 6.0). At a
third of the registered length, with two searches and 100 scored systems a stream, 14 of the 21 expectations held,
four failed (H8, H9, H12, H13) and three were void. No threshold was changed after it.

## 8. Prior art (context)

Finding the terms of a law from data, given a library of candidate functions, is sparse identification
(Brunton, Proctor and Kutz 2016) and equation discovery before it (Langley, Simon, Bradshaw and Zytkow 1987;
Schmidt and Lipson 2009; Udrescu and Tegmark 2020). Bayesian versions weigh sparse models by marginal likelihood,
as the tool's language class does. Pooling many small datasets that share a structure and differ in their
coefficients is the hierarchical or mixed-effects model, and empirical Bayes when the shared part is estimated
from the pool (Robbins 1956; Efron and Morris 1973; Lindstrom and Bates 1990 for nonlinear laws). The question
"is this parameter one number for the population or a property of each unit" is the choice between a fixed and a
random effect in that literature, which is the TERM and FAMILY hypotheses here. Sparse identification from several
trajectories with a shared support is group sparsity and its descendants. A null made by permuting a candidate's
values is a permutation test, and requiring a real variable to beat synthetic copies of itself is the idea behind
knockoffs (Barber and Candes 2015). That extrapolation needs data from more than one regime is as old as
experimental design; in machine learning it is the premise of invariance across environments (Peters, Buhlmann and
Meinshausen 2016). Growing a library of reusable parts across problems is DreamCoder (Ellis et al. 2021), and the
pooled measure is an e-value mixed over an unknown share (Vovk and Wang 2021), as in ARC-14.

None of that is claimed as new, and these are cited from memory as context: none was re-read for this registration.
What ARC-15 measures is narrower. A tool whose language is too small meets a fleet it cannot partition. Does
evidence pooled over the unpartitioned fleet (1) find the missing term among 2,701 candidates when no member's
eight points can, (2) stay quiet when nothing is missing and when the candidates are shuffled, (3) tell a constant
from a property of the system, (4) say something true about conditions no member has seen, and (5) reach
quantities written by authors who never saw the candidates?

## 9. Run plan and costs

`SCRATCH=<dir> bash run15.sh`: verify the hash lists (this folder's and the blind authors'); build the predictions
(every stream, window mode and arm is a part of its own, seeded on its own and written as it finishes, four at a
time); run `check15.py`, `analyse15.py`, `score15.py`. CPU only, no training, no outside calls. Rehearsal timings on
development seeds, per part of 600 systems: BASE 1 to 2 seconds, GIVEN 2 to 35, BIG 32 to 50, INV 229 to 489, NULL
256 to 610. With the blind streams the run is expected to take about two hours on four CPUs.

Committed afterwards: `results/analysis15.json`, the logs, the score table and the hash of the predictions file
(the file itself is not committed).

## 10. Disclosures

- **Every true term of a lab-written kind is a candidate.** The streams other than the blind ones draw their terms
  from the tool's own candidate set (or, for constants off the grid, from its families). H1 to H14 therefore test
  whether the search finds what it is able to represent. Only the blind streams test whether the candidates reach
  what other authors write, and `1/(x1+x2+x3)` is the one lab-written quantity outside them.
- **The brief names the setting.** It tells authors that the response is a constant plus up to two quadratic terms
  plus c times h, and lists the numpy functions allowed. Authors who follow it write in a vocabulary close to the
  candidates'. It does not show the arguments, the functions or the dial grids the candidates use.
- **The lab's authors are fresh instances of the same model family as the author of the tool.** They are blind to the
  tool but may share its author's habits: in ARC-14 four such authors wrote the same rule. They were told not to
  read files or use tools and asked to declare it; that is an instruction, not isolation. Each reported that an
  index of the titles of this lab's notes was in its context.
- **The outside authors are not naive.** One has reviewed this lab's earlier experiments, source included. The other
  had read that author's submission before writing. Both had read the lab's public results for ARC-12 to ARC-14.
  Neither had seen ARC-15's tool, candidates or registration: the tool was in the public repository as a snapshot
  from commit `5e5f0036`, and whether an author opened it rests on the author's statement.
- **The lab read the replies before the freeze**, without running them. What it saw is listed in
  `blind/AUTHORS.md`. Five things were settled after reading.
  1. Each cohort got streams of its own.
  2. The witness, the twin definition and the class measure were moved from "once the library is taken out" to
     whole functions. The reason was the rehearsal and the short run (section 7), both on made-up quantities. The
     change came after the lab authors' replies had been read, in the working session in which the outside authors'
     replies arrived. The lab does not claim it preceded the reading of any reply and cannot show that reading
     them had no part in it.
  3. "Identified", for a kind with a dial per system, was moved from the worst of five draws to the median, for
     the reason in section 7.
  4. A descriptive column was added to the class table: the best candidate once the library is taken out. One
     reply contains a one-sided excess, `max(x1 - x2, 0)`, which is half of `|x1 - x2|`, a candidate, plus a linear
     part the library has. By the registered class, which compares functions whole, the lab expects that quantity to
     fall short of `term`. The class definition and its thresholds were left as they were when the column was
     added; the column is there so that the report can say so.
  5. Every expectation of section 5 was written after all eight replies had been read, with thresholds from the
     rehearsal on made-up quantities. The lab had opinions about the replies when it wrote H15 to H21 (for
     instance that several quantities have kinks no candidate has). The class thresholds 0.99 and 0.95 were fixed
     before any reply arrived.
  `tool15.py`, and with it the candidates, the evidence measure and the adoption rule, has not changed since
  before the brief was committed.
- **Identification is judged on the best adopted member**, chosen with knowledge of the true term. The tool's
  predictions use all adopted classes with learned weights. A kind can be identified and gain little, or gain
  without being identified. Both are reported.
- **0.98 on the box is not exactness.** Two functions that agree to 0.98 up to scale and offset differ by 0.14 of a
  spread. For a law with a large coefficient that is more than the tolerance of a hit.
- **The threshold's guarantee is conditional.** The union bound holds when the present mixture describes the systems
  that do not use the candidate. In a fleet that misses a term it does not, which is why the condition on shuffled
  twins exists. That condition is empirical: its only test here is H2.
- **Approximations are adopted.** When no candidate equals the true term, the tool can adopt one that fits inside the
  measured windows. Development saw this on every stream that has such a kind, and saw the log loss outside get
  worse (H21).
- **A family keeps eight members.** A property that varies widely across systems is covered unevenly (section 7).
- **At most eight hypotheses are held**, four adopted a search. A stream with many missing terms could fill the limit
  with approximations before a right term is found.
- **The two modes differ in geometry** (section 4). Nothing compares a level across modes.
- **Kinds per stream differ.** A blind stream of the outside cohort has four kinds beside the three in the language,
  so each of its kinds is met about 85 times in 600 systems; a stream of six kinds, about 65 times. More sightings
  mean more evidence. The cohorts are not compared on levels for that reason either.
- **One fleet size, one sample size, three noise levels.** Eight points a system and 600 systems. With fewer of
  either the evidence would pass the threshold later or not at all.
- **The oracle knows the form of each law**, dial included. It is a ceiling for eight noisy points, not for the tool:
  on a finite stream a tool can land above it by chance on a kind.
- **BIG is one way to do without pooling**, not the only one. It gives each system all 2,701 candidates under a
  uniform prior. A sharper single-system method might do better.
- **Timing was measured on a loaded machine** and is indicative.
- Predictions are stored in single precision.
- The setting is still synthetic: the laws, the noise and the fleets are generated. What ARC-15 removes is the toy's
  exactness, not the gap to data from a real instrument.

## 11. Deviation policy

Any change after this commit is recorded in RESULTS.md with its reason. A crashed step is rerun unchanged and the
crash is reported; parts already written are kept, since each part depends only on its own seed. The TEST streams
are generated once. The blind authors' files are not edited after they are hashed, and no quantity is added,
removed or reordered by hand. Quantities that arrive after the freeze commit are not part of this run; if any do,
they are run later as a separate cohort under this same frozen code and reported under that label.

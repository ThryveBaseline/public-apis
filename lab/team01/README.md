# TEAM-01: assembling a team, and predicting who will add something new

A separate research line of this lab. It uses public evidence only: per-item
benchmark results from a public bucket, and this lab's own public record.
No provider is called. The one use of a model is in `CATCHES.md`: two
fresh instances of this session coded this lab's own public record.
Nothing from any custody directory of the lab's other experiments is
opened.

- `PREREG.md`: the predictions, frozen before the confirmatory source was fetched.
- `RESULTS.md`: the confirmatory outcome. Verdict by the registered rule: supported. One rule below is qualified there.
- `CATCHES.md`: this lab's own public correction record, coded by finder and defect class. Materials in `catches/`.
- `fetch_helm.py`, `team01.py`, `sim_worlds.py`: data step, analysis, instrument test.
- `posthoc_weak_third.py`: one analysis added after the results (`RESULTS.md` section 8).
- `dev_lite_v1.13.0.json`: development output. Members are labelled by accuracy rank and makers by an index.

## 1. The question

A system can call several members that differ in accuracy, availability,
latency, failure modes and the kind of reasoning they are good at. Which
should it call, in what order, and when should it stop? In particular:
can it tell which member will contribute something new before calling
it?

Two observations from sibling sessions of this lab's network prompted
the question.

- Selective escalation: calling a further member only when a signal
  says the current answer is in doubt, and not on every item.
- One case in which a third reviewer caught a defect that the author and
  an earlier reviewer had both missed. The defect was a check validated
  outside the regime where it matters. The earlier reviewer had found
  several arithmetic and definitional errors in the same document. The
  third reviewer was slower and not the stronger of the two by
  reputation. It is one observation.

## 2. Three explanations for "the weaker one found what the stronger ones missed"

1. **Complementary competence.** The weaker member really is better on
   this kind of item.
2. **Chance.** With many members and many items, some weak member hits
   any given miss. Picked after the fact, it looks like a specialist.
3. **The miss was not a miss.** The answer key or the checker was wrong.
   A member that guesses matches a wrong key more often than a member
   that knows the answer. The stronger the team, the larger the share of
   its remaining "misses" that are of this kind.

The three predict different things. Under (1) the advantage repeats on
new items of the same kind. Under (2) it does not. Under (3) a weak
member rescues the team as often as a strong one does, because the
rescue has nothing to do with skill. Section 6 measures each.

## 3. A frame for assembling the team

**With a checker.** When a find can be verified (a proof checks, a test
passes, a flagged defect can be confirmed), the team's value is
coverage: an item is solved if any member solves it. The value of
calling member *j* after team *S* on an item is

    P(S has failed | what is observable) × P(j succeeds | S failed) × P(j answers at all)

divided by the expected time or cost of the call. Selective escalation
works on the first factor. Predicting a member's new contribution is the
second. Availability is the third.

For members whose successes are independent, the order that finds a
solution at least expected cost is by decreasing chance of success per
unit cost (Simon and Kadane 1975). When successes overlap, the chance
must be the chance on what is still unsolved, and choosing greedily on
that is within a factor of four of the best order, which is the best
guarantee possible (Feige, Lovász and Tetali 2004).

**Without a checker.** The team must settle on one answer, for example
by plurality. A member can now only help by changing the vote, and a
member that is often wrong can change it for the worse.

**Availability and latency.** This lab's three public qualification
rounds (`../veritas/mr/asm01/q1`, `q2`, `q3`) give a small, concrete
picture. Of ten route-rounds, six delivered a correct module (within 2
to 6 seconds where the time was recorded), one delivered a module that
was wrong, and three delivered nothing: two routes failed in transport
after about 150 seconds on each of two attempts, and one was refused
after 1 second. Self-reported identities did not match the provider's
record.

The expected cost of a call is therefore not its usual latency. It is
`a·t + (1 − a)·T`, where `a` is availability, `t` the time when it
answers and `T` the time lost when it does not. Illustrative arithmetic
on those figures: a member that answers one time in three in 2 seconds
and otherwise times out at 150 seconds costs about 100 seconds per call.
Against a member that always answers in 6 seconds and is equally likely
to solve what the team missed, its value per second is about fifty times
lower. Capping its timeout at 10 seconds brings that to about four
times. So a member that fails slowly belongs last or in parallel, and a
member that fails fast costs little to try. Calling in parallel and
taking the first answer is the standard remedy for slow tails (Dean and
Barroso 2013).

**A reference point.** If each member had one ability and items differed
only in difficulty, the best member to add would always be the most
accurate one left. "Complementarity" means a departure from that. The
analysis simulates such one-ability worlds, fitted to the real data, and
compares.

## 4. Prior art

Sources were checked by search in this session. Where only an abstract
or summary was read, the statement is limited to what it says.

**Contribution is not rank.** In algorithm portfolios a solver's value is
its marginal contribution to the portfolio, and a solver that is poor on
average can contribute much while the top solver contributes little (Xu,
Hutter, Hoos and Leyton-Brown 2012; Fréchette and co-authors 2016, using
Shapley values). Brill and Wu (1998) measured how complementary the
errors of three taggers were and built a better combined tagger from it.
Caruana and co-authors (2004) select ensemble members greedily by what
they add, and warn that this overfits the set used to choose.

**Why failures coincide.** Eckhardt and Lee (1985) showed that versions
built independently still fail together, because some inputs are harder
for everyone. Littlewood and Miller (1989) showed that forcing different
methods can push the dependence below what independence would give.

**Language models make similar mistakes.** On one leaderboard, two models
agree 60% of the time when both are wrong, more so when they share a
provider or architecture, and more accurate models are more alike (Kim,
Garg, Peng and Garg 2025). Model judges favour models similar to
themselves, and mistakes are becoming more similar as capability rises
(Goel and co-authors 2025). Mixing different models can do worse than
sampling the single best one repeatedly (Li and co-authors 2025).

**Routing.** On RouterBench and its successors, learned routers barely
beat the best single model and trail an oracle by 10 to 30 points (Hu
and co-authors 2024, and 2026 follow-ups). Cascades query models in
order and stop when an answer is judged reliable (FrugalGPT). RouteLLM
learns to route between a strong and a weak model. Agreement within an
ensemble can serve as the signal to stop or to escalate, with no
training (Kolawole and co-authors 2025). A 2026 evaluation of escalation
signals reports that on a synthetic benchmark a rule using question
difficulty alone, with no model involved, matched a much more elaborate
signal, and offers checks against that kind of false positive
(Pishehvar, Morandi and Viswanathan 2026). Item response models have
been used to shrink benchmarks and to route (Polo and co-authors 2024;
Song and co-authors 2025).

**Teams.** The most accurate assistant is not always the best teammate
for a person (Bansal and co-authors 2021). Groups often fall short of
what pooling their members' abilities would predict (Lorge and Solomon
1955). The claim that diversity beats ability (Hong and Page 2004) has
been disputed on its mathematics (Thompson 2014). For multi-agent
systems, a predictive model fitted across configurations explains about
half the variance, and coordination hurts on sequential tasks (Kim and
co-authors 2025).

**Review.** Giving human reviewers different perspectives beat ad hoc
reading in the original study and its replications, but the evidence
that different perspectives find different defects is weak or mixed, and
one replication estimated that about 30 subjects are needed to detect
small differences between perspectives (Basili and co-authors 1996, and
replications). On real errors in scientific papers, current models reach
at most 21% recall and 6% precision (Son and co-authors 2025).

**Wrong keys.** An estimated 6.5% of questions in a widely used
multiple-choice benchmark contain errors (Gema and co-authors 2025).
After cleaning fifteen benchmarks, for most of them more than half of
the model failures were attributable to label noise (Vendrow and
co-authors 2025).

**What we did not find.** A held-out measurement of how much of a
member's new contribution is predictable before the call, split into
accuracy, maker, task type and a remainder, with a one-ability
reference. A way to tell the three explanations of section 2 apart in
ordinary benchmark data. The worth of a dissenting flag as a function of
the sender's strength. How many observed team misses it takes to
establish that a reviewer has a distinctive strength. These are what the
analysis adds. Not finding them is not proof that they do not exist.

## 5. What public answer data can and cannot represent

A benchmark answer is an assertion. Every member says something about
every item. The observed review catch was about an omission: something
needed was absent, and the earlier reviewers said nothing. Silence is
not an answer that can be compared. Everything below is about explicit
answers. `PREREG.md` section 8 gives the design of the test that the
omission case needs. `CATCHES.md` looks at the omission case in the only
record of real catches this lab can use without calling a reviewer: its
own.

## 6. Development results

Source: HELM Lite v1.13.0, public bucket. 88 members with complete
results, 19 makers, 5,551 items in 20 scenarios: 1,437 with free-form
answers (two mathematics sets) and 4,114 multiple choice. The ten most
accurate members score 0.770 to 0.792 overall, the median member 0.64.

Method in one paragraph. Items are split at random into a calibration
half and a test half, 200 times. Incumbent teams are chosen on the
calibration half: the ten best members singly, the ten pairs among the
best five, and the best member with the best member from another maker.
Each rule picks one further member using calibration items only. The
score is the number of test items the team missed that the pick gets
right, per 1,000 test items. Intervals come from resampling items.
`sim_worlds.py` checks the code on worlds with planted structure: 17 of
17 checks pass. Nine expectations were written before the development
results were tabulated (sha256 `61c62da5…`, stamped 2026-12-17 01:54
UTC). Their scoring is at the end of this section.

### 6.1 Who to add, when a find can be checked

Free-form items, where a blind guess is almost never right.

| Rule for choosing the next member | New finds per 1,000 items |
|---|---|
| Most accurate remaining (ACC) | 28.5 [22.3, 35.3] |
| Most accurate from another maker (FAM) | 29.1 [22.9, 36.0] |
| Most calibration items found that the team missed (RES) | 29.1 [22.6, 34.5] |
| Best for each scenario (ROUTE) | 27.1 [22.5, 35.1] |
| A random member | 14.9 [12.8, 18.8] |
| Best single member in hindsight (ORACLE) | 32.9 [30.1, 42.1] |

- RES minus ACC: +0.6 [−6.5, +3.9]. FAM minus ACC: +0.6 [−0.3, +1.8].
  ROUTE minus ACC: −1.4 [−5.8, +4.5]. None is distinguishable from zero.
- The best addition in hindsight is a member from the less accurate half
  in 0.4% of cases. Its median accuracy rank among 87 candidates is 4.
- In a simulated world with one ability per member, ACC would add 41.8
  per 1,000. The real figure is 28.5. Strong members share more misses
  than difficulty alone explains.

So where finds can be checked and cannot be guessed, the best next
member is one of the strongest, and no rule tested beats "the most
accurate one left" by a margin that can be seen with 1,437 items.

### 6.2 The same analysis on multiple choice is misleading, and why

On the multiple-choice items RES beats ACC by 18.6 [5.1, 40.7] per
1,000, and its pick comes from the less accurate half 39% of the time.
That looks like weak members contributing a great deal. It is mostly
explanation 3 of section 2.

On items that two of the five best members both get wrong, how often is
a third member right?

| Items | Third is one of the ten best | Third is from the less accurate half | Ratio |
|---|---|---|---|
| Free-form, all | 0.253 | 0.111 | 0.44 |
| Mathematics problems | 0.233 | 0.063 | 0.27 |
| Arithmetic word problems | 0.228 | 0.134 | 0.59 |
| Science questions, 4 options | 0.381 | 0.243 | 0.64 |
| Medical questions | 0.265 | 0.202 | 0.76 |
| General knowledge, 4 options | 0.209 | 0.207 | 0.99 |
| Legal classification, mostly 2 options | 0.175 | 0.202 | 1.16 |
| Multiple choice, all | 0.201 | 0.208 | 1.03 |

Where a miss reflects difficulty, a strong member rescues the team far
more often than a weak one. Where the ratio is near 1, being strong does
not help at all on the team's misses. That is what guessing against a
key looks like, and what a wrong key looks like. The ratio is a cheap
diagnostic of whether a benchmark's "complementarity" means anything.

Two further signs:

- In multiple choice, a member's accuracy barely predicts its new finds
  (rank correlation 0.09), while its new finds on one half of the items
  predict its new finds on the other half very well (0.87). Something
  stable and unrelated to skill is at work. A member with a fixed lean
  toward one answer reliably "finds" the items where the team leans the
  other way.
- On the free-form items, 14 of 1,437 have at least eight of the ten
  best members giving one identical answer that is marked wrong. Of the
  43 items the two best members both miss, a third (14) are of that
  kind.

### 6.3 How much can be predicted before the call

Free-form items. For each incumbent team, each candidate has a hit rate
on the team's misses in each half of the items.

| Quantity (rank correlation across candidates) | Real data | One ability per member | One ability per member and domain |
|---|---|---|---|
| Accuracy predicts new finds on unseen items | 0.74 | 0.93 | 0.87 |
| Part of new finds that is stable and not explained by accuracy | 0.31 | 0.03 ± 0.03 | 0.16 ± 0.03 |
| The same after removing the maker effect | 0.29 | | |

Each half held about 40 team misses.

- Accuracy alone ranks candidates well. This is the main predictor.
- There is something stable beyond accuracy: 0.31 against 0.03 in a
  world with none. About half of it is the member's profile across the
  two task types. The maker explains a little more.
- It is weak at this sample size. By the Spearman-Brown relation, a
  stable signal of 0.31 from 40 misses per half becomes 0.5 at about 90
  misses and 0.8 at about 360. From two misses it is 0.02. A reviewer's
  distinctive strength cannot be read off a handful of catches.

**Maker.** At matched accuracy (within 0.03), a candidate from the same
maker as the incumbent recovers fewer of its misses than a candidate
from another maker: −0.037 [−0.040, −0.032] in hit rate over 69 matched
pairs. Free-form −0.046, multiple choice −0.029. This agrees with the
correlated-error literature.

**Agreement.** Two of the five best members as incumbents, a third from
the rest of the ten best.

| | Multiple choice | Free-form |
|---|---|---|
| Incumbents give the same answer | 81% | 91% |
| They are wrong when they agree | 17% | 2.3% |
| The better one is wrong when they disagree | 55% | 45% |
| Third is right, after they agree on a wrong answer | 0.20 | 0.25 |
| Third is right, after they disagree and the better one is wrong | 0.49 | 0.52 |
| Third, when wrong, repeats their shared wrong answer | 92% | 81% |

Agreement between two strong members is the strongest sign seen here
that a third will add little. When they agree and are wrong, a third
strong member usually makes the same mistake.

### 6.4 Selective escalation, in these terms

- Under plurality voting, a third vote cannot change the result when the
  first two agree. Calling the third only on disagreement gives exactly
  the same answers as always calling it, and saves 81% of third calls on
  multiple choice and 91% on free-form.
- The third vote, on the items where it is used, gains 17.4 [7.9, 27.8]
  accuracy points per 1,000 items over the better incumbent alone when
  the third is the most accurate remaining member. Choosing the third by
  its measured effect on the vote, or from another maker, is not
  distinguishably better (+2.2 [−6.3, +13.3] and +3.1 [−2.3, +11.8]). A
  random third gains 2.0.
- What escalation on disagreement cannot reach is the case where the two
  agree and are wrong: 14% of multiple-choice items and 2% of free-form
  items here. More votes from similar members do not fix it.

### 6.5 What a dissenting voice is worth

Take the items where two of the five best give the same answer. A third
member "flags" an item when its answer differs. How often does it flag
when the pair is wrong, and when the pair is right?

| Third member | Flags when pair wrong | Flags when pair right | Likelihood ratio | Flags to check per true flag |
|---|---|---|---|---|
| Multiple choice: one of the ten best | 0.27 | 0.08 | 3.5 | 2.4 |
| Multiple choice: rest of the upper half | 0.33 | 0.16 | 2.0 | 3.4 |
| Multiple choice: lower half | 0.49 | 0.39 | 1.3 | 4.8 |
| Free-form: one of the ten best | 0.36 | 0.05 | 7.9 | 6.5 |
| Free-form: rest of the upper half | 0.46 | 0.13 | 3.5 | 13.6 |
| Free-form: lower half | 0.75 | 0.50 | 1.5 | 30.3 |

A weak member flags more of the team's real errors than a strong one
does. It also flags half of what the team got right. Its flag carries
almost no information. Whether it is worth calling depends on one
number: what it costs to check a flag. If checking is nearly free, a
high-recall weak member has value. If each check takes real work, thirty
checks per true catch does not.

Among the ten best, a third member from another maker flags more of the
pair's wrong answers than one from the same maker, at the same share of
true flags (multiple choice 0.29 against 0.21; free-form 0.37 against
0.34).

### 6.6 Order and time

Three calls, one at a time, stopping at a verified find, all items.
Ordering by accuracy reaches 87.5% coverage at 3.1 seconds per item.
Ordering greedily by new finds per second reaches 87.7% at 0.5 seconds.
Ordering greedily by new finds reaches 92.2% at 2.7 seconds. These use
the benchmark's own recorded runtimes and include the multiple-choice
items, with the caveat of 6.2.

### 6.7 The nine expectations written before the results

| | Expectation | Stated probability | Outcome |
|---|---|---|---|
| E1 | task-type weighting beats accuracy, pooled | 0.70 | +15.7 [−0.6, +27.4]: positive, interval touches 0 |
| E2 | item-level novelty beats accuracy | 0.75 | pooled yes (+28.1 [8.9, 40.8]), but from guessable items; free-form no |
| E3 | item-level novelty beats task-type weighting | 0.55 | pooled yes (+12.3 [4.8, 22.6]), same caveat |
| E4 | with 100 calibration items novelty is worse than accuracy | 0.70 | wrong: +12.9 pooled |
| E5 | no advantage for novelty in a one-ability world | 0.95 | right: −1.0 ± 0.7 |
| E6 | same maker recovers fewer misses | 0.85 | right |
| E7 | free-form: a weak pick beats accuracy in 10% of cases or more | 0.15 | did not happen: 0.05% |
| E8 | third is right less often after shared wrong answer | 0.90 | right: 0.20 against 0.49 |
| E9 | weak members reach more of the team's misses than a one-ability world predicts | 0.65 | not established: free-form yes (0.74 against 0.53 ± 0.07), pooled no, and 1.7 standard deviations after removing label-suspect items |

E2 to E4 were the expectations I most wanted to be true, and they are
the ones the data qualified. The pooled advantage of novelty selection
is real as arithmetic and empty as evidence of complementary skill.

## 7. Provisional rules for assembling a team

These rest on one public source and are provisional until `RESULTS.md`.

> **Status after the confirmatory run (2026-12-17).** `RESULTS.md`
> section 6 goes through the seven rules. Six stand. Rule 2 is
> qualified: ordering by new finds per second is right when calls
> continue until a find, and loses coverage under a cap on the number of
> calls. Rule 7 gains an addition. The text below is as it was written
> before that run.
>
> **Correction (2026-12-18, raised by the other lab's review of
> `458c9116`).** Rule 2 is proved only when members' successes are
> independent and calls continue until a find, as the frame above says.
> With overlapping successes it is a heuristic within a factor of four of
> the best order. Rule 7's "about a hundred team misses" is one observed
> point for benchmark items. It is not a threshold for other records.
> Both corrections are set out in `RESULTS.md` sections 4.6 and 6.

1. **Pick the next member by accuracy, then prefer a different maker.**
   Do not add a weak member for the sake of variety.
2. **With a checker, order calls by chance of a new find per second of
   expected cost**, counting the time a failed call wastes. Put members
   that fail slowly last or in parallel.
3. **Without a checker, call a third member only when two disagree.**
   Nothing is lost and most third calls are saved.
4. **Agreement between two strong members is where further votes are
   worth least and where the remaining errors hide.** For high stakes,
   use a different kind of check there, not another opinion of the same
   kind.
5. **Price a reviewer's flags.** A reviewer is worth calling when its
   flags are cheap to check or seldom false. Recall alone is not a
   reason.
6. **Before crediting a weak member with a strong team's miss, ask
   whether the key is right.** Among a strong team's last few misses,
   a good share are not misses.
7. **Do not infer a reviewer's specialty from a few catches.** About a
   hundred team misses are needed before a distinctive strength shows.

On the observed review catch: it is one case, so by rule 7 it says
nothing yet about that reviewer's specialty. By rule 5 it may still have
been the right call, because that kind of flag (a control is missing) is
cheap to check once raised. And the reviewer came third, after the
document had been cleaned of eight other errors, so who reviewed and
when they reviewed cannot be separated.

## 8. Limits

- One development source. Members' results come from one run each, so
  nothing here separates a member's stable errors from run-to-run noise.
- "Maker" is read from the name prefix in the source.
- Free-form results rest on mathematics problems only.
- Short answers are extracted by rule. The checks are in the output
  (`answers`): all answers readable, and two members marked right gave
  the same short answer in 98.3% of free-form cases.
- Runtimes are the benchmark's recorded means and depend on the serving
  setup at the time.
- The availability figures are ten route-rounds from this lab's own
  qualification rounds. They illustrate the arithmetic. They are not a
  survey.
- Everything is about explicit answers. See section 5.

## Sources

- Simon and Kadane 1975, *Optimal problem-solving search: all-or-none solutions*: https://dblp.dagstuhl.de/rec/journals/ai/SimonK75.html
- Feige, Lovász and Tetali 2004, *Approximating min sum set cover*: https://tetali.math.gatech.edu/PUBLIS/mssc_final.pdf
- Dean and Barroso 2013, *The tail at scale*: https://research.google/pubs/pub40801/
- Xu, Hutter, Hoos and Leyton-Brown 2012: https://www.cs.ubc.ca/%7Ehoos/Publ/XuEtAl12-preprint.pdf
- Fréchette and co-authors 2016: https://ojs.aaai.org/index.php/AAAI/article/view/10440
- Brill and Wu 1998: https://aclanthology.org/C98-1029/
- Caruana and co-authors 2004: https://icml.cc/Conferences/2004/proceedings/abstracts/345.htm
- Littlewood and Miller 1989 (and Eckhardt and Lee 1985): https://ntrs.nasa.gov/citations/19900036555
- Kim, Garg, Peng and Garg 2025: https://proceedings.mlr.press/v267/kim25e.html
- Goel and co-authors 2025: https://proceedings.mlr.press/v267/goel25b.html
- Li and co-authors 2025 (Self-MoA): https://arxiv.org/abs/2502.00674
- Hu and co-authors 2024 (RouterBench): https://arxiv.org/html/2403.12031v2 ; a 2026 follow-up: https://arxiv.org/html/2601.07206
- RouteLLM: https://arxiv.org/html/2406.18665v3
- Kolawole and co-authors 2025, *Agreement-based cascading*: https://arxiv.org/abs/2407.02348
- Pishehvar, Morandi and Viswanathan 2026: https://arxiv.org/pdf/2610.07354
- Polo and co-authors 2024 (tinyBenchmarks): https://arxiv.org/pdf/2402.14992 ; Song and co-authors 2025 (IRT-Router): https://aclanthology.org/2025.acl-long.761
- Bansal and co-authors 2021: https://ojs.aaai.org/index.php/AAAI/article/view/17359
- Lorge and Solomon 1955: https://econpapers.repec.org/RePEc:spr:psycho:v:20:y:1955:i:2:p:139-148
- Thompson 2014 on Hong and Page 2004: https://users.wfu.edu/gemmerj/files/S23/FYS/Thompson.pdf
- Kim and co-authors 2025, *Towards a science of scaling agent systems*: https://arxiv.org/abs/2512.08296
- Basili and co-authors 1996, *The empirical investigation of perspective-based reading*: https://doi.org/10.1007/BF00368702 ; a replication: https://core.ac.uk/works/31885195
- Son and co-authors 2025 (SPOT): https://arxiv.org/abs/2505.11855
- Gema and co-authors 2025, *Are we done with MMLU?*: https://arxiv.org/abs/2406.04127v3
- Vendrow and co-authors 2025, *Do large language model benchmarks test reliability?*: https://arxiv.org/abs/2502.03461

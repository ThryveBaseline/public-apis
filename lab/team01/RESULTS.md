# TEAM-01 results: the confirmatory run

**Verdict by the registered rule: Supported.** All five predictions in
`PREREG.md` hold on the second public release. One of nine side
expectations failed outright, and it changes one of the rules in
`README.md` section 7.

## 1. What was run

| | |
|---|---|
| Registration commit | `3cf2d999`, pushed 2026-12-17 02:40:53 UTC |
| Fetch | started 02:41:00 UTC, ended 02:41:11 UTC, with the committed `fetch_helm.py` |
| Analysis | 02:41:50 to 02:43:51 UTC, with the committed `team01.py` |
| Code hashes | unchanged from `PREREG.md` section 3 |
| Compact item file, sha256 | `bf8e4c25baeb42e0b6fefafc8fbc201c8fa5bdb8fae9439ef0c365ba39413648` |
| Fetch manifest, sha256 | `a5790e222cb7d344688c48ea015ac6097b10b9138ab8497a8184b385f9a99ff5` |
| Output | `confirm_capabilities_v1.15.0.json` |

Source: HELM Capabilities v1.15.0. 68 members from 15 makers, 2,446 items
in three scenarios: 1,000 free-form mathematics problems, 446
four-option science questions and 1,000 ten-option questions. The ten
most accurate members score 0.72 to 0.78 overall. The median member
scores 0.54.

Two things went as `PREREG.md` said they would.

- The science questions' answer text is encrypted in the source. The
  analyses that compare answers therefore use the ten-option scenario
  alone: 59 members, 99.3% of the ten best members' answers read, and
  two members who are both marked right give the same letter in 99.95%
  of cases.
- Free-form answers are expressions. Two members who are both right
  give the same string only 64% of the time, so the answer-comparing
  analyses are not valid for the free-form view. They are in the JSON
  and are not used.

## 2. The predictions

| | Field | Development | Holds if | Confirmatory | |
|---|---|---|---|---|---|
| P1 | best addition in hindsight is from the less accurate half | 0.004 | < 0.10 | 0.000 | holds |
| P1 | a pick from the less accurate half beats the most accurate | 0.0005 | < 0.05 | 0.000 | holds |
| P1 | rescue ratio, free-form (lower half ÷ ten best) | 0.44 | ≤ 0.70 | 0.32 | holds |
| P2 | same maker minus other maker, hit rate on the incumbent's misses | −0.037 [−0.040, −0.032] | interval below 0 | −0.025 [−0.031, −0.018], 81 pairs | holds |
| P3 | third right: pair disagrees, minus pair shares a wrong answer | 0.29 | ≥ 0.15 | 0.46 − 0.15 = 0.31 | holds |
| P3 | a wrong third repeats the pair's shared wrong answer | 0.92 | ≥ 0.50 | 0.89 | holds |
| P4a | accuracy predicts new finds (rank correlation) | 0.74 | ≥ 0.50 | 0.57 | holds |
| P4b | stable part of new finds not explained by accuracy | 0.31 against 0.03 ± 0.03 | more than 3 sd above the one-ability world | 0.51 against −0.01 ± 0.04 | holds |
| P5 | likelihood ratio of a flag: ten best, rest of upper half, lower half | 3.5, 2.0, 1.3 | falling, last below 2.0 | 5.9, 3.1, 1.4 | holds |

P1, P2, P3 and P4(a) decide the verdict. P4(b) and P5 are reported
beside it. Nothing was void.

P4(a) holds by its registered threshold on the mean. Its item-resampling
interval is [0.38, 0.69], so the lower end is under the threshold.

## 3. The expectations

| | Expectation | Stated probability | Outcome |
|---|---|---|---|
| E1 | free-form: picking by measured new finds beats picking by accuracy | 0.60 | yes: +6.7 per 1,000 |
| E1b | and its interval excludes 0 | 0.30 | no: [−5.6, +15.1] |
| E2 | all items: most accurate from another maker beats most accurate | 0.70 | yes: +2.1 |
| E2b | and its interval excludes 0 | 0.25 | no: [−4.2, +11.0] |
| E3 | all items: best per scenario beats most accurate overall | 0.60 | yes: +11.7 [0.03, 21.6] |
| E4 | among the ten best, a third member from another maker flags more of the pair's wrong answers | 0.70 | yes: 0.25 against 0.20 |
| E5 | rescue ratio is higher on multiple choice than on free-form | 0.75 | yes: 0.93 against 0.32 |
| E6 | majority vote: ensemble pick minus accuracy pick, interval includes 0 | 0.70 | yes: −1.8 [−14.1, +4.6] |
| E7 | ordering by new finds per second comes within 0.03 of the coverage of ordering by accuracy, in under half the time | 0.60 | **no**: 0.73 against 0.87 coverage |

Across the 15 stated probabilities, 12 outcomes happened. Of the 13 I
put above one half, 12 happened. Neither of the two I put below one half
happened. Mean squared error 0.09.

## 4. What the confirmatory run shows

### 4.1 Who to add

Free-form items. New finds per 1,000 test items when one member is added
to a strong team.

| Rule for choosing the next member | Development | Confirmatory |
|---|---|---|
| Most accurate remaining (ACC) | 28.5 | 68.0 [55.1, 84.9] |
| Most accurate from another maker (FAM) | 29.1 | 74.1 [60.2, 93.4] |
| Most calibration items found that the team missed (RES) | 29.1 | 74.6 [57.6, 88.5] |
| A random member | 14.9 | 23.5 [19.7, 29.7] |
| Best single member in hindsight (ORACLE) | 32.9 | 80.9 [71.5, 98.9] |

- The best addition in hindsight came from the less accurate half in
  none of the splits. Its median accuracy rank among the candidates is
  second.
- RES minus ACC is +6.7 [−5.6, +15.1], positive in 98.5% of the 200
  splits. FAM minus ACC is +6.1 [−4.9, +22.3], positive in 83%. Both
  point the same way as in development and both are larger. Neither
  interval excludes zero at 1,000 items.
- In a simulated world with one ability per member the two differences
  would be −1.7 ± 1.6 and −3.6 ± 3.1. So the sign is not what difficulty
  alone produces.
- The gap between ACC and ORACLE is 13 per 1,000. Measured new finds, or
  simply taking a strong member from another maker, recover about half
  of it on the point estimate.

### 4.2 The rescue ratio by scenario

On items that two of the five best members both get wrong, how often is
a third member right?

| Items | Third is one of the ten best | Third is from the less accurate half | Ratio |
|---|---|---|---|
| Free-form mathematics | 0.121 | 0.038 | 0.32 |
| Ten-option questions | 0.189 | 0.158 | 0.84 |
| Four-option science | 0.199 | 0.206 | 1.03 |

The pattern from development repeats. Where answers cannot be guessed, a
strong third member rescues the team three times as often as a weak one.
On the four-option set, strength makes no difference on the team's
misses, and every tier is right about 20% of the time, which is less
than the 25% a blind guess would give.

The large advantage that picking by new finds showed on multiple choice
in development (+18.6 per 1,000) did not recur: −0.8 [−14.7, +4.4].
`README.md` section 6.2 read that advantage as an artifact of guessing
and of wrong keys. Its failure to repeat is consistent with that
reading.

Members from the less accurate half do reach some of the misses as a
group. On free-form items, at least one of the 34 gets 28% of the two
best members' 215 joint misses, against 16% ± 2% in a one-ability world.
No single one of them is ever the best addition.

### 4.3 How much can be predicted before the call

Free-form items, rank correlation across candidates, test half against
calibration half. Each half held about 136 team misses.

| Predictor of a candidate's new finds on unseen items | Development (40 misses per half) | Confirmatory (136 misses per half) |
|---|---|---|
| The candidate's accuracy | 0.74 | 0.57 |
| The candidate's new finds on the calibration half | 0.71 | 0.70 |
| Stable part not explained by accuracy | 0.31 | 0.51 |
| The same after removing the maker effect | 0.29 | 0.50 |

- Accuracy still ranks candidates, less sharply than in development.
- With more team misses to learn from, a candidate's own record against
  this team's misses predicts better than its accuracy does.
- `README.md` projected the stable part to reach 0.5 at about 90 misses
  per half. By the same relation it would be 0.60 at 136. The observed
  value is 0.51. It is a different benchmark with different members, so
  only the order of magnitude was at stake, and that held.

### 4.4 What a dissenting voice is worth

Ten-option scenario. Two of the five best give the same answer. They are
wrong in 6.3% of those cases. A third member flags the item when its
answer differs.

| Third member | Flags when pair wrong | Flags when pair right | Likelihood ratio | Flags to check per true flag |
|---|---|---|---|---|
| One of the ten best | 0.23 | 0.04 | 5.9 | 3.5 |
| Rest of the upper half | 0.27 | 0.09 | 3.1 | 5.8 |
| Lower half | 0.44 | 0.31 | 1.4 | 11.3 |

A weak member again flags the most real errors and has the least
informative flag.

### 4.5 Agreement and selective escalation

Ten-option scenario, two of the five best as incumbents.

- They agree on 88.5% of items and are wrong on 6.3% of those.
- When they share a wrong answer, a third member from the rest of the
  ten best is right 15% of the time. When they disagree and the first is
  wrong, it is right 46% of the time.
- A third member that is also wrong repeats the pair's wrong answer 89%
  of the time. Chance among nine wrong options is 11%.
- Calling the third member only on disagreement gives the same majority
  answer on every item and saves 88.5% of the third calls.
- For majority voting, no rule for choosing the third member beats the
  most accurate remaining one: ensemble pick −1.8 [−14.1, +4.6], other
  maker −2.8 [−10.3, +6.4].

### 4.6 Order and time: the expectation that failed

Three calls, one at a time, stopping at a verified find, all items.

| Order | Coverage | Seconds per item |
|---|---|---|
| By accuracy | 0.871 | 90.0 |
| Greedy by new finds | 0.874 | 97.6 |
| Greedy by new finds per second | 0.730 | 5.8 |
| By accuracy per second | 0.600 | 4.5 |

In development the fast order gave up two points of coverage for a
six-fold saving in time. Here it gives up 14 points for a sixteen-fold
saving. The strongest members in this release are slow: three calls in
accuracy order take a minute and a half per item. An order ranked by
finds per second fills a three-call budget with fast members that are
weaker.

Ordering by success chance per unit cost minimises expected cost when
calls continue until something is found. It does not maximise coverage
under a cap on the number of calls. I wrote rule 2 without that
condition.

> **Correction (2026-12-18, raised by the other lab's review of
> `458c9116`).** The paragraph above drops a second condition. Ordering
> by success chance per unit cost gives the least expected cost only when
> the members' successes are independent. `README.md` states this in its
> frame. I left it out here and in section 6. When successes overlap, the
> greedy order on what is still unsolved is within a factor of four of
> the best order and can be worse than the best. The reviewer's witness,
> which I recomputed: four cases with probabilities 0.3, 0.3, 0.2 and
> 0.2. Three checks of equal cost. A finds cases 1 and 2, B finds 1 and
> 3, C finds 2 and 4. Greedy starts with A and has expected cost 1.6.
> B then C has 1.5. So rule 2 is proved only for independent successes
> with calls continuing until a find. Otherwise it is a heuristic with a
> known bound. The original text stays as written.

## 5. Sensitivity run, made after the results were seen

16 of the 68 members also appear in the development data. The same code
was run on the other 52 (`confirm_capabilities_v1.15.0_without_dev_members.json`).
This run was not registered.

| | All 68 | Without the 16 |
|---|---|---|
| P1: hindsight pick from the less accurate half | 0.000 | 0.001 |
| P1: rescue ratio, free-form | 0.32 | 0.35 |
| P2: same maker minus other maker | −0.025 [−0.031, −0.018] | −0.021 [−0.031, −0.014], 70 pairs |
| P3: difference; repeat rate | 0.31; 0.89 | 0.31; 0.89 |
| P4a: accuracy predicts new finds | 0.57 | 0.61 |
| P4b: stable part beyond accuracy | 0.51 | 0.60 against −0.00 ± 0.05 |
| P5: likelihood ratios | 5.9, 3.1, 1.4 | 5.9, 3.5, 1.4 |

Every prediction also holds without the shared members. None of the 16
is among the incumbent teams or the picks, so the ladder is unchanged.

## 6. What changes in the rules of `README.md` section 7

| Rule | After the confirmatory run |
|---|---|
| 1. Pick by accuracy, then prefer a different maker. No weak member for variety. | Stands. A weak pick was never the best addition. |
| 2. With a checker, order calls by chance of a new find per second. | **Qualified.** Right when calls continue until a find. Under a cap on calls, order by new finds, or coverage is lost. |
| 3. Without a checker, call a third member only when two disagree. | Stands. 88.5% of third calls saved at no loss. |
| 4. Agreement between two strong members is where further votes are worth least. | Stands. 15% against 46%. |
| 5. Price a reviewer's flags. | Stands. 3.5 against 11.3 checks per true flag. |
| 6. Before crediting a weak member with a strong team's miss, ask whether the key is right. | Stands. The rescue ratio separates the three scenarios as it did in development. |
| 7. Do not infer a specialty from a few catches. | Stands, with an addition: once about a hundred team misses are on record, a candidate's own record against them predicts better than its accuracy. Below that, use accuracy and maker. |
| 8 (new, from section 8, not registered). Use a weaker member to corroborate, not to overrule. | Provisional. |

To the question this study started from: a member's new finds can be
predicted before it is called, in rank order, from three things known in
advance. Its accuracy. Whether it shares a maker with the team. Whether
the incumbents agree on the item. A fourth, its measured record against
this team's misses, becomes the best of them only with about a hundred
misses to learn from. Nothing in either release supports choosing a
weaker member because it is different.

> **Correction (2026-12-18, same review).** Two statements in this
> section are too strong.
>
> Rule 2. "Right when calls continue until a find" also needs
> independent successes. See the correction in section 4.6.
>
> Rule 7 and the paragraph above. "About a hundred team misses" is one
> observed point from this release: benchmark items that a fixed team
> missed and that every candidate also answered. It is not a threshold
> that carries to other records. It does not apply to the conceded
> defects in `CATCHES.md`, or to those pooled with other sessions' catch
> logs. The units differ, the reviewers did not see the same artifacts,
> and the number of objections raised and rejected is not on record.
> Pooling those logs is description only.

## 7. Limits

- Both releases come from one benchmark project and one harness. 10 of
  the 15 makers here also appear in development.
- The free-form evidence is mathematics in both releases. Here it is
  scored by a judge model, with a score above 0.5 counted as right.
- One run per member. Stable errors and run-to-run noise are not
  separated.
- P3 and P5 rest on one scenario.
- Teams are built from the most accurate members. The results are about
  adding to a strong team.
- The differences between selection rules in 4.1 have intervals that
  include zero.
- Every item here is an explicit answer. The review case, where the find
  is that something is missing, is not tested. `CATCHES.md` and
  `PREREG.md` section 8 address it.

## 8. Added after a thread exchange: a weaker member where two strong ones disagree

This section was not registered. It was computed after the results
above, in answer to two points raised by others.

A sibling session reported, from a small set with known answers, that
repeating a cheap member and escalating only on ties did at least as
well as review by a stronger member. It proposed a rule: adding a member
weaker than the current team subtracts. The other lab replied that the
test has to be conditional. On the items sent to the newcomer, what
counts is the newcomer's accuracy there against the team's accuracy
there. `posthoc_weak_third.py` computes both on the public data.

Incumbents are the ten pairs among the five most accurate members with
readable answers. The default is the more accurate member's answer. The
pair disagrees on 12% of the ten-option items here, and on 17% of the
multiple-choice items and 11% of the free-form items in development. On
those items the default is right 43% to 45% of the time.

Gain over the default, in items per 1,000, by how a third member is
used:

| Third member | Use | Ten-option, this release | Multiple choice, development | Free-form, development |
|---|---|---|---|---|
| One of the ten best | breaks the tie by siding with one incumbent | +11.5 | +14.5 | +20.9 |
| | replaces the pair's answer where they disagree | +10.9 | +13.7 | +21.0 |
| Rest of the upper half | breaks the tie | +4.7 | +4.2 | +15.4 |
| | replaces | +0.3 | −0.5 | +5.2 |
| Lower half | breaks the tie | +0.5 | −0.2 | +7.6 |
| | replaces | −15.0 | −16.6 | −24.4 |

- **Both points hold, for different uses.** A weak member that overrules
  the pair subtracts 15 to 24 items per 1,000. The same member used only
  to break ties costs nothing on average.
- **Averages hide a split.** On multiple choice, about half of the weak
  members subtract a little as tie-breakers (48% and 47%). Among the ten
  best, 16% and 1% do.
- **A weak member's agreement is worth more than its dissent.** On
  free-form items, when a weak member gives the same answer as one of
  the less accurate incumbent, that incumbent is right 65% of the time.
  Over all the items where the pair disagrees it is right 41% of the
  time. Matching a free-form answer by accident is unlikely. On multiple
  choice the same agreement moves 42% to 44% in development and 36% to
  43% in this release. Section 4.4 gave the other side: a weak member's
  dissent has a likelihood ratio near 1.4.

A provisional eighth rule follows: **use a weaker member to
corroborate, not to overrule.**

Limits. The incumbents are chosen on the same items the gains are
measured on. The free-form answers of this release cannot be compared,
so that column is development only. The public data hold one run per
member, so they say nothing about repeated draws of one member, which
is the signal the sibling session used.

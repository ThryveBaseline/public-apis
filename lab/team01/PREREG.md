# TEAM-01 preregistration

Frozen before any per-item outcome of the confirmatory source was fetched.
The commit that adds this file is the anchor. `README.md` has the question,
the prior art and the development results that these predictions come from.

## 1. Claim under test

Before a further member is called, the new finds it will add to a strong
team can be predicted from three cheap facts:

1. its accuracy,
2. whether it comes from a different maker than the incumbents,
3. whether the incumbents already agree.

Weakness is not itself a source of new finds. Where a weaker member seems
to find what stronger ones miss, the cause is a different maker, a guess,
or a wrong answer key.

## 2. Data

| | Development | Confirmatory |
|---|---|---|
| Source | public HELM bucket, Lite release v1.13.0 | public HELM bucket, Capabilities release v1.15.0 |
| Scenarios used | 20 with a 0/1 correctness metric | `gpqa`, `mmlu_pro`, `omni_math` (the three with a correctness metric; `ifeval` and `wildbench` are rubric scores and are left out by the rule fixed in `fetch_helm.py`) |
| Members | 88 complete of 91, 19 makers | 68 listed, 15 makers |
| Items | 5,551 | not counted yet (metadata: at most 1,000 per scenario) |
| Status | analysed, see `README.md` and `dev_lite_v1.13.0.json` | not fetched |

Independence. No item is shared. By name, 16 of the 68 confirmatory
members also appear in the development source, and 10 of the 15 makers.
The test is independent in items and benchmarks and partly independent in
members.

No model is called. Both sources are files in a public bucket.

### What was seen of the confirmatory source before this freeze

- The folder listing, `schema.json`, `run_specs.json` and
  `runs_to_run_suites.json` (metadata).
- File names and sizes for every run of the three scenarios.
- For two runs per scenario: key names, value types, row counts, the
  number of distinct answer texts, and how many answers the extraction
  rule can read. For two `mmlu_pro` runs, the last 110 characters of
  seven answers the rule could not read, without their correctness.
- A count of disagreements between the two per-item files of the same
  run (0 in each of the five runs that have both). The probe held
  correctness values in memory to make that count. It printed and stored
  none.

No accuracy, score, ranking or agreement figure from this release was
computed or looked at. The author does have general knowledge of how
model families tend to rank on public leaderboards.

Three things about the files were learned from that probe and are built
into the frozen code:

- `gpqa` answer texts are stored encrypted, so no `gpqa` answer can be
  read. Correctness is available.
- One run of 68 has no `display_predictions.json` in `mmlu_pro` and one in
  `omni_math`. Their correctness is read from `per_instance_stats.json`
  and their answers count as unreadable.
- `omni_math` is marked by a judge model and a small share of its scores
  are fractions. A score counts as correct above 0.5.

## 3. Frozen code

```
9840a678ca4fcf8f6ff152d3e61531a686f4cb9445838cf676304630e3b14ba3  fetch_helm.py
85c2f89f8616f9725c21f93886ff9622c30d03829980a2f70465f56ed1f53414  sim_worlds.py
52f7b763a59db45b73421b23cec1b2239329737812f15b603260a0116dfbfad3  team01.py
```

`sim_worlds.py` exits 0: 17 of 17 checks on planted worlds and
hand-counted cases. The confirmatory commands are:

```
python3 -I -s lab/team01/fetch_helm.py capabilities v1.15.0 <dir outside the repo> 16
env OPENBLAS_NUM_THREADS=1 python3 -s -P lab/team01/team01.py <that dir> <out.json>
```

Settings are those in the code: 200 splits, 200 item resamples, 30
simulated worlds, seed 20261217. Views: `all`, `open` (free-form answers:
`omni_math`), `open_clean` (the same without label-suspect items) and
`choice` (`gpqa` and `mmlu_pro`).

## 4. Predictions

Each prediction names the JSON field it is read from, the development
value, the threshold and the value at which it fails. Between the two it
counts as weakened.

**P1. Different, not weaker** (view `open`).

| Field | Development | Holds if | Fails if |
|---|---|---|---|
| `ladder.open.picks.oracle_pick_in_weaker_half` | 0.004 | < 0.10 | ≥ 0.25 |
| `ladder.open.picks.weak_pick_and_beats_acc` | 0.0005 | < 0.05 | ≥ 0.10 |
| `rescue.open.lower_half_over_ten_best` | 0.44 | ≤ 0.70 | ≥ 0.90 |

The best addition in hindsight is almost never from the less accurate
half, and on items two strong members both miss, a weak member is right
much less often than a strong one. My probability that all three hold:
0.80.

**P2. Same maker, fewer new finds** (all items).
`family.same_minus_other_residual_hit_rate` is negative and the upper end
of its interval is below 0. Development: −0.037 [−0.040, −0.032] on 69
pairs. Fails if the interval reaches 0. Void if `pairs` < 20. Probability
0.85.

**P3. Agreement on a wrong answer is sticky** (the multiple-choice
scenarios whose answers can be read; expected to be `mmlu_pro` alone).
Needs `answers.choice.valid`.

| Field | Development | Holds if | Fails if |
|---|---|---|---|
| `third_right_given_disagree_and_a_wrong` minus `third_right_given_shared_wrong_answer` | 0.49 − 0.20 = 0.29 | ≥ 0.15 | < 0.05 |
| `third_repeats_the_shared_wrong_answer` | 0.92 | ≥ 0.50 | < 0.30 |

With ten options, a wrong third member would repeat the pair's wrong
answer about one time in nine by chance. Probability 0.80.

**P4. Accuracy predicts new finds, and something stable remains**
(view `open`).

- (a) `predictability.open.accuracy_predicts_new_finds.mean` ≥ 0.50.
  Development 0.74. Fails below 0.30. Probability 0.85.
- (b) `predictability.open.stable_beyond_accuracy.mean` is more than three
  standard deviations above its mean in `one_ability_world`. Development
  0.31 against 0.03 ± 0.03. Probability 0.85.

**P5. A flag is worth what its sender is worth** (same items as P3).
`alarm.choice.<group>.likelihood_ratio_of_a_flag` falls from `ten_best` to
`upper_half` to `lower_half`, and `lower_half` is below 2.0. Development:
3.47, 2.05, 1.26. Fails if `lower_half` is not below `ten_best`.
Probability 0.85.

### Verdict rule

- **Supported**: P1, P2, P3 and P4(a) all hold.
- **Failed**: any one of them reaches its failing value.
- **Weakened**: anything else.

A prediction that is void for an instrument reason (section 5) is left
out of the rule and named as such. P4(b) and P5 are reported beside the
verdict.

## 5. Instrument rules

- A view with fewer than 200 items or fewer than 20 members is not
  analysed.
- Analyses that compare answers use only scenarios in which at least
  eight of the ten most accurate members have 90% or more of their
  answers readable, and only members whose answers are readable there.
- Such an analysis is valid for a view when the ten best members'
  answers are at least 90% readable and two members who are both marked
  right give the same short answer in at least 95% of cases
  (`answers.<view>.valid`). An invalid one is published and not used.
  For `omni_math` this is expected to be invalid, because answers there
  are expressions and not short strings.
- `open_clean` is a sensitivity view. It can only shrink when answers
  cannot be compared.

## 6. Expectations

These are scored and reported. They do not enter the verdict.

| | Expectation | Probability |
|---|---|---|
| E1 | `ladder.open` RES−ACC mean is above 0 | 0.60 |
| E1b | its interval excludes 0 | 0.30 |
| E2 | `ladder.all` FAM−ACC mean is above 0 | 0.70 |
| E2b | its interval excludes 0 | 0.25 |
| E3 | `ladder.all` ROUTE−ACC mean is above 0 (three scenarios) | 0.60 |
| E4 | among the ten best, an other-maker third member flags more of the pair's wrong answers than a same-maker one (`flags_when_pair_wrong`) | 0.70 |
| E5 | `rescue.choice.lower_half_over_ten_best` is higher than `rescue.open.lower_half_over_ten_best` | 0.75 |
| E6 | `vote_ladder_choice` ENS−ACC interval includes 0 | 0.70 |
| E7 | `time_to_find`: ordering by new finds per second reaches coverage within 0.03 of ordering by accuracy, in under half the seconds | 0.60 |

## 7. Reporting

- Results are published whatever they show, as the output JSON with
  members labelled by accuracy rank and makers by an index.
- The fetch manifest holds run names, so it stays outside the repository.
  Its sha256 and the sha256 of the compact item file are published.
- The code is not changed after this commit. If a defect is found, the
  repair goes in a correction block with the result before and after.
- One step is not frozen and is labelled as such when used: reading the
  numbers in section 4 off the JSON into a table.

## 8. What this test cannot show, and the test that could

Benchmark answers are assertions: every member says something about
every item. A review catch is often about an omission: the reviewer
notices that a control or a check is missing, and the others said
nothing. Public answer data cannot represent that. The claim in section 1
is therefore tested here for explicit answers only.

The cheapest test for the review case needs reviewer calls and is not
run under the current instruction (no provider calls). Its design:

- Material: documents with seeded defects of known class, plus clean
  controls. Classes: arithmetic, definition, missing control, check
  validated in the wrong regime, unstated assumption.
- Reviewers × position in a Latin square. Each reviewer reads each
  document in a fresh context, first for some documents and after
  another reviewer's fixes for others. This separates who reviews from
  when they review. In the one observed case the later reviewer also saw
  a cleaner document.
- Outcome per reviewer and class: defects flagged, clean documents
  flagged, and flags to be checked per true flag.
- Predictions carried over from this study: a flag's likelihood ratio
  rises with the reviewer's accuracy on a public calibration set; at
  matched accuracy a reviewer from a different maker adds more new true
  flags; no reviewer's lead on one defect class can be established from
  fewer than about a hundred defects the team missed.
- A sibling session of this lab's network is preparing a planted-defect
  bank for a different question (review with and without a checking
  toolkit). Adding reviewer identity and position as factors to that
  bank would serve both questions and avoid a second bank.

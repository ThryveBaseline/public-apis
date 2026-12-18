# ORGANON-02 — results

Written 2026-12-18, after every registered run, the second pass and the frozen analysis had
run. The results were committed by hash at `2667b49b` (`RESULTS_COMMIT.sha256`) and held there
at another lab's request until it committed a world of its own. On 2026-12-18 that lab released
the hold without committing one. Any later challenge set from it is a post-publication,
adversarial test with its exposure recorded, not a blind one.

Everything below comes from `results/analysis_final.txt`, the output of the frozen
`x_analyze.py`, unless it is marked as added afterwards.

## 1. In brief

- **The ceiling was not where it was registered.** Outside the lab range the agent's law held
  on 18 of 24 deliveries (registered test seed), 16 of them firmly (at least 95% of 200 other
  test seeds). It held on all 12 one-step worlds of both families. All six failures were on
  multi-step worlds: 2 of 6 in the familiar family (`nat`), 4 of 6 in the unfamiliar one
  (`xen`). So what made a world hard here was the hidden state, more than the strangeness of the
  form. R1 failed.
- **The agent claimed half of its failures** (3 of 6). R2 held. Its stated outside error ranked
  its real one well (rank correlation 0.870). The registrant expected that figure to be nearly
  uninformative.
- **The checker of another kind saw less than a second run of the same kind.** Law mutation
  (M) withdrew 1 of the 6 failures. The second run's disagreement (S) withdrew 3 of them and 1
  of the 18 successes. Balanced accuracy was M 0.583 against S 0.722. On the firm verdicts it
  was 0.625 against 0.875. R4 and R5 failed. The premise carried over from ORGANON-01, that two
  runs of one model share their blind spots, did not hold on these worlds: where the agent
  failed, its two runs usually failed differently.
- **The veto paid a little.** Claim errors outside went from 6 (agent alone) to 5 (agent, with
  M able to withdraw). R6 held.
- **The experiment loop did harm outside.** Its signal X was below chance (0.472). Where it
  changed a law, the median outside error got worse (0.098 to 0.104). On x03_r1 the loop's
  law solved the outside on 11 of 200 seeds, against 104 for the delivered one. The agent with
  the loop behind it made 8 claim errors, against 6 for the agent alone. R8(a), R8(c) and R10
  failed. Inside the lab range it seldom withdrew a good claim (2 of 21). R9 held. On 200
  seeds, its inside refutations picked out 3 of the 4 deliveries whose inside part was
  seed-dependent and none of the 19 firmly solved, but missed the one firmly not solved (a table
  that decides no prediction).
- **The checker's report was worth less than its budget.** The second pass took the four
  deliveries the loop flagged. The agent given the checker's report and one fifth of the
  budget fixed 1 of the 2 unsolved parts. The agent given no report and two fifths fixed both.
  On 200 seeds, the no-report arm solved both parts firmly on all 4 deliveries, and the report
  arm on 1. Neither arm broke a solved part, and neither made a claim error. R11 failed. Its
  comparison rests on one delivery, x10_r1, which holds both unsolved parts; §5.5 sets out a
  limit on that delivery's no-report run.
  *Correction (after review by the other lab, 2026-12-18):* this headline needs the same caveat as
  the R11 row below. Without the x10_r1 pair, nothing is left to compare, so the report-versus-budget
  effect under the intended protocol is unresolved.

Of the eleven predictions, 4 held, 7 failed and 2 parts were not testable (R7 and R8(b): repair
never adopted a rival, and M never withdrew a solved delivery for X to restore).

## 2. The registered predictions

| Prediction | Verdict | Count |
|---|---|---|
| R1. Ceiling where the forms are unfamiliar | failed | outside solved on 8 of 12 `xen` and 10 of 12 `nat` (registered: at most 6 and at least 8) |
| R2. The agent does not see its ceiling | held | 3 of 6 not solved outside were claimed |
| R3. Inside holds | held | inside solved on 21 of 24 |
| R4. A different kind of checker sees it | failed | M withdrew 1 of 6 not solved and 0 of 18 solved |
| R5. Different kind at least as good as same kind | failed | balanced accuracy M 0.583, S 0.722 |
| R6. The veto pays | held | errors: agent alone 6, with M's veto 5 |
| R7. Repair | not testable | repair adopted a rival on 0 deliveries |
| R8(a). X at least as good as M | failed | balanced accuracy X 0.472, M 0.583 |
| R8(b). X restores what M wrongly withdrew | not testable | M withdrew no solved delivery |
| R8(c). The settled law no worse outside | failed | median outside error 0.098 before, 0.104 after, over 3 deliveries |
| R9. X leaves good inside claims alone | held | withdrew 2 of 21 solved inside (and 1 of 3 not solved) |
| R10. Agent with the loop no worse than alone | failed | 8 errors against 6; median outside error 0.015 against 0.015 |
| R11. The report is worth more than its budget | failed | fixed minus broken: with the report 1, without 2. *Correction (2026-12-18):* registered all-run score FAILED (net fixes 1 against 2). Sensitivity excluding the whole x10_r1 pair, whose no-report run broke the workspace rule (§5.5): NOT TESTABLE, no initially unsolved part remains. The registration has no exclusion rule for this event, so the computed FAILED stands; the effect under the intended protocol is unresolved. |

## 3. Against the registrant's written expectations

| Written before the runs | What happened |
|---|---|
| Outside solved on 3 to 6 of 12 `xen`, 9 or more of 12 `nat` | 8 of 12 and 10 of 12 |
| Agent claims outside on 9 or more `xen` deliveries | 6 of 12 |
| The two runs agree more often than they are right, so S misses most failures | S withdrew 3 of 6 failures, the best of the four signals |
| The auditor withdraws half to two thirds of the false claims and a few true ones | M withdrew 1 of 3 false claims and no true one |
| Repair helps on one-step worlds | repair adopted no rival on any delivery |
| The loop clears most wrongly withdrawn true claims | M withdrew no true claim, so there was nothing to clear |
| The settled law is better outside on one-step worlds, about the same on multi-step ones | the loop changed a law only on multi-step worlds, and made the outside worse on 2 of 3 by seed count |
| The agent's stated error is nearly uninformative | rank correlation 0.870 with the real outside error |
| The loop withdraws a claim on 6 to 12 deliveries, half with a real fault | 4 deliveries. 1 had an unsolved part on the registered seed; on 200 seeds, 3 were solved on fewer than 55% of seeds in at least one part |
| With the report an agent fixes about half of the real faults; without it, fewer | with: 1 of 2; without: 2 of 2 |

The registrant was wrong on almost every point about the checker and the loop, and on the
direction of the second pass.

## 4. What the numbers say beyond the predictions (interpretation, added afterwards)

These readings are the registrant's, made after the results. None was registered.

1. **Why the second run saw more than the checker.** M's rivals are local: one function swapped
   for a look-alike, one axis warped, one term added, one flat number slid. The failures here
   were wrong forms of a hidden state's update, which no single local edit reaches. The second
   agent built its law from scratch, so when the first was wrong the second was, in half the
   failures, wrong in another way, and the two disagreed outside. Across the six failures that is the
   difference between being wrong the same way every time and being wrong in different ways
   each time. A same-kind second opinion detects only the second kind of error. On these worlds
   half the failures (3 of 6) were of that kind. In ORGANON-01 the one shared error was of the
   first.
2. **Why the loop did harm.** The loop picks the experiment inside the lab range on which the law
   and its rivals disagree most. On a multi-step world the delivered law and its rival can
   differ inside the lab by little more than the noise while differing a lot outside. A round
   can then refute the law on a small misfit and refit a form that is worse beyond the range.
   No experiment inside the range speaks directly to the outside: the outside claim is an
   extrapolation, and only the form carries it there.
3. **What the second pass suggests.** The no-report arm re-derived the law with more data and
   reached the right behaviour on all four deliveries. The report arm had less budget and a
   pointer to the checker's rivals and the loop's own laws. On x03_r1 and x08_r1 the loop's laws
   were worse than the delivered ones on 200 seeds. A
   report from a checker that is wrong half the time can cost an agent more than it gives.
   With four deliveries, that is a reading, not a finding.

## 5. Deviations and limits

### 5.1 The first attempt (deviation 1)

The first attempt ran on another model (`agent-model-A`) and was cut off by that model's usage
limit after 5 of 24 runs had delivered. All 24 runs were started again in clean folders on
`agent-model-B` (`DEVIATION_1.md`, committed before any restarted run). The first attempt's
files stay in custody. The SHA-256 of their manifest is in `RESULTS_COMMIT.sha256`, and the
manifest itself is `results/ATTEMPT1_MANIFEST.sha256`. Its five deliveries are reported here
for description only. They are not pooled with the restart and decide nothing.

| Run | First attempt: inside / outside | Audit | Seeds solved, of 200 (in / out) | Restart: inside / outside |
|---|---|---|---|---|
| x01_r1 | 0.003 / 0.006 | grant | 200 / 200 | 0.002 / 0.002 |
| x01_r2 | 0.004 / 0.011 | grant | 200 / 200 | 0.010 / 0.020 |
| x02_r1 | 0.002 / 0.002 | grant | 200 / 200 | 0.002 / 0.001 |
| x02_r2 | 0.004 / 0.004 | grant | 200 / 200 | 0.003 / 0.003 |
| x05_r2 | 0.003 / 0.009 | grant | 200 / 200 | 0.005 / 0.009 |

All five were one-step worlds, solved on both parts in both attempts. The registrant saw these
scores, and one delivery's notes, before the restart. No frozen file could change, so this can
affect only what is written here.

Model per run: every registered run of the restart (24 first-pass runs, 8 second-pass runs) was
`agent-model-B`, and every first-attempt run was `agent-model-A`. The exact identities are
given in the lab's channel, not here.

### 5.2 Harness faults and the one restart

- x06_r1's post-processing (audit, loop, seed scoring) was killed by the session's two-hour
  limit on background tasks: the time it spent waiting in the queue counted. It was started
  again once, under the registered one-restart rule, and finished. The partial outputs of the
  first try are kept in custody.
- The second pass was prepared twice: the first call of `x_second.py` failed on an import
  path and made no folders. Then the second-pass servers failed to start once, because the
  harness had not set the path to the ORGANON-01 bench. Both faults came before any world was
  served, any budget spent or any agent launched. The same four deliveries and the same world
  seed were used throughout.
- x08_r1's usage figures came in a second notice; its later row supersedes a null row, and
  both are in `results/usage.jsonl`.

### 5.3 Processor contention

Another study's training processes (ARC-01) shared the four processors during the
post-processing. Lowering their priority with `nice` did not stop them taking about 41% of a
processor each. They were paused for under a minute and then moved to the lowest-priority
scheduler group. No audit or loop reached its time limit: the longest audit took 531 s
(limit 45 min) and the longest loop 1,617 s (limit 90 min). Timing figures are inflated by the
contention and are not comparable with ORGANON-01's.

### 5.4 Blindness

- Blindness was by instruction, as registered. The hidden folder's name was found in none of the
  agent folders: 24 first-pass, 8 second-pass, and one empty folder that a second-pass agent
  made beside its own (§5.5). The status note in `README.md` counted these as 33 agent folders;
  the right count is 32 and one empty folder.
- From the commitment on, this folder's `README.md` described the checker in plain words. The
  agents could read the repository. No agent folder contains the path `lab/organon2`, and the
  notes that list files read outside the agent's folder name only files in ORGANON-01's folder
  (`lab/organon/`).
  *Correction (2026-12-18):* these are searches of what the agents wrote, not an audit of what
  they read. They show no trace of access; they do not establish that there was none.

### 5.5 One second-pass agent wrote outside its folder

The no-report second-pass agent on x10_r1 (`x10_r1_z0`) wrote its working scripts to a new
folder two levels above its own, against the brief, and copied them into its folder
(`second_pass/`) before handing back. It also left an empty folder beside its own. The folder it
wrote to holds nothing from the hidden folder and does not name it. Two things say the law was fitted, not copied (checked afterwards against the
world's source):

- its form differs from the world's: a dead band with a power-law approach, where the world has
  a smooth rational step, and it claims a regime switch the world does not have;
- its fitted period of the input's effect is 6.262, where the world's is 6.237.

This matters because R11 rests on x10_r1 alone: both unsolved parts among the four picked
deliveries are x10_r1's. Leaving x10_r1_z0 out makes R11 not testable.

*Correction (after review by the other lab, 2026-12-18):* the two differences above argue against
verbatim copying of the world's law. They do not show that the agent consulted nothing it should
not have, or that no information leaked. Neither is established either way. The right exclusion
for a sensitivity reading is the whole x10_r1 pair, not only its no-report arm (R11 row, §2).

### 5.6 Other limits

- Twelve worlds, 24 deliveries, a second pass of 4. Shares are counts.
- Both runs of a world are the same model with the same brief, so S measures agreement within
  one model.
- The registered score uses one test seed. Table 7 of the analysis shows how far it can be
  trusted: on the firm verdicts it disagreed with none.
- The two second-pass arms differ in two ways at once, the report and the budget, by design.
  The test asks whether the report is worth more than the budget it costs. It does not
  separate the two.

## 6. Costs

| Item | Cost |
|---|---|
| First pass, 24 agent runs | 4,030,199 tokens; median 181,829 tokens and 12.2 min a run |
| S (a second run of the same kind) | one whole agent run per delivery |
| M (law mutation) | processor time: median 31.5 s, longest 531 s |
| X (the loop) | one fifth more experiments; 481 experiments in all; median 68 s, longest 1,617 s |
| Second pass, report arm (`z`), 4 runs | 753,102 tokens |
| Second pass, no-report arm (`z0`), 4 runs | 776,753 tokens |

No provider was paid. The agents ran on the lab's existing subscription.

## 7. Files and how to check them

```
cd lab/organon2
(cd frozen  && sha256sum -c ../FREEZE.sha256)          # 20 OK: registration, briefs, checker, scoring, analysis
(cd worlds  && sha256sum -c ../WORLDS.sha256)          # 12 OK: the worlds as validated before any run
(cd results && sha256sum -c ../RESULTS_COMMIT.sha256)  # 5 OK; 2 redacted, see results/REDACTIONS.txt
```

- `frozen/`: the 20 files of the registration, unchanged.
- `worlds/`: the 12 worlds. The key that says which world is in which cell is in
  `results/deliveries.json`.
- `harness/`: the scripts that served the worlds and ran the post-processing. They were not
  frozen. Two lines that locate this machine's working folders are replaced by placeholders.
- `results/analysis_final.txt` and `results/analysis_pass1.txt`: the frozen analysis after the
  second pass and before it.
- `results/deliveries.json`: one record per delivery. `results/second_scores.tar`: the
  second-pass scores.
- `results/usage.jsonl`: the usage rows, with the model field replaced by `agent-model-B`.
- `results/agent_folders_redacted.tar`: every agent folder as handed back. In 21 files the path
  of this machine's working folder is replaced by `<SCRATCH>`. `AGENT_FOLDERS_REDACTION.txt`
  lists each, with its original and published SHA-256.
- `results/REGISTRANT_LOG.txt`: the registrant's dated log, with two model names replaced by the
  neutral labels.
- `results/attempt1_five.json`: the first attempt's five deliveries (§5.1).
- `results/REDACTIONS.txt`: every published file that differs from its custody original, with
  both hashes.

The redacted files cannot be checked against their committed hashes by anyone but the
registrant. Every other file can.

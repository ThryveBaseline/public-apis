# ARC-09: results

Registered in `PREREG.md` (commit 07eaf58b) before any supernet was trained beyond the smoke runs.

Run on 2026-12-19, 02:36–03:12 UTC, CPU only, by the frozen `run9.sh`, after ARC-08's run had finished. Files in
`results/`:

- `check9.json`: the frozen `check9.py`'s output (committed with the registration).
- `eval9.json`: the frozen `eval9.py`'s output.
- `score9.json`: the frozen `score9.py` re-run on the committed `eval9.json`. It is identical to the output of the run
  itself (in `run9_log.txt`, from line 8).
- `eval9_log.txt`, `run9_log.txt`.
- `train_logs/`: the six supernets' curves (S and SO, seeds 0–2), with a loss per configuration.

## 1. Verdicts (means of three seeds; every seed gives the same verdict on every line)

| | expectation | prior | verdict | numbers |
|---|---|---|---|---|
| H1 | Self-reconfiguration pays: S/LAZY4 combined4 ≤ TX − 0.15, and OUT_after ≤ TX − 1.0 | 0.8 | **held** | 0.433 against 0.561; 1.892 against 2.689 |
| H2 | No outside experience needed: S/LAZY4 OUT_after ≤ TXO's and FAR_after ≤ TXO's | 0.6 | **held** | 1.892 against 2.040; 1.854 against 2.067 |
| H3 | One set of weights does a team's work: S/LAZY4 combined4 ≤ TEAM + 0.05 | 0.55 | **held** | 0.433 against 0.433 |
| H4 | Architecture, not seed, gives complementary errors: S/LAZY2 ≤ SEED − 0.15 | 0.75 | **held** | 0.433 against 0.694 |
| H5 | Hosting costs little in distribution: S/tool ID ≤ TX + 0.03 and S/plain ID ≤ P64 + 0.05 | 0.45 | **held** | 0.083 against 0.081; 0.848 against 0.846 |
| H6 | Recurrence is not a complementary form here: S/LAZY2 ≤ S/LAZY4 + 0.01 | 0.75 | **held** | 0.433 against 0.433 |
| H7 | Experience adds to self-reconfiguration: SO/LAZY4 < S/LAZY4 − 0.01 | 0.3 | **failed** | 0.433 against 0.433 |
| R1 | TEAM ≤ TXO + 0.02 | known | recorded | 0.433 against 0.440 |
| R2 | SEED ≥ TX − 0.05 | known | recorded | 0.694 against 0.711 |

Six of seven tested expectations held. The one that failed (H7, prior 0.3) failed the way the registration said it
would read: once the model can reconfigure itself by evidence, experience of an outside world adds nothing.

## 2. The table

Excess NLL over the exact oracle, mean of three seeds. "after" is from t = 3, after the HAW family's first
contradiction. combined4 is the mean of ID, NOVEL, OUT and FAR.

| system | ID | NOVEL | OUT | TRI | FAR | NOVEL_after | OUT_after | TRI_after | FAR_after | combined4 |
|---|---|---|---|---|---|---|---|---|---|---|
| TX | 0.081 | 0.128 | 1.292 | 0.911 | 1.343 | **0.108** | 3.689 | 3.687 | 3.718 | 0.711 |
| TXO | 0.092 | 0.143 | 0.740 | 0.522 | 0.784 | 0.163 | 2.040 | 1.985 | 2.067 | 0.440 |
| P64 | 0.846 | 1.009 | 0.972 | 0.915 | 0.963 | 1.904 | 1.830 | 1.926 | 1.799 | 0.948 |
| TEAM (TX + P64, lazy) | 0.123 | 0.197 | 0.695 | 0.527 | 0.716 | 0.315 | 1.898 | 1.989 | 1.851 | 0.433 |
| SEED (TX + another TX, lazy) | 0.080 | 0.128 | 1.258 | 0.888 | 1.308 | 0.107 | 3.587 | 3.587 | 3.614 | 0.694 |
| S/plain | 0.848 | 1.011 | 0.973 | 0.916 | 0.967 | 1.902 | 1.827 | 1.922 | 1.802 | 0.949 |
| S/loop | 0.847 | 1.010 | 0.972 | 0.916 | 0.967 | 1.901 | 1.826 | 1.921 | 1.802 | 0.949 |
| S/tool | 0.083 | 0.130 | 1.276 | 0.902 | 1.313 | 0.110 | 3.639 | 3.647 | 3.632 | 0.701 |
| S/both | 0.083 | 0.130 | 1.296 | 0.914 | 1.332 | 0.112 | 3.702 | 3.697 | 3.691 | 0.710 |
| S/EAGER4 | 0.135 | 0.193 | 0.689 | 0.537 | 0.705 | 0.316 | 1.892 | 1.983 | 1.854 | 0.431 |
| **S/LAZY4** | 0.125 | 0.198 | 0.694 | 0.527 | 0.715 | 0.316 | 1.892 | 1.983 | 1.854 | **0.433** |
| S/LAZY2 (plain + tool) | 0.126 | 0.198 | 0.694 | 0.527 | 0.715 | 0.317 | 1.893 | 1.983 | 1.853 | 0.433 |
| S/ORACLE4 (hindsight choice) | 0.073 | 0.123 | 0.627 | 0.483 | 0.646 | 0.113 | 1.824 | 1.919 | 1.799 | 0.367 |
| SO/tool | 0.095 | 0.145 | 0.738 | 0.535 | 0.771 | 0.166 | 2.032 | 2.037 | 2.029 | 0.437 |
| SO/LAZY4 | 0.135 | 0.207 | 0.683 | 0.503 | 0.707 | 0.354 | 1.868 | 1.892 | 1.838 | 0.433 |
| SO/ORACLE4 | 0.086 | 0.138 | 0.630 | 0.469 | 0.650 | 0.167 | 1.823 | 1.856 | 1.804 | 0.376 |

Other rows (combined4): TEAMEAGER 0.430, SEEDEAGER 0.692, S/EAGER2 0.431, SO/plain 0.954, SO/loop 0.954, SO/both
0.439, SO/EAGER4 0.434, SO/EAGER2 0.435, SO/LAZY2 0.433.

## 3. Diagnostics (registered in §5; read straight from `eval9.json`, means of three seeds)

**Where the weight went.** LAZY4's posterior weight on the two tool-carrying configurations (tool + both), at
triggered positions from t = 3:

| | ID | NOVEL | OUT | TRI | FAR |
|---|---|---|---|---|---|
| S | 0.73 | 0.78 | 0.16 | 0.15 | 0.15 |
| SO | 0.74 | 0.78 | 0.27 | 0.27 | 0.24 |

The weight is split almost evenly between plain and loop, and between tool and both: the pairs predict alike.

**What hindsight would have chosen.** ORACLE4's choice shares for S: in ID and NOVEL, tool or both 78–85%; in OUT, TRI
and FAR, plain or loop 53–66%.

**Training.** Each supernet trained for 592–614 s (S) or 607–634 s (SO), with each configuration drawn for about a
quarter of the 4,000 steps. Final loss (EMA): S plain 1.334–1.406, loop 1.338–1.373, tool 0.572–0.606, both
0.579–0.603. SO plain 1.393–1.451, loop 1.388–1.431, tool 0.744–0.776, both 0.735–0.761.

**Evaluation cost** (network seconds summed over the five sets). One configuration costs 24–26 s (plain, tool) or
31–32 s (loop, both, which are serial over t). The tool itself costs 2.8 s in all. EAGER4 runs all four:
113–118 s. LAZY4 runs the tool configuration on every sequence and the other three on the 33–51% of sequences that
trigger. Its cost, estimated from the per-configuration times and the trigger shares, is 63–66 s. LAZY2 costs about
36 s, the same as TEAM run lazily (36 s).

## 4. What happened

**One set of weights hosts both team members faithfully.** The supernet's tool configuration matches TX (ID 0.083
against 0.081) and its plain configuration matches P64 (0.848 against 0.846), although each had only a quarter of the
training steps. Weighing its own configurations by their record, the supernet does exactly what the two-model team
does (0.433 against 0.433). It has half the parameters (202,752 against 404,160), and took 592–614 s to train against
about 1,060 s for TX and P64 together (from their logs; descriptive). This is an equal at lower cost, not a gain over the team.

**It handles the outside without outside experience.** S never trained on a world outside the grammar. After the
first contradiction outside, it does better than TXO, which did (OUT_after 1.892 against 2.040; FAR_after 1.854
against 2.067). Its combined score is about the same as TXO's (0.433 against 0.440), because TXO stays better inside
the grammar (ID 0.092 against 0.125).

**Experience then adds nothing.** SO's tool configuration is much better outside than S's (OUT 0.738 against 1.276),
and SO's weighting trusts it more there (0.24–0.27 against 0.15–0.16). It costs SO inside the grammar (NOVEL_after
0.354 against 0.316), and the two cancel: 0.433 against 0.433.

**Complementary errors come from architecture, not seed.** Two tool models from different seeds share their blind
spots (SEED 0.694, barely better than TX alone at 0.711). A tool configuration and a plain configuration of one
network do not (0.433).

**Recurrence is redundant here.** The loop configuration is indistinguishable from plain on every metric, and
dropping it changes nothing (LAZY2 = LAZY4). It costs a quarter more evaluation time.

**What it still pays.** In-grammar sequences that trigger (SHIFT, NEG, DBL) cost the self-weighting model: ID 0.125
against the tool configuration's 0.083, NOVEL_after 0.316 against 0.110. On those sequences the tool was wrong once,
at the contradiction, before it repaired itself. The record keeps that against it, and a quarter of the weight stays
on the plain configurations. Picking the best configuration with hindsight would reach 0.367. That 0.066 is the
headroom left for a better weighting rule. Fixed share, the standard remedy, was tried in development and was worse
at every rate (PREREG §2).

## 5. What this says about the research questions, with ARC-08 beside it

- **Could an AI modify its own cognitive architecture depending on the problem?** Yes, in this testbed. One network
  moved its weight from 73–78% on its tool-using configurations inside the grammar to 15–16% outside it, by evidence
  alone. No outside experience was needed, and no second model.
- **Could different configurations of one model give complementary forms of intelligence?** Yes for tool against
  plain, no for recurrence against plain, and no for two seeds of the same architecture.
- **Compared with ARC-08 (descriptive, post hoc: the four sets of combined4 are ARC-08's ID, NOVEL, OUT and FAR,
  built from the same seeds).** ARC-08's LXS reaches 0.384, better than S/LAZY4's 0.433. Growing the tool's
  hypothesis space beats averaging fixed configurations. ARC-08's weakness was the learned trust around the grown
  tool; ARC-09's strength is trust set by evidence, from the first position. The obvious next test puts ARC-08's
  growing tool inside ARC-09's evidence weighting. It is not registered here.

## 6. Disclosures and deviations

- TX's, TXO's, P64's, TEAM's and SEED's numbers on these sets were known before registration from the smoke run
  (PREREG §2.2). They are the reference values of H1–H4, and R1 and R2 were recorded, not tested. They reproduce here
  exactly.
- No supernet output on the test sets existed before this run, except the 3-step smoke supernets', which mean nothing.
- The run took 20 minutes of training and 16 of evaluation, against an estimate of 30 and 15. This lab ran nothing
  else during it (checked against its own command record). No hypothesis depends on wall time.
- There were no crashes, restarts or re-runs.

## 7. Correction 1 (post-hoc check 1, 2026-12-22)

The original text above is kept. Two of its statements need a qualifier.

- Section 4 says "Complementary errors come from architecture, not seed", and H4 is worded the same way.
- Section 5 answers the owner's second question with "Yes for tool against plain".

Both rest on log loss alone. ARC-09 did not measure whether one configuration is right where the other is wrong.
`posthoc1/` measured it on ARC-09's own TEST sets, with expectations committed first:

- Where the tool configuration is wrong, the plain configuration of the same weights is right 12.2% of the time
  (13.0%, 11.3%, 12.3% by seed). A blind guess among seven states is right 14.3%.
- The mixture's accuracy is the tool configuration's: 0.682 for both. Its log loss is 0.27 lower.

So the statements should read: **the tool and plain configurations are complementary in calibration, not in
competence.** The plain configuration tells the system when to doubt the tool. It does not know the answer when
the tool is wrong. H4's verdict is unchanged, because H4 was registered on log loss. ARC-11 (`../arc11/RESULTS.md`)
found the same for a tool-equipped network and a separate plain network.

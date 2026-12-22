# ARC-11: what a configuration controller can add, and what it cannot

Preregistration. Written, hashed and committed before any ARC-11 code was run on the TEST sets. No model is trained:
every model is reused from ARC-04 to ARC-08.

## 1. Question

ARC-10 weighed two configurations of one system by the evidence inside each problem, and restarted the comparison
when the tool announced that it had grown. That controller forgets everything between problems, it needs every
configuration to run on every item, and it was never told that a component had been replaced.

ARC-11 asks what a controller gains from three things ARC-10 did not have:

1. **Memory across problems.** Does remembering which configuration was right, for each state the tool announces,
   improve on an equal start?
2. **Choice.** When only one configuration may answer, can the controller learn which, and when to withhold an
   answer, from right-or-wrong outcomes alone?
3. **Declared versions.** When a configuration's implementation is changed between problems and the controller is
   told so, should it keep the old record, start again, or hold both?

It also asks what a second configuration is worth in the first place: when the tool-equipped model is wrong, does
the plain model know better, or does averaging the two only make the system less sure of itself?

The controller is a standalone module (`../ctrl/controller.py`, standard library only) meant for the lab's local
model, where the configurations are plain, internal loop, external tool and both. ARC-11 is its test on models with
exact answers. This is the owner's first two questions again: a system that reconfigures itself has to know which
configuration to trust, and "complementary" has to be measured.

## 2. What is already known (development, disclosed)

Development used two groups of sets that earlier experiments had already used: ARC-10's TEST group (seeds 3021,
3051, 3071, 3081, 3093) and ARC-10's first development group (1121, 1151, 1171, 1181, 1193). All thresholds in
section 5 were chosen after seeing both. Read ARC-11 as a replication of development findings on fresh sets.

On those groups, with the final code (first group / second group):

- **Memory helps a little with two configurations and more with four.** Combined excess log loss: two
  configurations 0.299 to 0.293 / 0.307 to 0.301; four configurations 0.292 to 0.280 / 0.302 to 0.289.
- **Memory moves cost as well as removing it.** After growth in the outside worlds it gains (0.248 to 0.167 / 0.242
  to 0.165). In the far worlds, where the grown tool is wrong, it loses (0.726 to 0.746 / 0.742 to 0.760).
- **The plain model has no competence where the tool-equipped model is wrong.** It is right there 13.7% / 13.8% of
  the time; a blind guess among seven states is right 14.3%. The mixture's accuracy equals G's (0.759 for both /
  0.756 against 0.755), although its log loss is far lower (0.299 against 0.506 on the first group).
- **Learned choice among three configurations adds almost nothing** (within 0.001 of always using G), because no
  configuration is much better than G in any announced state.
- **Withholding answers works.** With a floor of 0.5 the controller learns to withhold in the one state where
  every configuration is at chance (grown, and the grown family contradicted). Accuracy on answered questions is
  0.792 / 0.788 at 95% coverage, against 0.758 / 0.756 for always answering.
- **A declared change.** When G loses its tool, keeping the old record costs 7 to 8 points of accuracy over the
  next 250 questions. When G is replaced by an equivalent model, starting again costs 1.4 to 1.8 points. Holding
  both comes within 0.1 points of the better policy in the first case and 0.4 to 0.6 in the second.

Three design changes were made during development, all before this registration:

- The memory prior first changed with the announced state at every position. That rule has no loss bound. The
  registered rule fixes the prior at the start of each segment. The two scored within 0.003 of each other.
- The hedge after a declared change was first kept separately for each state. In the equivalent-model case it lost
  0.7 to 1.5 points to keeping the record. The registered rule asks one question for the whole configuration.
- The controller first withheld an answer when expected success was below the floor. Early bad luck then locked
  4% to 9% of one answerable state into silence. The registered rule withholds only when expected success plus two
  standard deviations is below the floor.

## 3. Data, configurations and announced states

**Sets.** ARC-10's five sets, generated fresh with seeds ID 4021, NOVEL 4051, OUT 4071, TRI 4081, FAR 4093:
2,000 sequences of 24 positions each. These seeds have not been used before. The stream is the five sets together
(10,000 episodes) in a seeded order.

**Configurations** (seeds 0, 1, 2 of each; hashes in `../arc10/MODELS.sha256`):

| Role | Model | What it is |
|---|---|---|
| G | LX0 (ARC-08) | Network with the growing tool |
| S | LXS (ARC-08) | The same network, trained with one world from beyond the grown space (SQR) |
| P | P64 (ARC-04) | Plain transformer |
| T | TX (ARC-05) | Network with the repairing tool |
| B | P256 (ARC-07) | Plain transformer, 16 times the parameters (reference only) |

S has met SQR, one of the two far worlds, in training. FAR is therefore not unseen for the four-configuration pool.

**Announced state.** At each position the growing tool says one of six things, computed from tokens up to that
position: 0 to 3 = that many of its four grammar families contradicted so far, with at least one alive; 4 = grown;
5 = grown, and the grown family contradicted too. Growth is the announced structural change, as in ARC-10.

**Revealed outcomes.** As in every ARC experiment, a state is revealed with probability 0.35, by the next token.
A controller learns only from revealed states.

## 4. Systems and rules

### A. Every configuration runs (log loss)

An episode is cut into segments: one starts at position 0 and one at growth. Inside a segment the weights are a
Bayesian mixture over the configurations, on the outcomes revealed in that segment (`mem11.py`).

- **EQ**: equal prior. For G and P this is ARC-10's primary system, GP_RESET.
- **MEM**: the prior of a segment is learned. For each state a segment can start in, it is the smoothed sum of the
  closing posteriors of earlier segments of the stream that started in that state.

Two pools: GP (G, P) and GSPT (G, S, P, T). Loss bound, checked in the run: on a segment's revealed positions the
mixture loses at most ln(1 / prior) more than any configuration.

Descriptive only: G is changed at episode 5,000 of the stream (to the next seed's LX0, or to TX), and the memory is
carried, restarted, or hedged between the two.

### B. What a second configuration adds (accuracy, positions 3 to 23)

Accuracy of each configuration, of the GP mixture's most probable state, and of the exact oracle. For each
announced state: how often P, T and the oracle are right at the positions where G is wrong.

### C. One configuration answers

Each episode asks one question: the state at a position drawn uniformly from 3 to 23. The controller sees the
announced state there, picks one configuration or withholds, and is told whether the answer was right only if
that state is revealed. The controller is `../ctrl/controller.py`, class `Selection`: a success record for each
announced state and configuration, Thompson sampling, a uniform start.

Ten streams for each of the three seeds, each with its own order, positions and sampling seed. Statistics are
means over the 30 streams, with the standard error over streams.

- **Choice**: configurations G, T, P; with the announced state, and without it.
- **Withholding**: the same with a floor of 0.5 and a probe rate of 0.05, measured on the second half of the
  stream. Compared at the same coverage with G answering the questions where its own confidence is highest. That
  threshold is set with hindsight on the same questions, which favours the comparison.
- **Agreement**: G answers only where P's most probable state is the same.
- **Acceptance after the run**: G has answered; a one-configuration controller keeps or withholds the answer.
  Its state is the tool's state, G's confidence band (edges 0.3, 0.5, 0.7, 0.9, 0.99), or both. Floors 0.5, 0.8.
- **Declared change** of G at question 5,000, no floor: G loses its tool (it answers as P does), or G is replaced
  by LX0 of the next seed. Policies: carry, restart, hedge. Measured on the 250 questions after the change.

## 5. Expectations (registered; p = this lab's prior)

Means are over seeds in A and B, and over the 30 streams in C, unless "every seed" is stated. `score11.py`
computes every verdict.

| | Expectation | p |
|---|---|---|
| H1 | Memory helps a little with two configurations: GP_MEM is below GP_EQ on combined excess, by less than 0.015, on every seed | 0.85 |
| H2 | It moves cost: GP_MEM minus GP_EQ is at most −0.04 on OUT_after_grown and at least +0.005 on FAR | 0.9 |
| H3 | It helps more with four: GSPT_EQ minus GSPT_MEM is at least 0.006 on every seed, and more than the gain with two | 0.9 |
| H4 | Where G is wrong, P is right at most 16.7% of the time in every announced state, and at most 15.0% overall | 0.9 |
| H5 | The GP mixture's accuracy is within 0.005 of G's on every seed, while its combined log loss is at least 0.15 lower | 0.95 |
| H6 | Learned choice is within 0.005 of always using G over the whole stream; with the announced state it beats choice without it by at least 0.002 in the second half | 0.75 |
| H7 | With the floor, the controller withholds at least 85% of state-5 questions and at most 2% of any other state's, and its accuracy on answered questions is no more than 0.003 below G by its own confidence at the same coverage | 0.85 |
| H8 | Acceptance at floor 0.8: with tool state and confidence band it is within 0.015 of G by its own confidence at the same coverage; with tool state alone it is at least 0.05 below | 0.9 |
| H9 | Tool lost, first 250 questions: hedge and restart each beat carry by at least 0.03; hedge is no more than 0.010 below restart | 0.9 |
| H10 | Equivalent model, first 250 questions: hedge is no more than 0.010 below carry; restart is at least 0.005 below carry | 0.75 |
| H11 | G answering only where P agrees is at least 0.05 less accurate than G by its own confidence at the same coverage | 0.95 |
| H12 | Four configurations with memory beat ARC-10's best system: GP_EQ minus GSPT_MEM is at least 0.010 on every seed (S has met SQR in training) | 0.9 |

All twelve holding: about 0.4. If H4 and H5 hold, the claim in ARC-10's summary that the two members are
"complementary" needs the qualifier that the gain is in calibration, not in competence.

## 6. Checks (`check11.py`, on the run's own predictions, before the analysis)

1. The equal prior reproduces ARC-10's reset rule (`weigh10.reset`) to rounding.
2. `controller.py`, fed one item at a time, gives `mem11.py`'s weights: equal prior, memory, two and four
   configurations, and the hedge across a declared change. A rule that also counts the current outcome does not.
3. The loss bounds of section 4A hold on revealed positions; the hedge is within ln 2 of the better of carry and
   restart after the change.
4. Feedback timing. Announced states at or before a cut do not change when later tokens are replaced. Earlier
   episodes do not change when later ones are replaced. The selection controller's decisions up to a question do
   not change when later outcomes are replaced, and a prefix of its ledger replays to the same decisions.
5. Every position has one of six states, and segments start only in states 0, 4 or 5.

`../ctrl/test_controller.py` (28 checks, standard library) runs first.

## 7. Prior art (context)

None of the rules is new. The test is of where each one matters, on trained models with exact oracles.

- **Mixtures with restarts and memory.** Bayesian model averaging scored prequentially (Dawid 1984). Switching
  between experts (Herbster and Warmuth 1998; van Erven, Grünwald and de Rooij 2012). Specialists (Freund,
  Schapire, Singer and Warmuth 1997). Re-using earlier posteriors as later priors is "mixing past posteriors"
  (Bousquet and Warmuth 2002; Koolen, Adamskiy and Warmuth 2012). A prior learned from earlier problems is
  empirical Bayes (Robbins 1956).
- **Choice from right-or-wrong outcomes.** Thompson sampling (Thompson 1933; Chapelle and Li 2011). Contextual
  bandits (Langford and Zhang 2007; Li, Chu, Langford and Schapire 2010). Algorithm selection (Rice 1976) and its
  language-model form, routing and cascades (Chen, Zaharia and Zou 2023; Ong and others 2024).
- **Change.** Non-stationary bandits (Garivier and Moulines 2011). Bayesian change-point detection (Adams and
  MacKay 2007). The hedge here is the special case where the time of the change is known and only its effect is
  not.
- **Withholding answers.** The reject option (Chow 1970). Risk against coverage (El-Yaniv and Wiener 2010; Geifman
  and El-Yaniv 2017). Agreement among models as a confidence signal (Lakshminarayanan, Pritzel and Blundell 2017).
- **What an ensemble adds.** The ambiguity decomposition (Krogh and Vedelsby 1995) and the measures of diversity
  (Kuncheva and Whitaker 2003): an ensemble gains only where its members err differently.

## 8. Run plan and costs

`SCRATCH=<dir> bash run11.sh`: verify hashes; run the controller's own checks; build the predictions for the TEST
sets (five models, three seeds; about 15 minutes on one core); run `check11.py`; run `analyse11.py`; run
`score11.py`. CPU only, one thread, no training, no outside calls.

Committed afterwards: `results/analysis11.json`, `results/positions11.npz` (whether each configuration was right at
every position, with states and masks, so that B and C can be re-scored without the models), the logs, the score
table and the hash of the predictions file (about 110 MB, not committed).

## 9. Disclosures

- Thresholds come from two development groups (section 2). One of them was ARC-10's TEST group.
- Predictions are stored in single precision. The equal-prior system should therefore match ARC-10's rule exactly
  (check 1) but would not reproduce ARC-10's published TEST numbers to the last digit even on the same sets.
- In C the comparison "G by its own confidence at the same coverage" uses a threshold chosen with hindsight.
- In C the state comes from the growing tool even when T or P answers. The tool is therefore always run.
- The four-configuration pool contains S, which has met SQR in training (ARC-08). Its FAR figures are not a test
  on unseen worlds.
- Outcomes reach the controller on about 35% of questions. Accuracy is counted on all of them.
- One question per episode. Questions are independent draws, so nothing here tests a controller on a single long
  problem.
- "G loses its tool" is simulated by letting P answer in G's place. No model without a tool but with G's weights
  was run.
- The domain is a toy with exact answers. What should carry to a language model is the contract and the pattern
  of results, not the numbers.
- `../ctrl/controller.py` and its checks are frozen with this registration.

## 10. Deviation policy

Any change after this commit is recorded in RESULTS.md with its reason. A crashed step is rerun unchanged and the
crash is reported. The TEST sets are generated once. If the build has to be repeated, it uses the same seeds and
the hash of both prediction files is reported.

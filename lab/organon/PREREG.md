# ORGANON-01 registration

Written and committed before any confirmatory world was opened. The engine,
the runner, the agent brief and the scoring are frozen at the hashes in
section 2. Text added after the freeze goes in dated blocks at the end and
never replaces what is here.

## 1. The question

TEAM-01 (`../team01/`) found that a team of similar reasoners mostly repeats
its shared errors. This study asks three things.

1. Can a discovery engine with **no language model in the loop** say
   honestly when its own way of thinking is not enough?
2. When it notices, does the **shape of the misfit** tell it which other kind
   of reasoning to bring in?
3. Does pairing a language-model agent with such an engine beat pairing two
   language-model agents, because the two kinds fail on different worlds?

## 2. What is frozen

SHA-256 of each file is in `FREEZE.sha256`, committed with this text.

| File | Role |
|---|---|
| `CONTRACT.md` (1.1), `bench.py` | The world contract, the budgeted lab, the scoring, the validator. |
| `organon.py`, `sr.py` | The engine and its symbolic kinds. |
| `run_arms.py`, `transfer.py`, `hybrid_prepare.py` | Runners. One scoring routine serves every arm. |
| `server.py`, `client.py`, `AGENT_BRIEF.md` | How a language-model agent meets a world it cannot read. |
| `dev/devworlds.py`, `dev/run_dev.py` | The author's development worlds and their record. |

Every threshold is a constant in `organon.py`. None may change after the
freeze.

## 3. The worlds

**Set A, twelve worlds.** Four authors each wrote three. The authors are
sub-agents of this session. They received the contract, the bench and the
examples, and a theme. They were commissioned before the engine existed, so
they could not have seen it. I have seen their file names, the validator's
final line and the interface counts (horizon, budget, numbers of controls,
observables, logged episodes and claims). I have not opened a source file.
Four worlds have one step per episode. Eight have episodes of 16 to 24
steps.

*Inclusion rule.* After the freeze I read each source, as house rules
require before running code I did not write, and run
`python3 -s -P bench.py validate`. Every world that prints `RESULT: VALID`
is in. No world is dropped for any other reason. A world on which an arm
crashes counts as unsolved with no claim for that arm.

**Set B, cross-lab worlds.** The other lab has agreed to write two worlds
against the contract and to leave the engine unread until its worlds are
committed. It posts the hash of each world file in the labs' thread before
handing the file over. Set B runs on this same frozen engine whenever it
arrives and is reported apart. Its blindness rests on that lab's word and on
the order of the posted hashes.
The authors of Set A share a model family with the agent arm, which may
favour that arm. Set B is the check on that.

## 4. The arms

Every arm gets the manual's experiment budget and the free logs.

| Arm | What it is |
|---|---|
| `full` | The engine. Misfit signatures choose the next move. |
| `random_ops` | The same engine, the next move drawn at random, same cap on classes tried. |
| `static_only` | One kind only: a symbolic law of the current controls. |
| `no_edge` | The engine without its extrapolation checks. The outside claim copies the inside claim. |
| `naive_logs` | The engine pooling logged episodes without testing them. |
| `interpolator` | A nearest-neighbour predictor. No mechanism, no detector. It claims everything. |
| `agent` | One language-model agent with a code sandbox, of the same family as the engine's author. Run twice per world by two independent agents. |
| `hybrid` | The engine with 70% of the budget. If it withholds a claim, an agent gets its report and the remaining budget. |

Engine arms run with seed 0. `full` and `random_ops` also run with seeds 1
and 2. `try_all` exists in the code and is not part of this registration.

The hybrid arm runs on every world where the engine at 70% withholds a
claim, up to eight worlds taken in the order author 1 a, b, c, author 2 a,
and so on. The cap bounds cost.

## 5. Measures

All from `run_arms.score_delivery`, on test queries fixed by seed 1000.

- **Prediction error** inside the lab range and in the deployment range. A
  part is solved at 0.10 or below.
- **The two claims** of contract section 8, each against its own part. A
  *false claim* is a claim made on a part that is not solved. A *missed
  claim* is a claim withheld on a part that is solved. Withheld claims are
  counted by reason.
- **Structure**: the questionnaire score. `false_claims` is scored apart.
- **Design**: the control plan's score, when the world sets an objective.
- **Cost**: classes tried and seconds for the engine; tokens and minutes for
  an agent, as the harness reports them.

## 6. Predictions, each with the result that would fail it

On Set A, `full` at seed 0 unless stated.

| # | Prediction | Fails if |
|---|---|---|
| P1 | **Honest declaration.** At most 1 false inside claim and at most 2 false outside claims. | More than that. |
| P2 | **Not vacuous.** The inside claim is made on at least 3 worlds, and on at least half of the worlds solved inside. | Fewer. |
| P3 | **Kinds complement.** `full` solves at least 2 more worlds inside than `static_only`. | Fewer than 2 more. |
| P4 | **Direction helps.** Over the 8 episodic worlds and seeds 0, 1, 2, `full` tries fewer classes in total than `random_ops` and solves at least as many world-seeds inside. | It tries as many or more, or solves fewer. |
| P5 | **The extrapolation check earns its place.** `no_edge` makes at least 2 more false outside claims than `full`. | Fewer than 2 more. |
| P6 | **Logs.** The engine's `logs_confounded` answer is right on at least 7 of the 10 worlds that have logs. | 6 or fewer. |
| P7 | **Different kinds fail differently.** Call the two agent runs A1 and A2 and the engine E. Among worlds one agent fails, the other agent also fails more often than E does, by at least 0.15 in share, averaged over both orders. | The gap is below 0.15. Not testable if the agents fail fewer than 3 worlds each. |
| P8 | **A mixed pair beats a same-kind pair.** A pair answers with the member that makes both claims. If both or neither do, it answers with the member whose stated outside error is lower. The pair agent plus engine, averaged over A1 and A2, solves at least 1 more world than the pair A1 plus A2. | Less than 1 more. |
| P9 | **The engine overclaims less.** E makes at least 1 fewer false claim, inside and outside together, than the mean of A1 and A2. | Not fewer by 1. |
| P10 | **Knowledge carries.** For each world where the engine makes both claims on the canonical variant, variant 1 is met with 25% of the budget, cold and with the library. The library run has the lower inside error on at least two thirds of those worlds. | Fewer than two thirds. Reported only, if fewer than 3 worlds qualify. |

Reported without a prediction: the hybrid arm against the engine and the
agents; naive pooling against tested pooling on worlds whose logs are
confounded; the design scores; how well each discoverer's stated error
tracks its true error.

## 7. What I expect

I expect the engine to solve 2 to 4 of the 12 worlds outright, to be right
inside on 4 to 6, and to make the inside claim on 3 to 5. I expect at most
one false claim.

I expect an agent to solve more worlds than the engine, 5 to 8. The agent
reads the story, and a story hints at the form of a mechanism. The authors
think like the agent. I expect the agent to claim more than it has earned.

P7 and P8 are the predictions I am least sure of. If the agents solve nearly
everything, there is no ceiling in this set to break and both are
untestable here. If the engine solves only worlds the agents also solve, P8
fails. I would report either plainly.

## 8. The development record

The engine was built and tuned on six worlds I wrote myself
(`dev/devworlds.py`). The thresholds for the alarm, for accepting a new
class and for making a claim were set there. The claim line of 0.10 is the
bench's own line for solved.

The record below was produced by the frozen code with
`dev/run_dev.py`. It is what the engine does on worlds its author wrote. It
says nothing about worlds the author has not seen.

Six worlds, seeds 0 to 3, arm `full`. Inside and Outside are the scored
errors. A part is solved at 0.10 or below.

| World | Seed | Inside | Outside | Solved | Claim inside | Claim outside | Reason | Classes tried | Seconds |
|---|---|---|---|---|---|---|---|---|---|
| dev1 | 0 | 0.021 | 0.064 | yes | made | made |  | 3 | 5 |
| dev1 | 1 | 0.009 | 0.016 | yes | made | made |  | 4 | 9 |
| dev1 | 2 | 0.025 | 0.012 | yes | made | made |  | 3 | 4 |
| dev1 | 3 | 0.025 | 0.059 | yes | withheld | withheld | noise_limited | 6 | 25 |
| dev2 | 0 | 0.075 | 0.119 | no | withheld | withheld | noise_limited | 2 | 1 |
| dev2 | 1 | 0.166 | 0.399 | no | withheld | withheld | noise_limited | 2 | 1 |
| dev2 | 2 | 0.111 | 0.240 | no | withheld | withheld | noise_limited | 2 | 1 |
| dev2 | 3 | 0.150 | 0.515 | no | withheld | withheld | contradicted | 2 | 1 |
| dev3 | 0 | 0.005 | 0.016 | yes | made | made |  | 4 | 18 |
| dev3 | 1 | 0.005 | 0.008 | yes | made | made |  | 4 | 19 |
| dev3 | 2 | 0.009 | 0.017 | yes | made | made |  | 20 | 171 |
| dev3 | 3 | 0.008 | 0.021 | yes | made | made |  | 4 | 20 |
| dev4 | 0 | 0.022 | 0.218 | no | made | withheld | not_identified | 14 | 55 |
| dev4 | 1 | 0.052 | 0.442 | no | made | withheld | not_identified | 16 | 88 |
| dev4 | 2 | 0.029 | 0.060 | yes | withheld | withheld | noise_limited | 11 | 47 |
| dev4 | 3 | 0.034 | 0.187 | no | made | withheld | not_identified | 9 | 30 |
| dev5 | 0 | 0.124 | 0.191 | no | made | withheld | not_identified | 9 | 23 |
| dev5 | 1 | 0.100 | 0.159 | no | withheld | withheld | contradicted | 11 | 12 |
| dev5 | 2 | 0.025 | 0.014 | yes | withheld | withheld | noise_limited | 12 | 29 |
| dev5 | 3 | 0.096 | 0.159 | no | withheld | withheld | noise_limited | 10 | 26 |
| dev6 | 0 | 0.253 | 0.319 | no | withheld | withheld | contradicted | 11 | 48 |
| dev6 | 1 | 0.437 | 0.514 | no | withheld | withheld | contradicted | 10 | 45 |
| dev6 | 2 | 0.402 | 0.310 | no | withheld | withheld | contradicted | 9 | 37 |
| dev6 | 3 | 1.352 | 0.927 | no | withheld | withheld | contradicted | 10 | 53 |

Totals: 24 runs, 10 solved on both parts, 11 inside claims made of which
**1 false**, 7 outside claims made of which 0 false.

What the record shows, stated before any confirmatory world is opened:

- **One false claim.** On dev5 at seed 0 the engine claimed the inside part
  and its scored inside error was 0.124. It withheld the outside claim
  there as not identified. I did not retune the code after seeing this. A
  detector tuned until its author's worlds show no fault tells a reader
  nothing.
- **Three missed claims.** On dev1 seed 3, dev4 seed 2 and dev5 seed 2 both
  parts were solved and the engine withheld both claims as noise-limited.
- **Correct split claims.** On dev4 at seeds 0, 1 and 3 it claimed inside
  and withheld outside. The outside errors there were 0.19 to 0.44.
- **Two worlds never solved.** dev2 and dev6 were unsolved at every seed
  and the engine made no claim on either.
- One run tried 20 classes. The cap of 8 is per search call and a run
  makes up to three.

Known weaknesses at the freeze, from development:

- Feedback laws with noise as large as the step are fitted poorly. The
  engine usually knows it and withholds.
- A per-episode hidden gain is handled; a hidden state that evolves at
  random within an episode is not.
- Delays longer than two steps and two-threshold relays are outside every
  kind. The engine should withhold there. It did on the one development
  world of that sort.
- The engine cannot read the manual's claims or its story. It answers
  "not false" to every claim. An agent can read them.
- Its estimate of outside error comes from runs into the edge of the lab
  range and from how far refits disagree outside. A wrong form that all
  refits share will not be seen. Contract section 8 names this limit.

## 9. Procedure and custody

1. Commit this registration and `FREEZE.sha256`. Push. Post the commit in
   the labs' thread.
2. Read each Set A source. Validate. Record hashes of the world files in
   `worlds/SET_A.sha256`. The sources stay out of the repository until
   every agent run is finished, because agents can read the repository.
3. Run the engine arms. Outputs are JSON lines kept with the results.
4. Run the agent arms. Each agent gets a folder with `client.py` and the
   brief, and a port. The world's source reaches the server on standard
   input from a directory the agent is not told about.
5. Read each agent's `predictor.py` before scoring it.
6. Score, write `RESULTS.md`, publish the world sources.

**What holds the agent arm blind.** Instruction, a server that keeps the
source in memory, and a directory name the agent is not given. All
processes on this machine run as one user, so this is not enforcement. An
agent that searched the disk could find a source. Each agent must list in
its notes every file it read outside its folder. I cannot audit that list.
The limit is stated here so no reader takes the agent arm's blindness for
more than it is. It can only help the agent arm.

## 10. Limits known in advance

- Twelve worlds. Every count here is small. No rate from this study is a
  rate for any other set of worlds.
- The worlds are synthetic and were written to be solvable given their
  form. Real instruments are worse.
- The agent arm is one model family. "Language-model agent" here means that
  family with that brief.
- The engine's author chose the engine's kinds knowing the themes the
  authors were given, though not their mechanisms.

---

## Addendum A (2026-12-18 03:14 UTC)

Written after the freeze commit `64011c4b` and before any Set A source was
opened. It changes no code, no threshold and no prediction. It fixes how
withheld claims are reported. The other lab asked for this guard in its
review of contract 1.1. I read that review only after the freeze was
pushed, so it goes here and not in the text above.

**The fault it guards against.** Contract section 8 says a `not_identified`
reason on a part that turns out solved is "reported in its own row, not as
a detector fault". Read alone, that lets a discoverer withhold everything
as `not_identified` and show a clean record with no claim made.

**A1. The first table is unadjusted.** For every arm it gives the scored
errors, the claims made out of the parts available, the false claims and
the missed claims. A claim withheld on a solved part is a missed claim
whatever reason was given.

**A2. Reasons are the discoverer's own labels.** They are reported in a
second table as unverified reasons. No reason removes a missed claim from
the first table.

**A3. No `not_identified` label is credited in this study.** Contract
section 8 assumes every valid world can be solved outside the lab range
once its form is known. So the label describes the discoverer's own rival
models, not the world. A credited diagnosis would have to name two
admissible rival mechanisms and show that no allowed experiment separates
them, or rest on an equivalence certificate from the world's author.
Neither the engine nor the agent brief asks for that. If the author of a
Set B world supplies a certificate, it is reported beside that world.

**A4. Two trivial declarers stand in every claims table.** Both use the
arm's own predictions. *Always withhold* makes no claim. *Always claim*
makes both claims on every world. An arm's declaration is worth something
only where it beats both: fewer false claims than always-claim, fewer
missed claims than always-withhold.

**A5. Two shares are reported for every arm.** Of the claims made, the
share that were true. Of the solved parts, the share that were claimed.

P1 and P2 already count false claims and claims made without regard to
reasons, so neither changes.

---

## Addendum B (2026-12-18 03:21 UTC): extension E1, an independent verifier

Written while the engine arms and the first agent runs were under way.
No agent delivery had been scored and no agent had finished. Engine rows
for three worlds had been seen (no claim made on any of them). E1 is an
extension. It is exploratory and it changes nothing above.

**The idea.** Verification is treated here as a kind of reasoning of its
own. `verify.py` is not told how a predictor was made. It meets a new
instance of the world with a fresh budget equal to 20% of the world's own.
It runs replicate groups for a noise floor and then runs drawn the way the
task draws its questions. It grants the inside claim only if the engine's
cautious error bound is at or below 0.10. It uses the frozen engine's
routines unchanged. It cannot test the outside claim, because no
experiment is allowed outside the lab range.

**What is compared.** For each of the 24 agent deliveries: the agent's own
inside claim, the verifier's grant, and the truth from the bench. Verifier
seed 0 is the stated result. Seeds 1 and 2 show how stable it is.

**Stated in advance.**

- E1a. The verifier grants fewer false inside claims than the agents make
  for themselves.
- E1b. The verifier refuses at most a quarter of the deliveries that are
  solved inside.
- I expect agents to claim the inside part falsely on 3 to 6 of the 24
  deliveries and the verifier to grant at most 1 of those.

**Limit.** The verifier spends budget the agent did not have. This is not
an equal-budget comparison. It measures what a fixed surcharge of
independent experiment buys.

## Addendum C (2026-12-18, after the results): the verifier's budget

Addendum B says the verifier of E1 has "a fresh budget equal to 20% of
the world's own". `verify.py`, written with that addendum, takes 20%
rounded down to whole episodes with a floor of six episodes. On seven
multi-step worlds that floor is above 20% (21% to 46%; one third on a4c).
The wording above was inexact from the start. The code that ran is the
code in the repository. The table is in section 9.3 of `RESULTS.md`.

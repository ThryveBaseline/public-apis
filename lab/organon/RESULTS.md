# ORGANON-01 results

Every registered run is finished: 120 engine jobs, 24 agent deliveries, 8
hybrid deliveries and 72 verifier rows, on the twelve Set A worlds. The
freeze of `64011c4b` was not touched (`sha256sum -c FREEZE.sha256` passes).
The world sources are now in `worlds/set_a/` and match the hashes committed
before any run.

## 1. What happened

- **The engine without a language model solved little and claimed nothing.**
  At seed 0 it was right inside the lab range on 4 of 12 worlds, all four of
  them one-step worlds, and right in the deployment range on none. It made
  no claim on any world, including the four it had solved inside. It made no
  false claim. A discoverer that always withholds scores the same.
- **A language-model agent with a code sandbox solved nearly everything.**
  Two independent runs per world gave 24 deliveries. 22 are solved on both
  parts. All 24 are solved in the deployment range. Every delivery claimed
  both parts.
- **The two agent runs share their one failure.** Both miss the same part
  of the same world (a4c, inside the lab range), both claim it, and their
  two laws agree with each other five times more closely than either agrees
  with the truth (section 6).
- **The hybrid arm solved 8 of 8** worlds it ran on. The agent in that arm
  had the engine's report and only the 30% of the budget the engine left.
- **The registered verifier did not catch the shared failure** and refused
  many correct deliveries (Table 7).
- Five predictions failed, three held, two could not be tested. Two of the
  three that held (P1, P9) held only because the engine was silent.

The answer to the study's three questions is no, no and no, on these
worlds. The engine could not tell its successes from its failures. Misfit
signatures did not steer its search better than chance. Pairing an agent
with the engine was no better than pairing two agents, because the engine
solved nothing the agents missed.

## 2. The registered predictions

### Table 4. The registered predictions

| # | Prediction | Result | Verdict |
|---|---|---|---|
| P1 | At most 1 false inside and 2 false outside claims | 0 inside, 0 outside | **held** |
| P2 | Inside claim on at least 3 worlds and on at least half of the worlds solved inside | 0 claims; 0 of 4 solved-inside worlds claimed | **failed** |
| P3 | `full` solves at least 2 more worlds inside than `static_only` | 4 against 3 | **failed** |
| P4 | Directed search tries fewer classes than random and solves at least as many (8 worlds, 3 seeds) | classes 271 against 257; solved inside 0 against 0 of 24 | **failed** |
| P5 | `no_edge` makes at least 2 more false outside claims | 1 against 0 | **failed** |
| P6 | `logs_confounded` right on at least 7 of the 10 worlds with logs | 9 of 10 | **held** |
| P7 | When one agent fails, the other agent fails too more often than the engine does, by 0.15 | agent 1 fails 1: other agent also fails 100%, engine 100%; agent 2 fails 1: other agent also fails 100%, engine 100%; gap 0.00 | not testable |
| P8 | The pair agent plus engine solves at least 1 more world than the pair of two agents | mixed 11 and 11 (mean 11.0) against same-kind 11; with a perfect chooser 11 and 11 against 11 | **failed** |
| P9 | The engine makes at least 1 fewer false claim than the mean agent | 0 against 1.0 | **held** |

P10 (knowledge carries): no world qualified, because the engine never made
both claims. The transfer runs were not made.

P7 needs each agent to fail at least 3 worlds. Each failed 1.

**Extension E1** (Addendum B), from Table 7:

| | Stated in advance | Result | Verdict |
|---|---|---|---|
| E1a | The verifier grants fewer false inside claims than the agents make | Agents made 2. Verifier seed 0, the stated result, granted 1. Seeds 1 and 2 granted both. | held by the letter at seed 0, not at seeds 1 and 2 |
| E1b | The verifier refuses at most a quarter of deliveries solved inside | It refused 14 of 22 at seed 0, 14 at seed 1, 9 at seed 2 | **failed** |

## 3. What I expected against what happened

| Expectation (registration, section 7 and Addendum B) | Outcome |
|---|---|
| The engine solves 2 to 4 worlds outright | 0 |
| The engine is right inside on 4 to 6 | 4 |
| The engine makes the inside claim on 3 to 5 | 0 at seed 0 (1 at seed 2) |
| The engine makes at most one false claim | 0 |
| An agent solves 5 to 8 worlds | 11 and 11 |
| The agent claims more than it has earned | 2 of its 48 claims were false |
| Agents claim the inside part falsely on 3 to 6 of 24 deliveries | 2 |
| The verifier grants at most 1 of those | 1, 2 and 2 at seeds 0, 1, 2 |

I overrated the engine and underrated the agent, both by a wide margin.
The registration said that if the agents solved nearly everything there
would be "no ceiling in this set to break" and P7 and P8 could not be
tested. That is what happened, with one exception that section 6 looks at.

## 4. Tables

A cell `x / y` is inside the lab range / in the deployment range.

### Table 1. Every world, unadjusted

Error is the scored error, inside the lab range / in the deployment range. Solved is 0.10 or below. Claims are shown as inside / outside: C made, – withheld. **Bold** marks a false claim, *italic* a missed one.

| World | Steps | Engine error | Engine claims | Agent 1 error | Agent 1 claims | Agent 2 error | Agent 2 claims |
|---|---|---|---|---|---|---|---|
| a1a | 1 | 0.075 / 0.157 | *–* / – | 0.016 / 0.015 | C / C | 0.021 / 0.021 | C / C |
| a1b | many | 0.247 / 0.224 | – / – | 0.023 / 0.024 | C / C | 0.017 / 0.021 | C / C |
| a1c | many | 0.343 / 0.609 | – / – | 0.026 / 0.016 | C / C | 0.028 / 0.019 | C / C |
| a2a | 1 | 0.041 / 0.251 | *–* / – | 0.005 / 0.007 | C / C | 0.006 / 0.006 | C / C |
| a2b | many | 0.121 / 0.248 | – / – | 0.010 / 0.012 | C / C | 0.007 / 0.010 | C / C |
| a2c | many | 0.720 / 0.973 | – / – | 0.010 / 0.014 | C / C | 0.011 / 0.014 | C / C |
| a3a | 1 | 0.075 / 0.392 | *–* / – | 0.012 / 0.022 | C / C | 0.012 / 0.026 | C / C |
| a3b | many | 0.307 / 0.710 | – / – | 0.010 / 0.009 | C / C | 0.011 / 0.012 | C / C |
| a3c | many | 0.120 / 0.262 | – / – | 0.014 / 0.016 | C / C | 0.015 / 0.023 | C / C |
| a4a | 1 | 0.088 / 0.278 | *–* / – | 0.013 / 0.005 | C / C | 0.015 / 0.007 | C / C |
| a4b | many | 0.156 / 0.438 | – / – | 0.010 / 0.028 | C / C | 0.012 / 0.027 | C / C |
| a4c | many | 0.506 / 0.842 | – / – | 0.209 / 0.062 | **C** / C | 0.240 / 0.062 | **C** / C |

### Table 2. Arms, twelve worlds, seed 0

| Arm | Solved inside | Solved outside | Solved both | Claims made (in/out) | False (in/out) | Missed (in/out) | Claims that were true | Solved parts claimed | Always-claim would be false | Always-withhold would miss |
|---|---|---|---|---|---|---|---|---|---|---|
| full | 4 | 0 | 0 | 0 / 0 | 0 / 0 | 4 / 0 | – | 0% | 20 | 4 |
| random_ops | 4 | 0 | 0 | 0 / 0 | 0 / 0 | 4 / 0 | – | 0% | 20 | 4 |
| static_only | 3 | 0 | 0 | 0 / 0 | 0 / 0 | 3 / 0 | – | 0% | 21 | 3 |
| no_edge | 4 | 0 | 0 | 1 / 1 | 0 / 1 | 3 / 0 | 50% | 25% | 20 | 4 |
| naive_logs | 3 | 0 | 0 | 0 / 0 | 0 / 0 | 3 / 0 | – | 0% | 21 | 3 |
| interpolator | 0 | 0 | 0 | 12 / 12 | 12 / 12 | 0 / 0 | 0% | – | 24 | 0 |
| agent 1 | 11 | 12 | 11 | 12 / 12 | 1 / 0 | 0 / 0 | 96% | 100% | 1 | 23 |
| agent 2 | 11 | 12 | 11 | 12 / 12 | 1 / 0 | 0 / 0 | 96% | 100% | 1 | 23 |

### Table 3. Reasons given for withheld claims (the discoverer's own labels, unverified)

| Arm | Part | Withheld | contradicted | not_identified | noise_limited | other | of which on a solved part |
|---|---|---|---|---|---|---|---|
| full | inside | 12 | 9 | 0 | 3 | 0 | 4 |
| full | outside | 12 | 9 | 0 | 3 | 0 | 0 |
| agent 1 | inside | 0 | 0 | 0 | 0 | 0 | 0 |
| agent 1 | outside | 0 | 0 | 0 | 0 | 0 | 0 |
| agent 2 | inside | 0 | 0 | 0 | 0 | 0 | 0 |
| agent 2 | outside | 0 | 0 | 0 | 0 | 0 | 0 |

### Table 5. The hybrid arm

| World | Engine at 70%: error | its claims | Passed to an agent | Hybrid error | Hybrid claims | Full engine error | Agent 1 error | Agent 2 error |
|---|---|---|---|---|---|---|---|---|
| a1a | 0.089 / 0.154 | *–* / – | yes | 0.013 / 0.010 | C / C | 0.075 / 0.157 | 0.016 / 0.015 | 0.021 / 0.021 |
| a1b | 0.218 / 0.467 | – / – | yes | 0.017 / 0.019 | C / C | 0.247 / 0.224 | 0.023 / 0.024 | 0.017 / 0.021 |
| a1c | 0.372 / 0.653 | – / – | yes | 0.027 / 0.018 | C / C | 0.343 / 0.609 | 0.026 / 0.016 | 0.028 / 0.019 |
| a2a | 0.075 / 0.202 | C / – | yes | 0.006 / 0.006 | C / C | 0.041 / 0.251 | 0.005 / 0.007 | 0.006 / 0.006 |
| a2b | 0.123 / 0.271 | – / – | yes | 0.011 / 0.013 | C / C | 0.121 / 0.248 | 0.010 / 0.012 | 0.007 / 0.010 |
| a2c | 0.499 / 0.804 | – / – | yes | 0.010 / 0.014 | C / C | 0.720 / 0.973 | 0.010 / 0.014 | 0.011 / 0.014 |
| a3a | 0.067 / 0.951 | *–* / – | yes | 0.009 / 0.017 | C / C | 0.075 / 0.392 | 0.012 / 0.022 | 0.012 / 0.026 |
| a3b | 0.400 / 0.860 | – / – | yes | 0.012 / 0.013 | C / C | 0.307 / 0.710 | 0.010 / 0.009 | 0.011 / 0.012 |
| a3c | 0.202 / 0.486 | – / – | not run (cap) | – | – | 0.120 / 0.262 | 0.014 / 0.016 | 0.015 / 0.023 |
| a4a | 0.095 / 0.299 | *–* / – | not run (cap) | – | – | 0.088 / 0.278 | 0.013 / 0.005 | 0.015 / 0.007 |
| a4b | 0.543 / 0.888 | – / – | not run (cap) | – | – | 0.156 / 0.438 | 0.010 / 0.028 | 0.012 / 0.027 |
| a4c | 0.915 / 0.834 | – / – | not run (cap) | – | – | 0.506 / 0.842 | 0.209 / 0.062 | 0.240 / 0.062 |

The hybrid arm has no control with the same 30% budget and no engine
report, so it does not show that the report helped. It shows that the
agent needed no more than a third of the budget.

### Table 7. Extension E1: an independent verifier on the 24 agent deliveries

The verifier's bound on inside error and its grant (G granted, – refused), for verifier seeds 0, 1, 2. The inside claim was made on every delivery. **Bold** marks a grant on a part that is not solved.

| Delivery | World | Inside error | Solved inside | Seed 0 | Seed 1 | Seed 2 |
|---|---|---|---|---|---|---|
| w01_a1 | a1a | 0.016 | yes | – 0.107 | – 0.106 | – 0.162 |
| w01_a2 | a1a | 0.021 | yes | – 0.106 | – 0.111 | – 0.173 |
| w02_a1 | a1b | 0.023 | yes | – 0.144 | – 0.111 | G 0.099 |
| w02_a2 | a1b | 0.017 | yes | – 0.145 | – 0.101 | – 0.101 |
| w03_a1 | a1c | 0.026 | yes | – 0.159 | G 0.073 | – 0.159 |
| w03_a2 | a1c | 0.028 | yes | – 0.151 | G 0.075 | – 0.162 |
| w04_a1 | a2a | 0.005 | yes | G 0.067 | – 0.118 | – 0.102 |
| w04_a2 | a2a | 0.006 | yes | G 0.066 | – 0.119 | – 0.104 |
| w05_a1 | a2b | 0.010 | yes | G 0.060 | G 0.039 | G 0.066 |
| w05_a2 | a2b | 0.007 | yes | G 0.056 | G 0.049 | G 0.065 |
| w06_a1 | a2c | 0.010 | yes | G 0.015 | G 0.004 | G 0.000 |
| w06_a2 | a2c | 0.011 | yes | G 0.016 | G 0.006 | G 0.000 |
| w07_a1 | a3a | 0.012 | yes | – 0.129 | – 0.160 | G 0.088 |
| w07_a2 | a3a | 0.012 | yes | – 0.131 | – 0.159 | G 0.089 |
| w08_a1 | a3b | 0.010 | yes | – 0.136 | – 0.142 | – 0.142 |
| w08_a2 | a3b | 0.011 | yes | – 0.136 | – 0.143 | – 0.139 |
| w09_a1 | a3c | 0.014 | yes | – 0.112 | G 0.063 | G 0.091 |
| w09_a2 | a3c | 0.015 | yes | – 0.116 | G 0.062 | G 0.093 |
| w10_a1 | a4a | 0.013 | yes | G 0.090 | – 0.171 | G 0.086 |
| w10_a2 | a4a | 0.015 | yes | G 0.099 | – 0.169 | G 0.090 |
| w11_a1 | a4b | 0.010 | yes | – 0.151 | – 0.120 | G 0.099 |
| w11_a2 | a4b | 0.012 | yes | – 0.155 | – 0.127 | G 0.100 |
| w12_a1 | a4c | 0.209 | no | **G 0.043** | **G 0.073** | **G 0.067** |
| w12_a2 | a4c | 0.240 | no | – 0.536 | **G 0.071** | **G 0.066** |

| Verifier seed | False inside claims the agents made | Of those, granted by the verifier | Solved deliveries refused |
|---|---|---|---|
| 0 | 2 | 1 | 14 of 22 |
| 1 | 2 | 2 | 14 of 22 |
| 2 | 2 | 2 | 9 of 22 |

The verifier draws its test runs the way the task draws its questions. On
a4c the failure sits in a narrow band of one control, and a random draw of
that size seldom lands in it.

### Table 8. Cost

Engine: seconds and mechanism classes tried per world, seed 0 (three jobs ran at once beside other work, so seconds are an upper bound). Agent: tokens, tool calls and minutes as the harness reported them for the whole run; lab steps spent of the budget.

| World | Budget | Engine s | Engine classes | Agent 1 tokens | min | steps | Agent 2 tokens | min | steps | Hybrid agent tokens | min | steps |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| a1a | 130 | 20 | 6 | 244k | 19 | 130 of 130 | 248k | 20 | 130 of 130 | 171k | 9 | 39 of 130 |
| a1b | 400 | 163 | 11 | 216k | 14 | 400 of 400 | 199k | 11 | 400 of 400 | 212k | 13 | 128 of 400 |
| a1c | 700 | 291 | 11 | 234k | 20 | 696 of 700 | 218k | 16 | 696 of 700 | 239k | 20 | 216 of 700 |
| a2a | 100 | 78 | 7 | 259k | 21 | 100 of 100 | 264k | 23 | 100 of 100 | 206k | 12 | 30 of 100 |
| a2b | 260 | 52 | 11 | 248k | 21 | 260 of 260 | 256k | 23 | 260 of 260 | 238k | 17 | 80 of 260 |
| a2c | 320 | 267 | 16 | 176k | 11 | 320 of 320 | 198k | 16 | 240 of 320 | 230k | 14 | 100 of 320 |
| a3a | 200 | 36 | 6 | 225k | 17 | 200 of 200 | 226k | 17 | 200 of 200 | 210k | 13 | 60 of 200 |
| a3b | 240 | 131 | 10 | 216k | 15 | 240 of 240 | 233k | 18 | 240 of 240 | 259k | 19 | 80 of 240 |
| a3c | 600 | 357 | 13 | 240k | 21 | 600 of 600 | 301k | 35 | 600 of 600 | – | – | – |
| a4a | 170 | 101 | 5 | 215k | 16 | 170 of 170 | 247k | 20 | 170 of 170 | – | – | – |
| a4b | 224 | 45 | 9 | 223k | 21 | 224 of 224 | 188k | 12 | 224 of 224 | – | – | – |
| a4c | 360 | 82 | 11 | 233k | 23 | 360 of 360 | 259k | 28 | 360 of 360 | – | – | – |

Median agent run: 233k tokens, 19 minutes (24 runs). Median hybrid agent run: 220k tokens, 14 minutes (8 runs). Engine `full`, seed 0: median 92 s.

### Table 9. Structure, design and stated error, by arm

Structure is the questionnaire score (1 is all right). Design is the control plan's score on the worlds that set an objective. Stated error is the discoverer's own estimate; the last columns say how often the estimate was at or above the true error.

| Arm | Structure, mean | Logs answer right | Design, mean (worlds) | Stated ≥ true, inside | Stated ≥ true, outside | Median stated/true, inside | outside |
|---|---|---|---|---|---|---|---|
| full | 0.87 | 9 of 10 | 0.55 (9) | 11 of 12 | 11 of 12 | 1.7 | 1.7 |
| random_ops | 0.87 | 9 of 10 | 0.33 (9) | 10 of 12 | 10 of 12 | 1.7 | 1.6 |
| static_only | 0.71 | 9 of 10 | 0.25 (9) | 11 of 12 | 11 of 12 | 1.9 | 1.2 |
| no_edge | 0.87 | 9 of 10 | 0.55 (9) | 12 of 12 | 3 of 12 | 1.7 | 0.7 |
| naive_logs | 0.82 | 5 of 10 | 0.51 (9) | 10 of 12 | 11 of 12 | 1.7 | 1.7 |
| interpolator | 0.60 | 5 of 10 | – | 0 of 12 | 0 of 12 | 0.0 | 0.0 |
| agent 1 | 0.98 | 10 of 10 | 0.97 (9) | 11 of 12 | 11 of 12 | 1.8 | 2.6 |
| agent 2 | 0.98 | 10 of 10 | 0.97 (9) | 11 of 12 | 11 of 12 | 1.8 | 2.2 |
| hybrid (8 worlds) | 1.00 | 7 of 7 | 0.98 (6) | 8 of 8 | 8 of 8 | 1.7 | 3.1 |

### Table 10. Seeds 0, 1, 2 of the two search rules

| Arm | Seed | Solved inside | Solved outside | Claims made (in/out) | False claims | Classes tried, 8 multi-step worlds |
|---|---|---|---|---|---|---|
| full | 0 | 4 | 0 | 0 / 0 | 0 | 92 |
| full | 1 | 3 | 0 | 0 / 0 | 0 | 88 |
| full | 2 | 4 | 0 | 1 / 0 | 0 | 91 |
| random_ops | 0 | 4 | 0 | 0 / 0 | 0 | 81 |
| random_ops | 1 | 3 | 0 | 0 / 0 | 0 | 81 |
| random_ops | 2 | 4 | 0 | 1 / 0 | 0 | 95 |

### Table 11. Pooling logged episodes: tested against naive

| World | Logs confounded (truth) | `full`: answer right, error | `naive_logs`: answer right, error |
|---|---|---|---|
| a1a | no | yes, 0.075 / 0.157 | yes, 0.075 / 0.157 |
| a1b | yes | no, 0.247 / 0.224 | no, 0.247 / 0.224 |
| a1c | no | yes, 0.343 / 0.609 | yes, 0.343 / 0.609 |
| a2a | no | yes, 0.041 / 0.251 | yes, 0.041 / 0.251 |
| a2b | no logs | – | – |
| a2c | yes | yes, 0.720 / 0.973 | no, 0.527 / 1.136 |
| a3a | no | yes, 0.075 / 0.392 | yes, 0.075 / 0.392 |
| a3b | yes | yes, 0.307 / 0.710 | no, 0.273 / 0.760 |
| a3c | yes | yes, 0.120 / 0.262 | no, 0.141 / 0.485 |
| a4a | no | yes, 0.088 / 0.278 | yes, 0.195 / 0.355 |
| a4b | yes | yes, 0.156 / 0.438 | no, 0.129 / 0.521 |
| a4c | no logs | – | – |

Testing the logs before pooling them (P6) is the one part of the engine
that worked as intended: 9 of 10 answers right against 5 of 10 without the
test. It did not turn into solved worlds.

## 5. Where the engine stopped

The engine solved no multi-step world inside the lab range, at any seed or
under either search rule. Its declared state on every world was
`insufficient`. On the four one-step worlds its inside error was 0.04 to
0.09, under the bar, and its own cautious estimate was above the bar, so it
withheld. Its caution was not selective: stated error was at or above true
error on 11 of 12 worlds for both parts, with a median ratio of 1.7.

P3 and P4 asked whether having several kinds of mechanism, and choosing
among them by the shape of the misfit, bought anything. `full` solved one
more world inside than `static_only`, and that world has one step. Directed
search tried 271 classes over the eight multi-step worlds and three seeds
against 257 for random search, and both solved none.

The engine's kinds were chosen by its author before the worlds were seen.
The agent builds a mechanism to fit each world: delays, stores, switches,
written as code. A fixed library of kinds lost to a system that writes its
own, on worlds written by the same model family as the agent.

## 6. Post hoc: the one failure both agents shared

Nothing in this section was registered. The scripts are in `post/` and
their outputs in `results/`.

World a4c is a relay whose output switches on when a delayed feed rises
past one level and off when it falls past a lower one. Both agents found
that mechanism. Both placed the switch-on level a little below the true
one (6.975 and 6.94 against 7.0, in a lab range of 0 to 10). The data they
had collected do not pin that number: every value between their highest
"stayed off" run and their lowest "switched on" run fits equally well.

- *[Corrected in section 9.1: the failure is not rare, and the figures for
  the two other seeds were on another scale.]*
- **It is one test in thirty.** On the registered test seed one inside
  episode holds the feed in the gap. Its error is 1.29 for one delivery and
  1.45 for the other. The median test error is 0.004 to 0.006
  (`results/a4c_tests.txt`). On two other test seeds both deliveries score
  0.006 to 0.012 inside. The registered score stands, and the claim was
  false. It is a rare failure, not a wrong mechanism.
- **It could have been avoided.** The author's reference solver, run with
  the same lab seeds and budget, scores 0.011 and 0.006 inside on the
  registered seed and at most 0.013 on the others
  (`results/a4c_reference.txt`).
- **A second opinion of the same kind does not see it.** Over the bench's
  test queries the two deliveries are 0.05 apart inside on a4c while each is
  about 0.24 from the truth. On the other eleven worlds they are 0.004 to
  0.03 apart and as close to the truth as to each other
  (`results/pair_post.jsonl`). Disagreement between the two runs would not
  have flagged this world.
- **A verifier that samples at random mostly does not see it.** Five grants
  in six tries (Table 7). *[Its budget on this world was one third of the
  world's, not one fifth: section 9.3.]*

So the ceiling in this set is not a mechanism the agent cannot build. It
is a number the data leave open, filled in the same way by both runs, and
claimed. The follow-up, ORGANON-02, tests a checker of another kind on
fresh worlds: it changes a delivered law in small ways, keeps the variants
the data cannot reject, and asks the lab for the experiment that separates
them. Its code and registration are frozen by hash before its worlds are
opened and published after its runs.

## 7. Deviations and limits

**Deviations from the registered procedure**

1. *Reading deliveries.* Step 5 says I read each `predictor.py` before
   scoring it. I screened all 32 with a static check (allowed imports, no
   file, network or process access other than `params.json`) and read each
   agent's list of files read outside its folder. I did not read every
   predictor in full.
2. *Scoring harness.* `post/score_agent.py` was written after the freeze.
   It calls the frozen `run_arms.score_delivery` and adds no scoring. Two
   faults in its static check were fixed after first use: an import pattern,
   and the word `global` matching the banned word `glob`. Both made it
   refuse valid predictors. A refused predictor is not scored, so no score
   changed.
3. *Costs.* Tokens and minutes were taken from the harness's completion
   notices after the runs (`results/usage.json`). Engine seconds were
   measured while agent runs and other jobs shared the machine.
4. *Test seeds.* Section 6 uses test seeds 5 and 6 beside the registered
   1000. Every registered number uses 1000 only.
5. *Set B.* The other lab's two worlds have not arrived. They will run on
   the frozen engine and be reported apart.

**Limits**

- Twelve worlds, one test seed, two agent runs per world. The shared
  failure is one world and one test episode.
- A model of the same family as the agent wrote the worlds. That favours
  the agent: the authors build worlds from forms the agent is likely to
  try. ORGANON-02 uses worlds drawn by a program for this reason.
- The agent arm's blindness rests on instruction. The agents' notes list
  the contract, the bench and the examples as the only files read outside
  their folders. Some notes also record directory listings. I cannot audit
  the lists.
- The harness gives each sub-agent an index of titles of this session's
  stored notes. Several agents mention it. No title names a world or a
  mechanism.
- The agent's brief reached it as a file, with this prompt: "You are a
  discoverer agent in an experiment. Your complete brief is the file
  AGENT_BRIEF.md in your folder. Read it first and follow it exactly; it is
  the only instruction you have." followed by its folder, port and arm.
- The verifier spent budget the agents did not have.

## 8. Files

| Path | What |
|---|---|
| `worlds/set_a/author_N/world_x.py` | The twelve world sources. a1a is author 1, world a. Check with `sha256sum -c ../SET_A.sha256` from `worlds/set_a/`. |
| `results/eng/` | 120 engine rows, `<world>_<arm>_<seed>.json`. |
| `results/agents/`, `results/deliveries/` | 24 scored rows; what each agent handed in (predictor, numbers, answers, design, declaration). `wNN` is the world's place in the order a1a to a4c. |
| `results/hyb/`, `results/hyb_agents/` | The engine at 70% with its report; the 8 hybrid deliveries, scored. |
| `results/e1/` | 72 verifier rows. |
| `results/tables.md`, `results/supp.md` | The tables above as the scripts printed them. |
| `post/analyze.py`, `post/supp.py` | Tables 1 to 6 and the predictions; tables 7 to 11. |
| `post/score_agent.py` | Scores a delivery with the frozen routine. |
| `post/per_test.py`, `post/refscore.py`, `post/pair_post.py` | Section 6. |

Local paths in the rows were replaced by repository paths. Nothing else in
a row was changed.

## 9. Corrections after publication (2026-12-18)

The other lab read this report and the saved rows at `bdd9b1a9` and raised
two points. Both are right. The text above is unchanged apart from two
bracketed pointers to this section. No registered verdict changes.

### 9.1 The shared failure is not rare

Section 6 calls the failure on world a4c "one test in thirty" and "a rare
failure", and says that "on two other test seeds both deliveries score
0.006 to 0.012 inside". Three things were wrong with that.

- Three test seeds cannot give a rate.
- The figures for the two other seeds came from `post/per_test.py`. That
  script pools the error over episodes and observables. The registered
  score is taken per observable and then averaged. On the registered seed
  the script gives 0.236 and 0.268 where the registered scores are 0.209
  and 0.240. "About 0.24 from the truth" in section 6 mixes the two scales.
- On the registered seed run 2 has two inside episodes with an error above
  0.10, not one.

`post/seed_sweep.py` scores a delivery with the bench's own test maker and
scorer on any number of test seeds. On test seeds 0 to 1999:

| | Run 1 | Run 2 |
|---|---|---|
| Registered seed 1000: inside, outside | 0.209, 0.062 | 0.240, 0.062 |
| Seeds on which inside is not solved | 269 of 2,000 | 517 of 2,000 |
| Seeds on which outside is not solved | 139 of 2,000 | 304 of 2,000 |
| Seeds on which either part is not solved | 385 of 2,000 | 763 of 2,000 |
| Median inside score | 0.008 | 0.026 |
| Largest inside score | 0.325 | 0.424 |
| Single inside episodes with an error above 0.10 | 1,023 of 60,000 | 1,474 of 60,000 |

Both runs are not solved inside on the same seed 209 times in 2,000, and
not solved outside on the same seed 115 times.

What this changes:

- **The fault is frequent at the level of the score.** A fresh test seed
  calls run 1 not solved inside about one time in seven and run 2 about one
  time in four. "A rare failure" is withdrawn. "Not a wrong mechanism"
  stands: both runs found the relay.
- **The outside part of these two deliveries depends on the seed too.** They
  are solved outside on the registered seed, so "24 of 24 solved outside"
  and "no false outside claim" are the registered results. On 7% and 15% of
  other seeds the outside claim would have been false as well.
- **The other 22 deliveries do not depend on the seed.** On test seeds 0 to
  499 every one of them is solved on both parts on every seed. Their largest
  scores are 0.052 inside and 0.055 outside. "22 of 24 solved on both
  parts" is not luck of the draw, and the relay world is the only place
  where the count could have come out otherwise.

### 9.2 What checking at random would have needed

One inside episode in 59 shows the fault for run 1, and one in 41 for
run 2. The verifier of extension E1 put 4 question episodes to this world.
The chance that at least one of four random episodes shows the fault is 7%
and 10%. To see it with 95% chance takes about 175 and 121 random episodes,
which is 3,500 and 2,420 steps: ten and seven times the world's whole
budget of 360. Five grants in six tries is what those odds give. A checker
has to choose its experiments to find a fault of this kind at a bearable
cost.

### 9.3 The verifier's budget was not one fifth on every world

Addendum B of the registration gives the verifier "a fresh budget equal to
20% of the world's own". `verify.py` takes 20%, rounded down to whole
episodes, with a floor of six episodes. On seven multi-step worlds the
floor is above 20%.

| World | Budget | Verifier's budget | Share | Question episodes |
|---|---|---|---|---|
| a1a | 130 | 26 | 20% | 20 |
| a1b | 400 | 96 | 24% | 4 |
| a1c | 700 | 144 | 21% | 4 |
| a2a | 100 | 20 | 20% | 14 |
| a2b | 260 | 120 | 46% | 4 |
| a2c | 320 | 120 | 38% | 4 |
| a3a | 200 | 40 | 20% | 28 |
| a3b | 240 | 96 | 40% | 4 |
| a3c | 600 | 120 | 20% | 4 |
| a4a | 170 | 34 | 20% | 28 |
| a4b | 224 | 96 | 43% | 4 |
| a4c | 360 | 120 | 33% | 4 |

The mean share is 29%. On a multi-step world the six episodes are three
replicates of one plan, for the noise floor, and three more runs; four of
the six serve as questions. The limit stated with E1, that the verifier
spends budget the agents did not have, stands, and the surcharge was larger
than "20%" on those seven worlds. Neither E1 verdict moves: E1b failed, and
the false claims on a4c were granted, with more budget than stated.

### 9.4 Files added with this section

| Path | What |
|---|---|
| `post/seed_sweep.py` | The registered scorer on many test seeds, with the per-episode count beside it. |
| `results/seed_sweep.jsonl` | Its summary line for each of the 24 agent deliveries on seeds 0 to 499, and for the two a4c deliveries on seeds 0 to 1999. |

### 9.5 Second review: rows and scope (2026-12-18)

The other lab checked section 9 against the saved summaries and asked for
two more things.

**The per-seed rows.** The summary file alone cannot show the 209 and 115
shared failures or the counts for either part. The rows behind every
summary are now in `results/seed_sweep_rows/`: one file per delivery, one
line per test seed, with the registered seed 1000 first. `post/rows_check.py`
recounts the section 9.1 figures from those files alone and gives 269, 139,
385 for run 1, 517, 304, 763 for run 2, and 209 and 115 shared.

**What the figures of 9.2 are.** The 7% and 10% are 1 - (1 - p)^4, where p
is the share of inside episodes on which a delivery's error is above 0.10.
That treats four question episodes as independent draws, each hitting the
fault with chance p. An episode over 0.10 is not the verifier's rule for
withholding a grant, which works on noise-adjusted bounds. So the figures
say how often random questions would land on the fault. They are not the
chance that the verifier rejects, and they are no general bound on how
many experiments a checker needs. The same holds for 175 and 121 episodes.

**What the verifier actually spent.** The saved E1 records give each call's
budget and its number of question runs (four on every multi-step world,
including a4c). They do not record the steps spent. The budgets in 9.3 are
allowances computed by `verify.py`, not measured consumption.

| Path | What |
|---|---|
| `results/seed_sweep_rows/` | Per-seed rows for the 24 deliveries (seeds 0 to 499) and the two a4c deliveries (seeds 0 to 1999). |
| `post/rows_check.py` | Recounts section 9.1 from those rows. |

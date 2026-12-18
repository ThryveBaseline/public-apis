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


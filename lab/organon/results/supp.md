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


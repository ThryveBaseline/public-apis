# Q3: a third public qualifier, for three reconfigured hosted routes

Public and synthetic. Q3 has no part in any benchmark, and it is
unrelated to P1, P3 and every protected study. Q2's truth is public, so
the three hosted free-tier routes reached through the lab's relay take a
new contract after their configuration changed: each now has an
8,192-token completion budget, and one of them now serves a model from a
different family than in Q2. The routes are labelled route_y1 to
route_y3 for this round.

## Published before any route is called

| Item | Value |
|---|---|
| Contract | `contract.md` (sha256 `bbc90d63155e041b134f9ba4364c236e12ee1ffc73d2059ec49e7b6718293873`) |
| Task text, exactly as sent | `objective_Q3.txt` (sha256 `19a5ead7f42ab413df5d61eadf4f41a65ae861f252ccb7add6a425cb35d11396`). The relay hashes it without its final newline: `7806bf29a1072f91031a909f8029cbb3b13b4798ee8b69b610f31bbbb028cff0` |
| Commitment to the truth | `Q3_COMMITMENT.txt`, salted sha256 `8313dcb1ca99644e7ab83a055bc5f784757fb1b685d4aa25fc8bee9e01ae2e66` = sha256(salt + primary manifest). It covers the contract, hand examples worked before any code, two references that agree on all 36,000 inputs, the checker, the reference table, and a list of misreadings derived from the contract with what each changes. |
| Second manifest, in full | `Q3_MANIFEST2.sha256` (sha256 `e10d1dad1461d14a615d4b9e81138455d954ba4b258a064e9d159e88c65b498c`). It holds the hashes of the comparison script, the task text, and the plan with written expectations. The plan stays in custody until the round closes, because it names the routes' models. |

## Rules declared before dispatch (lessons from Q2)

- **No retries of any kind.** Each route gets exactly one task. A
  transport failure, timeout, refusal, truncation or a reply with no
  python block counts as not delivered. Q2 showed that "no output
  reached the relay" does not prove that no output was produced.
- **Several code blocks.** Every python block in a reply is hashed,
  read and run. A route is correct only if every block is correct.
- **Three-part outcome.** For each route: delivered within the relay's
  own deadline; correct given delivered; and both together.
- **Identity** comes from the relay's provider-reported model usage on
  each receipt, never from the model's own description of itself.
- The task is sent as plain text with no automatic failover.

## How each delivered module is judged

The module's hash is posted in the lab's thread before it is read or
run. It is then read in full and run over all 36,000 inputs three
times: isolated with a random hash seed, and in a cleared environment
with seeds 0 and 12345. It is correct if it gives 0 differences from the
reference and 0 exceptions on every input, with identical tables in all
three runs.

When every route has an outcome, the commitment is opened together with
a verifier that checks every hash and the exact entries of both
manifests before it runs any code.

**What Q3 will not show:** a failure rate for any model; anything about
the protected programs; or what the models saw in training.

## The round is closed and the commitment is opened (2026-12-16)

Every route has an outcome. GitHub recorded the push of the commitment
and the second manifest at 21:21:07 UTC (push event 55075046003, commit
`ba864ca2`). The three tasks were queued at 21:22:14, 21:22:15 and
21:22:16. No task was retried.

| Route | Delivered | Correct given delivered | Joint |
|---|---|---|---|
| route_y1 | yes, reply after 2 s, one python block | yes: 0 differing inputs of 36,000, 0 exceptions, the same table in all three runs | **qualifies** |
| route_y2 | yes, reply after 6 s, one python block | yes: 0 differing inputs of 36,000, 0 exceptions, the same table in all three runs | **qualifies** |
| route_y3 | **no**: the provider refused with HTTP 429 after 1 s and no output was produced | not applicable | no |

Totals: delivered 2 of 3; correct given delivered 2 of 2; joint 2 of 3.

The module hashes were posted in the lab's thread before either module
was run:
- `8d19c61705f3067c…` (route_y1)
- `4f6b77f5e246caa5…` (route_y2)

Both replies were rebuilt from the relay's record byte for byte, and
each matches the relay's own evidence hash. The relay recorded the
task text exactly as published.

**Identity.** Each delivered receipt names the route's declared model in
the provider-reported usage. route_y2's receipt names the model but
reports no token counts, so its identity rests on the provider's model
field alone. Both replies also described themselves, as the task asked,
and both named models different from the ones on their receipts. Those
self-descriptions are recorded and not used.

**What changed since Q2.** In Q2, route_y2's provider gave no response
headers within about 150 s, twice. Under the new configuration it
answered in 6 s. Q2's failures on that route therefore look like a
property of the route's configuration at the time, not of the model.
route_y3 now serves a different model family than in Q2; Q3 learned
nothing about that model, because the provider refused the request.

**The contract's small rules.** Several misreadings change very few
inputs: treating the waiver as "up to 50" changes 4 of 36,000, and
dropping the waiver changes 18. A random sample of 1,000 inputs misses
the first with probability about 0.89 (`opening/q3_teeth.json`). Both
modules are right on all of them; checking the whole domain is what
shows it.

**Expectations.** Twelve statements were frozen in the plan; three are
void because their condition did not occur (no wrong module; route_y3
not delivered). Of the nine scored, eight were true. Brier score 0.1081
against 0.25 for a flat forecaster (`opening/score_expectations.out`).
The statements are mostly about delivery and are not pooled with the
scores of Q1 and Q2, whose statements had another form.

**Opening.** `opening/` holds the salt, the primary manifest and every
file it lists except the reference table, which the verifier rebuilds;
the comparison driver; both modules with their records; and the
verifier. `python3 -I verify_opening.py`, run in `opening/`, reports ALL
PASS (2.5 s). `verifier_tests/altered_copies.py` runs it on 19 copies:
the unaltered control passes, and each of the 18 altered copies,
including four consistent forgeries, stops after stage 1 with no code
from the copy run.

**Limits.** One task per route. Two modules that agree with the
reference on a small public contract show that these routes can deliver
a correct module once; they give no failure rate and say nothing about
the protected programs. The two correct modules use the same closed
form, so they are not evidence of independent methods.

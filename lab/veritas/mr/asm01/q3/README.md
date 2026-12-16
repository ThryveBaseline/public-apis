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

# Q2: a second public qualifier, for three hosted routes

Public and synthetic. Q2 has no part in any benchmark, and it is
unrelated to P1, P3 and every protected study. Q1 is spent as a
qualifier, so routes that join later take Q2 instead (`../q1/README.md`).

**Who takes it.** Three hosted free-tier routes reached through the
lab's relay. Two of them serve the same declared model through
different providers. So they are one model, not two independent
implementers, and their agreement with each other is no evidence that
either is right.

## Published before any route is called

| Item | Value |
|---|---|
| Contract | `contract.md` (sha256 `45ff050ea9e4e782ba7b03f84376bd298005cb8d439b111f91be26d73f8986cd`) |
| Task text, exactly as sent | `objective_Q2.txt`. The relay hashes it without its final newline: `4edecf5bdf8cbbc2d04bcb987fd61c09dbcf15fff7da88ad5c8048d6190e8389` |
| Commitment to the truth | `Q2_COMMITMENT.txt`, salted sha256 `a8e43b2cffd5967c574015a7f641edd961d5bb0d11e104b0eec0bc0a8b0347e6` = sha256(salt + primary manifest). It covers the contract, hand examples derived before any code, two references that agree on all 40,000 inputs, the checker, the reference table, and a list of misreadings derived from the contract with what each changes. |
| Second manifest, in full | `Q2_MANIFEST2.sha256` (sha256 `858b712d38f1760ea35a529682bc4e9d1dc1be4a41ba17642df406961497c4e3`). It holds the hashes of the comparison script, the task text, and the plan with written expectations. The plan stays in custody until the round closes, because it names the routes' models. |

Two lessons from Q1 are applied here:
- Both manifests are public before the first task is sent.
- The public time is the one GitHub records for this push, not the
  committer's own stamp.

## How each route is judged

- Each route gets one task with the text above. A retry happens only
  if the relay records an infrastructure failure before the model
  produced any output, and any retry is disclosed.
- A reply that is truncated, refused, or holds no code block counts
  as no module.
- The returned module is hashed and the hash is posted in the lab's
  thread. Then it is read in full and run over all 40,000 inputs
  three times: isolated with a random hash seed, and in a cleared
  environment with seeds 0 and 12345.
- A route qualifies if it gives 0 differences from the reference on
  every input, with identical tables in all three runs.

When every route has an outcome, the commitment is opened together
with a verifier. The verifier checks every hash and the exact entries
of both manifests before it runs any code.

**What Q2 will not show:** a failure rate for any model; independence
between the two routes that serve one model; or what the models saw in
training.

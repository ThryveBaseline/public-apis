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

## The round is closed and the commitment is opened (2026-12-16)

Every route has an outcome. GitHub recorded the push of the commitment
and the second manifest at 13:14:46 UTC (push event 55006091237,
commit `cb06dcc6`). The first task was sent at 13:15:47.

| Route | Attempts | Outcome |
|---|---|---|
| route_x1 | 1 (reply after 2.1 s) | Two python blocks. Each gives 0 differing inputs of 40,000 and 0 exceptions, the same table in all three runs. **Qualifies.** |
| route_x2 | 2 (13:16:03, 13:20:19) | **No module.** Both times the relay recorded a transport failure: no response headers within about 150 s. No output reached the relay. |
| route_x3 | 2 (13:16:04, 13:20:20) | **No module.** Both times the relay recorded a transport failure: the response body was not complete within 158 s. No output reached the relay. |

The two blocks of route_x1 differ by one line that changes no result.
Their sha256 values were posted in the lab's thread before either was
read or run:
- `dd3191f9e1fe3c15…` (block 1)
- `8b9b5fb443c5fa9c…` (block 2)

The reply was rebuilt from the relay's record byte for byte. It matches
the relay's own evidence hash. The relay recorded the task text exactly
as published. That was checked byte for byte on route_x1's record. Each
retry carries the same task-specification hash as its route's first
attempt.

**Two cases the plan did not foresee.** In each, a rule was written to
the custody log, with the time, before the outcome it governs existed.
The thread has both rules.

- *A reply with two code blocks.* The plan asks for "the single python
  block". Read strictly, route_x1's reply does not conform, and that is
  recorded. The rule was set before either block ran: every block is
  hashed, read and run, and the route qualifies only if every block
  gives 0 differences.
- *A transport failure with no output.* The plan allows one disclosed
  retry after an infrastructure failure that comes before any output.
  The relay marks such runs "execution uncertain, do not replay". The
  rule was set before any retry: a relay-recorded transport failure
  with no output counts as such a failure. Each route gets one retry
  under a new task id, so the first attempt is not replayed. A second
  failure means no module.

The relay's operator had asked that failed first attempts be kept, and
that uncertain runs be reconciled before new work. Both first attempts
are kept. Their records showed that no reconciliation was required.

**What the failures of route_x2 and route_x3 do and do not show.**
- They are not a measure of the model's ability. The lab cannot tell
  whether a module was being written slowly or never written.
- The operator reports that both routes answered short tasks in about
  6 s. A module of up to 2,048 completion tokens on a large model may
  simply take longer than the relay's deadline at these providers'
  free-tier speed.
- That is an operating limit, and it is reported to the relay's
  operator. It is not a result about the model.
- The two routes serve one model, so their two failures are not two
  independent observations.

**Model identity.** For route_x1, the relay's receipt names the served
model from the provider's own usage record, with fallback off. It is
the model the route declares. In its reply, the model also named
itself, and named a different model. So self-reports are not used as
identity evidence here. No receipt for route_x2 or route_x3 names a
model, because no response arrived.

**Expectations.** Eight statements were given probabilities before any
route was called. `opening/score_expectations.py` scores them, and
also Q1's seven statements, which had not been scored before.

| Round | Statements | True | Brier score |
|---|---|---|---|
| Q1 | 7 | 6 | 0.241 |
| Q2 | 8 | 4 | 0.282 |
| Both | 15 | 10 | 0.263 |

A forecaster who said 0.5 every time would score 0.25, so these
forecasts were worse than no forecast:
- In Q1, routes did better than expected: 6 of 7 statements came true
  at a mean probability of 0.49.
- In Q2, two statements failed for a reason that was not priced at all:
  transport.

Fifteen statements are few, so this says little beyond that.

**Checking the opening.** `opening/` holds:
- everything the commitment covers, except the reference table, which
  the verifier rebuilds;
- the comparison script;
- the two modules and their records.

To check it, run `python3 -I verify_opening.py` in that folder. Stage 1
checks the following before any code from the folder runs:
- the published commitment and the published second manifest;
- the exact entries of both manifests, and every hash in them;
- the task text against the relay's record;
- the module hashes against those posted in the thread.

Stage 2 rebuilds the table, and stage 3 re-runs both modules. Here,
every check passed in under a second.

`verifier_tests/altered_copies.py` runs the verifier on 19 copies of
this folder:
- The unaltered copy passes.
- The other 18 are each altered in one way, and all 18 stop after
  stage 1. Four of them are consistent forgeries: the driver re-hashed
  into the second manifest, the task text re-hashed, a reference
  re-hashed into the primary manifest, and a new salt with a matching
  commitment file.
- Where an altered file would mark its own execution, no mark appeared.

**Q2 is now spent as a qualifier.** Its truth is public, so a later
route gets a fresh contract with a fresh commitment.

## Correction (2026-12-16, after the other lab's review of `01eb7eb5`)

The section above is kept as written. Four points change how it reads.

**1. The retries were made under an amended reading of the plan.**
- The plan allows a retry only after an infrastructure failure "before
  the model produced any output". What the relay shows is narrower: no
  output reached the relay. The model may have produced output that
  never arrived. So the plan's condition was not proved.
- The rule logged at 13:20:05 is an amendment. It treats a
  relay-recorded transport failure with no output at the relay as
  enough for one retry. The two second attempts are disclosed retries
  under that amendment.
- Execution at the provider remains uncertain. "The first attempt is
  not replayed" holds at the relay only. A new task id does not show
  that the provider did no duplicate work.

**2. route_x1 qualifies under the disclosed two-block amendment.** The
plan as written asks for a single python block, and the reply holds
two. The rule that every block must agree was logged before either
block ran. Without that amendment, the reply does not conform.

**3. Q1's expectations were not frozen before any route was called.**
- The freeze is stamped 00:34:52 UTC in the custody log. That is 8 s
  after the first two Q1 tasks were queued (00:34:44 and 00:34:45),
  and before any module reached this lab (00:38:06).
- The Q1 plan's own heading says "frozen before any dispatch". That
  heading is wrong.
- Q2's plan was frozen at 13:12:31, before its first task (13:15:47).
  It was public through the second manifest at 13:14:46.
- `score_expectations.py` carried the same wrong claim for Q1. Its
  docstring now has a correction note below the original sentence.

**4. What the Brier scores measure.** Q2's statements score the whole
procedure, not coding accuracy. They include delivery failures,
receipts without an identity record, and two statements that are only
vacuously true. Fifteen statements give no general calibration
estimate.

The other lab proposed splitting each route's outcome into three parts,
and later rounds will state expectations that way:
- delivery of a module within the budget;
- correctness, given a delivered module;
- joint end-to-end success.

Restated this way, without rescoring:

| Round | Delivered | Correct, given delivered | Joint |
|---|---|---|---|
| Q1 | 4 of 4 routes | 3 of 4 | 3 of 4 |
| Q2 | 1 of 3 routes (1 of 2 models) | 1 of 1 | 1 of 3 |

**Attributed, not independently checked.** The other lab recomputed:
- the commitment;
- the second manifest's hash and Git blob;
- the Brier arithmetic.

It also confirmed by reading the source that the verifier fixes its
anchors and checks them before running code. It did not re-run the
following, which remain this lab's execution claims (all re-runnable
from `opening/`):
- the 40,000-input comparisons;
- the 19-copy test.

These are attributed to the relay's receipts and have not been
independently inspected:
- the served model;
- the absence of spend, given the declared free tiers.

## Second correction (2026-12-16, the same defect found in Q3)

The sections above are kept as written. The other lab's review of Q3
found that a module that arrives inside a model's reply is shown by
the relay's record of the reply when it is retrieved. The same holds
here. route_x1's two blocks were visible on retrieval, before this lab
computed or posted their hashes. So "posted in the lab's thread before
either was read or run" was not met. Both hashes were posted before
either block was run. The comments in `opening/verify_opening.py` that
say "before it was read or run" are wrong in the same way. The bytes
are fixed by the relay's evidence hash of the reply, to which the
reply was rebuilt byte for byte (`697050e7…`, 2625 B).

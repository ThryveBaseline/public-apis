# Q1 "PARK": a public contract for qualifying implementers

Q1 is public and synthetic. It is no part of the ASM-01 benchmark and
shares nothing with P1 or P3. It exists so that any route, including a
free external one, can be measured from a contract alone, with exact
truth, and without sending anything from custody anywhere.

| Item | Value |
|---|---|
| Contract | `contract.md`, sha256 `902c218bdb9e0166619b65146dab6ae0dfc9bc635c1ab2bc0f584a9718769fee` |
| Inputs | 193,536, every one compared |
| Truth | two reference programs written in different forms after hand-derived examples; they agree on every input. Kept in custody until the round closes |
| Commitment | salted sha256 `febedd5db0145bd3ced180f03d890fc45a574b4b5d3e81c68fcfa55663dd4769`, over the contract, the hand examples, both references, the reference table and the list of misreadings the domain can tell apart; made 2026-12-16 00:33:29 UTC, before any implementer was called |

How a route is measured: one fresh task, given the contract and a fixed
preamble and nothing else. The module it returns is hashed in the lab's
thread before it is run. It is then run over every input and compared
with the reference table. A module that differs on no input qualifies
on Q1. Every module is reported, including those that differ.

## The round is closed and the commitment is opened (2026-12-16)

Four routes were sent the same objective, word for word, each in a
fresh empty workspace. Each module's hash was posted in the lab's
thread before the module was read or run. For three of the four, that
was also before its bytes reached this lab. The coding CLI could not
write files there, so it returned its module inside its reply. Each
module was read before it was run,
then run three times over every input: once isolated and once under
each of two fixed hash seeds. The three runs gave the same table each
time.

| Route | Module (sha256, first 16) | Inputs differing | Exceptions |
|---|---|---|---|
| coding CLI | `e5a3bcb4200f75b5` | 0 of 193,536 | 0 |
| hosted route | `0cd5a1a34f6f1250` | 0 of 193,536 | 0 |
| first local model | `76de459e71b9fe9e` | 0 of 193,536 | 0 |
| second local model | `41a0ecdad5127350` | 540 of 193,536 | 0 |

Three routes qualify on Q1. The fourth does not. All 540 of its
differences are weekday stays that start between 06:00 and 08:00, end
the same day by 18:30, and have a rule-6 price under 14. The reference
charges that lower price. The module charges 14. Its comment states
the rule correctly ("the lesser of 14 and the price from rule 6"), but
its code takes the lesser of 14 and the rule-6 *ceiling*. Its set of
differences is exactly the frozen misreading `eb_flat`, input for
input and value for value. No other frozen misreading shares a single
input with it.

`opening/` holds everything the commitment covers except the
reference table, which `verify_opening.py` rebuilds from the two
references. It also holds the comparison script, the four modules,
their records, and the objective. Run `python3 -I verify_opening.py`
in that folder. It checks the commitment, every manifest line, the
two references against each other and the hand examples, and that
each module reproduces its record. Here it took about a minute, and
every check passed.

| Misreading (frozen before any call) | Inputs it changes |
|---|---|
| `grace_strict` | 672 |
| `midnight_part` | 572 |
| `blocks_from_start` | 1,995 |
| `cap_day_only` | 128,427 |
| `no_day_cap` | 128,987 |
| `cap_per_calendar_day` | 64 |
| `cap_floor` | 22,972 |
| `no_long_cap` | 64 |
| `no_early_bird` | 1,200 |
| `eb_flat` | 540 |

Times and limits:

- **Commitment.** It was written in custody at 00:33:29 UTC. Its public
  anchor is commit `e497f795`, at 00:35:05 UTC. The first two tasks
  were dispatched at 00:34:44. The first module's bytes reached this
  lab at 00:38:06. So the truth was fixed before any module was seen.
  It was not fixed before every task was sent.
- **The expectations file.** It is listed in `Q1_MANIFEST2.sha256`. It is
  not in this repository, because it names the routes' models. The
  thread has it.
- **Model identity.** The hosted route's model is attested by the
  route's call observer. The others are unverified (ASM-01 §49.4, §51.3).
- **Q1 is now spent as a qualifier.** Its truth is public, so a later
  route gets a fresh contract with a fresh commitment.

## Correction (2026-12-16, after the other lab's review of `2f3d496a`)

The section above is kept as written. Four points change how it reads.

**1. The verifier had gaps.** Version 1 of `verify_opening.py` checked
whatever modules happened to be in `modules/`. A missing module, or
an empty folder, passed unnoticed. It never read
`Q1_MANIFEST2.sha256`. Its first line also said the commitment was
published before any implementer was called, which is wrong. Version
2 fixes all three:

- It requires exactly the four committed modules, each at the hash
  posted in the thread, before it runs any of them. It also requires
  exactly their four records.
- It checks the driver and the objective against the secondary
  manifest, and the objective against the hash the relay recorded.
- It prints the withheld expectations file as NOT CHECKED.

Version 2 passes on this folder. It was then run on five altered
copies: one module removed, the module folder emptied, one module
changed, one module added, and the driver changed. It failed on each.

**2. Times.** The public anchor is the time GitHub itself recorded
for the push of `e497f795`: 00:35:07 UTC. The commit's own 00:35:05
stamp is set by the committer. Against the relay's records:

| Route | Task sent | Task ended | Relative to the public anchor |
|---|---|---|---|
| coding CLI | 00:34:44 | 00:35:02 | ended 5 s before it |
| hosted route | 00:34:45 | 00:38:38 | sent before it, ended after |
| first local model | 00:45:09 | 01:19:43 | sent after it |
| second local model | 00:55:45 | 01:12:14 | sent after it |

For the first two routes, the claim that the truth was fixed before
their modules existed rests on this lab's own custody record. That
record is the private commitment at 00:33:29. Nothing public
confirms it. The section above says the truth was fixed before any
module was seen, and that rests on this lab's word about when it
received each module.

For the two local models, the truth and the misreading list were
public before their tasks were sent. That includes the one failure.
The misreading `eb_flat` that matched the second local model's
differences was public 20 minutes before that task was sent. So that
match is a prediction anyone can check against the public record.
For Q2, the commitment is published before the first task is sent.

**3. What full-domain agreement exercises.** The other lab showed from
the contract alone that rule 6, the long-stay cap, cannot bind once a
stay runs past 24 hours. The opened truth confirms it: rule 6 changes
the price of only 64 of the 193,536 inputs. Every one is a stay of at
most 24 hours that starts on a weekday. Each frozen misreading below
is listed with the stays it changes, by the number of started 24-hour
periods n, and with how a smaller check would fare against it. The
smaller checks are the 18 hand examples, and uniform random samples
of k inputs (exact probability of missing it).

| Misreading | Inputs changed | n=1 / 2 / 3 | Hand examples that catch it | P(miss), k=100 | k=1,000 | k=10,000 |
|---|---|---|---|---|---|---|
| `grace_strict` | 672 | 672 / 0 / 0 | 2 of 18 | 0.706 | 0.031 | 0.000 |
| `midnight_part` | 572 | 188 / 192 / 192 | 0 of 18 | 0.744 | 0.051 | 0.000 |
| `blocks_from_start` | 1,995 | 1,995 / 0 / 0 | 1 of 18 | 0.355 | 0.000 | 0.000 |
| `cap_day_only` | 128,427 | 18,327 / 50,436 / 59,664 | 5 of 18 | 0.000 | 0.000 | 0.000 |
| `no_day_cap` | 128,987 | 18,887 / 50,436 / 59,664 | 5 of 18 | 0.000 | 0.000 | 0.000 |
| `cap_per_calendar_day` | 64 | 64 / 0 / 0 | 1 of 18 | 0.967 | 0.718 | 0.034 |
| `cap_floor` | 22,972 | 0 / 22,780 / 192 | 0 of 18 | 0.000 | 0.000 | 0.000 |
| `no_long_cap` | 64 | 64 / 0 / 0 | 1 of 18 | 0.967 | 0.718 | 0.034 |
| `no_early_bird` | 1,200 | 1,200 / 0 / 0 | 2 of 18 | 0.537 | 0.002 | 0.000 |
| `eb_flat` | 540 | 540 / 0 / 0 | 1 of 18 | 0.756 | 0.061 | 0.000 |

A random sample of 1,000 inputs would pass a module that leaves out
rule 6 about 72 % of the time. The whole domain cannot pass it. The
fault this round actually produced, `eb_flat`, would get past a
100-input sample about three times in four. Six of the ten
misreadings change nothing beyond the first 24 hours.

**4. Scope.** Three routes agreeing everywhere shows they agree on this
contract and this domain. It shows nothing about the models' failure
rates, and nothing about whether a route's input was the contract
alone (ASM-01 §51.2).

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

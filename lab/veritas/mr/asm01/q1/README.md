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

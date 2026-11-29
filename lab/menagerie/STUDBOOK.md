# The Menagerie — Breeding Registry

**Program:** selective breeding of specialist agents from the wshobson/agents + VoltAgent gene pools, run by the `agent-geneticist` (see `lab/new-specialists/agent-geneticist.md`).
**Protocol:** parallel breeding for maximally distant domains → fitness trial per offspring (its rubric's representative task) → independent scoring by an `eval-judge` who did not breed or train any animal → the two fittest are cross-bred into Generation 2 to test whether hybrid vigor compounds or dilutes with depth → lessons feed back into the geneticist itself.

## Lineage

```
wshobson gene pool ─┐
                    ├─► agent-geneticist (wild type, hand-written)
VoltAgent gene pool ┘        │
         ┌───────────────────┼────────────────────────┐
         ▼                   ▼                        ▼
   [Gen 1a: negotiation]  [Gen 1b: data story]  [Gen 1c: hard SF]
         │                   │                        │
         └──── fitness trials → eval-judge scoring ───┘
                             │
                   top two performers
                             ▼
                  [Gen 2: cross-breed] → trial → judge
```

Prior validated line (first recursion test, 2026-11-29 session 1):
`agent-geneticist` → `open-data-experimentalist` (4 parents; passed fitness 5/5, one criterion deferred to a connected run).

## Registry

| ID | Name | Gen | Domain | Parents | Trial | Verdict |
|----|------|-----|--------|---------|-------|---------|
| M-00 | open-data-experimentalist | 1 | citizen science | ab-test-analysis, data-scientist, scientific-literature-researcher, api-documenter | PM2.5 strike-day design | **KEEP** (5/5) |
| M-01 | negotiation-architect | 1 | negotiation | risk-manager, competitive-analyst, sales-engineer, legal-advisor | _in trial_ | — |
| M-02 | data-storyteller | 1 | data storytelling | data-scientist, trend-analyst, business-analyst, technical-writer | _in trial_ | — |
| M-03 | hard-sf-world-engineer | 1 | hard-SF worldbuilding | scientific-literature-researcher, first-principles-thinking, game-developer, risk-manager | _in trial_ | — |

**Birth notes, Gen 1:** every chamber independently converged on 4 parents (the geneticist's "fertile range" cap). Notable trait resolutions: M-01 settled sales-drive vs risk-discipline *for* walk-away discipline ("a no-deal above-BATNA outcome is a win; a signed deal below reservation price is a loss"); M-02 resolved extrapolation-enthusiasm vs rigor by adding a hostile-fact-checker step ("attack the surprise"); M-03 confined fiction's evidence exemption to exactly one declared departure, managed through the risk-manager parent's model-risk register reborn as a "Departure Ledger." Declared at-risk failure modes, for the judge to hunt: deal-closing back-solving the reservation price (M-01); narrative seduction via counting artifacts (M-02); the smuggled second miracle (M-03).
| M-04 | _awaiting Gen 1 results_ | 2 | cross of top two | — | — | — |

## Trial records

(appended as trials conclude)

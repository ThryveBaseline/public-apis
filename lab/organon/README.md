# ORGANON: a discovery engine built from different kinds of reasoning

**Status: under construction.** This folder holds the bench first. The
engine, its registration and its results follow, each frozen by hash
before the step that could bias it.

## The question

TEAM-01 (`../team01/`) found that adding members of the same kind to a
strong team mostly repeats the team's shared errors. This program asks
whether that limit can be passed by assembling reasoning of different
kinds, and whether a system can recognise that its current way of
thinking is insufficient and select or build another.

## What is here

| File | What it is |
|---|---|
| `CONTRACT.md` | The hidden-world contract: what a discoverer sees, what it must deliver, how it is scored, what a world author must provide. |
| `bench.py` | The budgeted lab, the scoring and the world validator. |
| `examples/` | Two dull worlds that show the interface. |

## Rules of the program

- No provider is called and nothing is spent. Numpy and the standard
  library only.
- Worlds used for confirmation are written by authors who have not seen
  the engine. The engine is frozen by hash before any such world is
  opened.
- Expectations are written before a run. Failures are kept.

# ORGANON-02, deviation 1: the agent runs restart on another model

Recorded 2026-12-18, before any restarted run began.

## What happened

The first attempt at the 24 agent runs began after the commitment (`3ce02e82`) and the world
hashes (`c8da12eb`). Part-way through it, the model behind the agent runs reached its usage
limit. Five runs had handed back a delivery; the other nineteen were cut off, some after
spending their whole lab budget but before writing their deliverables. The model is not
available again for several days.

## What the registration says

"A run lost to a fault of the harness (server down, session cut) may be started again once, in
a clean folder, and the restart is recorded." It also says that the two runs on a world are the
same model with the same brief.

## What is done

1. All 24 runs start again, in clean folders, on another model from the same vendor. This
   applies the restart rule to the nineteen runs that were cut off. It also re-runs the five
   that had delivered, which the rule does not cover. Without that, either a world's two runs
   would be on different models (one world), or the model would change between worlds (three
   worlds). Re-running all 24 keeps the registered design: one model for every agent run, and
   the same model within each pair. The decision covers every run, whatever its earlier
   result.
2. Everything from the first attempt (the five deliveries and their scores, the nineteen partial
   folders, the server logs) is kept in custody. The SHA-256 of its manifest, 1,570 files, is
   `bf1a3942e7bc27d1e7318cab41eb04f325f51bd477feedcd868082a3a7dfa7cc`. The results report the
   five earlier deliveries apart, next to the restarted runs on the same worlds. They decide no
   prediction.
3. The runs go in three batches. Each batch holds both runs of one world from each of the four
   cells, so that an interruption leaves whole cells behind.
4. Nothing else changes: the same worlds, world seeds, brief, prompt, server, scoring, checker,
   loop, second pass, predictions and analysis, all as frozen in `FREEZE.sha256`.

## Limits this adds

- The registrant has seen the scores of the five earlier deliveries and the notes of one of
  them. No frozen file can change, so this can only affect what is written about the results.
- The restarted agents work under the same instruction-based blindness as before. The
  first attempt's files sit in the hidden folder, not in the agents' folders.

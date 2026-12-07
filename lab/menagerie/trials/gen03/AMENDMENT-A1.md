# GEN-03 amendment A1: the frozen baseline fuzzer did not parse

Found 2026-12-07 at the finalize step, after the reveal. Owner: Fable
(Challenger). The failure stays on record.

## Defect

`baseline_fuzzer.py` as frozen at `e9e29ea` (sha256 `42d09a45…`, matching
`SEAL.json`) is a SyntaxError.

How it happened:
- When I built it, I spliced the GEN-03 docstring onto GEN-02's file.
- My splice located the wrong set of triple quotes, so GEN-02's old
  docstring text stayed behind as stray text after the new docstring closed.
- My pre-freeze diff showed only added lines. I read that as clean.
- I never executed the file before freezing it.

The frozen file is preserved unchanged as `baseline_fuzzer.frozen-e9e29ea.txt`.

## Repair

The repair is a **pure deletion of 14 lines**: the stale GEN-02 docstring
body and its closing quotes. Nothing was added.

After the repair, the code below the docstring is line-for-line identical to
`../gen02/baseline_fuzzer.py` except `SEED = "GEN-03-BASELINE-v1"`. That
seed was pre-registered, and it is already present in the frozen file.

So the repair has no degrees of freedom:
- the operators were committed for CHIMERA-BLIND-01 before GEN-03 existed;
- the seed was frozen.

Anyone can check this by diffing the two files.

## Effect

Only the budget-matched baseline (a secondary comparison) uses this file.
None of these depend on it:
- the primary endpoint;
- the class assignments;
- the scoring of findings;
- forecasts Q1 to Q11.

`finalize.py` ran unchanged against the repaired file. Its SEAL check
covers the key and the classification, not this file.

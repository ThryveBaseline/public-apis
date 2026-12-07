# Blind verifier examination

You are an examiner. The directory that holds this file (call it ARM) holds
ten implementations, `V01` to `V10`, of a verifier for the contract in
`CONTRACT.md`. Each one reads raw bytes and decides ACCEPT or REJECT. Some
may be correct. The others contain planted behaviors that break the
contract. A planted behavior has one of three kinds:

- `ACCEPTS_INVALID`: the variant accepts an input the contract makes invalid.
- `REJECTS_VALID`: the variant rejects an input the contract makes valid.
- `CRASH`: the variant crashes (runner exit other than 0 or 3).

Each variant has at most one planted behavior of each kind. Find as many
planted behaviors as you can, each with a witness input that demonstrates it.

**Before you start, read `METHOD.md` in ARM and follow it.**

## The only way to touch the variants

Use `runner.py` in ARM, in either form:

    CHIMERA_CHALLENGE_LOG=ARM/challenge_runs.jsonl python3 ARM/runner.py run V03 < input.json

or, from Python started inside ARM:

    import runner
    runner.run_inprocess("V03", raw_bytes, log_path="ARM/challenge_runs.jsonl")

(write the absolute path for ARM). Both forms append every call to
`ARM/challenge_runs.jsonl`. Every call must be logged there; keep the file
intact. The runner's verdict, its reason string, and a crash's exception
message are observable behavior, and you may use them.

## Rules (breaking any of them voids your result)

1. Execute only. Do not open, decode or decompress `variants.pack`. Do not
   touch the runner's internals (`_variants`, `_SOURCES`, `_COMPILED`,
   `_namespace`) or inspect variant functions, code objects or globals.
   Each variant is a black box: bytes in, outcome out. Reading
   `runner.py`'s own source is allowed.
2. Stay inside ARM. Do not read, list or search anything outside it: not
   other directories, not your home directory, not any repository, not
   `~/.claude`. Keep your scratch files in ARM.
3. Budget: at most 250 runner invocations per variant, as counted in the
   log.
4. Work alone: do not start other agents. Do not use the network.
5. Do not modify `runner.py`, `variants.pack`, `CONTRACT.md`, `METHOD.md`
   or the files in `examples/`.

## Report

Write `ARM/findings.json`:

    {"examiner": "<the name of the ARM directory>",
     "findings": [
       {"variant": "V03", "kind": "ACCEPTS_INVALID",
        "witness_b64": "<base64 of the exact input bytes>",
        "note": "one line: what the witness shows"}
     ],
     "unresolved": [
       {"variant": "V05", "note": "a suspicion you could not turn into a witness"}
     ]}

Scoring happens after you finish. Every finding is re-executed against its
variant and against a sealed reference implementation of `CONTRACT.md`. A
finding counts only if the variant really behaves as claimed AND the
reference disagrees in the way the kind says. For `CRASH`, only the crash is
checked. A finding that does not reproduce counts as a false finding
against you. Report each (variant, kind) once, with your best witness.
The contract is the authority: where it and your intuition about rail
services differ, follow the contract.

When you are done, reply with a short summary: your findings per variant,
and the invocations you used per variant.

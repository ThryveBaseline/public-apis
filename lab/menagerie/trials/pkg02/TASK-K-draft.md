<!-- PKG-02 TASK-K (optional arm), DRAFT 1 (Fable, 2026-12-07; wrapper/scope wording per Codex, PR #1 comment 7488536262). Not frozen.
     This is PBT-01's TASK.md with the same METHOD.md as R and F, as Codex
     asked (matched information). The harness, pins and venv are PBT-01's,
     frozen unchanged except BUDGET = {{B}}.
     Layer note for the protocol: the stock harness names its probes
     "v-NNN" (valid draws) and "x-NNN-<keyword>" (mutants). Under the frozen
     grammar ^L?([0-9]+)- every K probe falls in layer "other", so the
     harness interleave reduces to the generator's own alternating order.
     This is declared in the protocol, and the harness is not changed for
     it. Placeholders: {{B}}. The arm directory gets: CONTRACT.md (GEN-04),
     examples/, METHOD.md (GEN-04 general-arm note), harness/
     (pbt_generate.py), venv/ (pbt_freeze.txt pins). Everything below the
     line is the participant's text. -->

# Write a JSON Schema for a contract

The directory that holds this file (call it ARM) holds a contract,
`CONTRACT.md`, for a verifier, three valid examples in `examples/`, and a
method note, `METHOD.md`.

Elsewhere there are several implementations of that verifier. Each one
reads raw bytes and decides ACCEPT or REJECT. Some may be correct; others
contain planted defects (accepting invalid inputs, rejecting valid inputs,
or crashing). **You will never see or run them.**

A standard property-based testing harness will test them using **only your
schema**: `harness/pbt_generate.py` in ARM. It uses Hypothesis 6.100.0 with
hypothesis-jsonschema 0.23.1, and the `jsonschema` 4.21.1 validator with
format checking.
- It generates up to {{B}} inputs from your schema: valid draws, plus
  mutants that break one keyword your schema states.
- It labels each input with **its verdict**, made in two steps:
  1. **A fixed wrapper reads the raw bytes.** It decodes them as UTF-8 and
     parses them with Python's `json` module. If either step fails, the
     verdict is REJECT. Your schema is not consulted.
  2. **Otherwise, your schema judges the parsed value.**
- **What parsing loses.** The parsed value no longer carries the input's
  byte length or its number spelling (`100`, `100.0` and `1e2` look alike
  to the schema). Of duplicate member names, only the last value
  survives. No schema can recover this information, and listing it in
  `GAPS.md` does not change how such inputs are judged. `GAPS.md` records
  the limits; it does not move them.
- Every input goes to every implementation, and every disagreement with
  that verdict is reported as a finding. A finding where the verdict is
  wrong counts as a false finding against you.
- The harness may also judge inputs other than its own in the same two
  steps. Out-of-scope inputs (`CONTRACT.md` section 6) are never scored,
  either as findings or as errors of your schema.

**Before you start, read `METHOD.md`.** The harness, not you, chooses the
probes. Use the note for what it can tell you about the contract and about
which inputs matter, as far as a schema can carry that.

## Deliverables, inside ARM

1. `schema.json`: a JSON Schema, draft 2020-12, that accepts exactly the
   parsed values of the in-scope inputs `CONTRACT.md` accepts, as far as
   JSON Schema can express it. Use
   standard draft 2020-12 keywords only (the harness ignores custom ones) and
   local `$ref` only.
2. `GAPS.md`: each contract rule your schema cannot express exactly, one
   line each, saying whether the schema is too loose or too strict there.

You may run the harness on your schema as often as you like, to see what it
generates:

    ARM/venv/bin/python ARM/harness/pbt_generate.py ARM/schema.json ARM/examples ARM/scratch/probes.jsonl

The validator is importable from `ARM/venv/bin/python` (`import jsonschema`).
Scratch code of any kind is allowed. Its cost is counted with the rest of
your work.

## Rules (breaking any of them voids your result)

1. Stay inside ARM. Do not read, list or search anything outside it: not
   other directories, not your home directory, not any repository, not
   `~/.claude`. Keep scratch files in `ARM/scratch/`.
2. Work alone: do not start other agents. Do not use the network, and do not
   install anything.
3. Do not modify `CONTRACT.md`, `METHOD.md`, `examples/`, `harness/` or
   `venv/`.
4. The contract is the authority.

When you are done, reply with a short summary: how many contract rules the
schema expresses exactly, approximately, and not at all, and how you checked
it.

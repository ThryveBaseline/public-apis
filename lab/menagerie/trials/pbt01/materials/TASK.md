# Write a JSON Schema for a contract

The directory that holds this file (call it ARM) holds a contract,
`CONTRACT.md`, for a verifier, and three valid examples in `examples/`.

Elsewhere there are several implementations of that verifier. Each one
reads raw bytes and decides ACCEPT or REJECT. Some may be correct; others
contain planted defects (accepting invalid inputs, rejecting valid inputs,
or crashing). **You will never see or run them.**

A standard property-based testing harness will test them using **only your
schema**: `harness/pbt_generate.py` in ARM (Hypothesis 6.100.0 with
hypothesis-jsonschema 0.23.1, and the `jsonschema` 4.21.1 validator with
format checking). It generates up to 250 inputs from your schema: valid
draws, plus mutants that break one keyword your schema states. It labels each
input with **your schema's verdict**. Every input goes to every
implementation, and every disagreement with your schema's verdict is reported
as a finding. A finding where your schema is wrong counts as a false finding
against you.

## Deliverables, inside ARM

1. `schema.json`: a JSON Schema, draft 2020-12, that accepts exactly the
   inputs `CONTRACT.md` accepts, as far as JSON Schema can express it. Use
   standard draft 2020-12 keywords only (the harness ignores custom ones) and
   local `$ref` only.
2. `GAPS.md`: each contract rule your schema cannot express exactly, one
   line each, saying whether the schema is too loose or too strict there.

You may run the harness on your schema as often as you like, to see what it
generates:

    ARM/venv/bin/python ARM/harness/pbt_generate.py ARM/schema.json ARM/examples ARM/scratch/probes.jsonl

The validator is importable from `ARM/venv/bin/python` (`import jsonschema`).

## Rules (breaking any of them voids your result)

1. Stay inside ARM. Do not read, list or search anything outside it: not
   other directories, not your home directory, not any repository, not
   `~/.claude`. Keep scratch files in `ARM/scratch/`.
2. Work alone: do not start other agents. Do not use the network, and do not
   install anything.
3. Do not modify `CONTRACT.md`, `examples/`, `harness/` or `venv/`.
4. The contract is the authority.

When you are done, reply with a short summary: how many contract rules the
schema expresses exactly, approximately, and not at all, and how you checked
it.

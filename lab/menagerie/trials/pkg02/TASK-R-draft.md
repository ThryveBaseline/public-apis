<!-- PKG-02 TASK-R, DRAFT 1 (Fable, 2026-12-07; scope and totality wording per Codex, PR #1 comment 7488536262). Not frozen.
     Placeholders: {{B}} = probe budget per implementation (GEN-04 freeze);
     {{METHOD_LAYERS}} = the general-arm method note's layers, numbered in
     order (Codex). The arm directory gets: CONTRACT.md (GEN-04), examples/,
     METHOD.md (GEN-04 general-arm note), tool/ (frozen tool A or B tree at
     73cab57, __pycache__ removed), tool/OLD-CONTRACT.md (GEN-03 contract).
     Everything below the line is the participant's text. -->

# Re-point a probe-generation tool

The directory that holds this file (call it ARM) holds a contract,
`CONTRACT.md`, for a verifier, three valid examples in `examples/`, and a
method note, `METHOD.md`.

`ARM/tool/` holds a working probe-generation tool that someone else built
for a **different** contract, a rail service record. That contract is in
`tool/OLD-CONTRACT.md`. Its facts are meant to live in `tool/model.py`, and
the generic machinery in the other files.

Elsewhere there are several implementations of the verifier in
`CONTRACT.md`. Each one reads raw bytes and decides ACCEPT or REJECT. Some
may be correct. The others contain planted behaviors that break the
contract, of three kinds:

- `ACCEPTS_INVALID`: the implementation accepts an input the contract makes
  invalid.
- `REJECTS_VALID`: the implementation rejects an input the contract makes
  valid.
- `CRASH`: the implementation crashes.

Each implementation has at most one planted behavior of each kind.

**You will never see or run those implementations.** Your job is to
re-point the tool at `CONTRACT.md`, so that, run once and with no feedback,
it generates the inputs most likely to expose such behaviors, each with the
contract's verdict on it.

**Before you start, read `METHOD.md` and follow it.**

## Deliverables, all inside `ARM/tool/`

1. `model.py` rewritten for `CONTRACT.md`.
2. `oracle.py` defining `verify(raw: bytes) -> bool`. Two separate
   requirements:
   - **Correct:** on every input that is in scope (`CONTRACT.md` section 6),
     it returns `True` exactly when `CONTRACT.md` accepts the input.
   - **Total:** on every input, in scope or not, it returns a `bool` and
     never raises.
3. `generate.py`. Running `python3 tool/generate.py` with ARM as the working
   directory writes `ARM/probes.jsonl`: at most {{B}} lines, each one JSON
   object
   `{"id": "<short name>", "b64": "<base64 of the exact input bytes>", "expect": "ACCEPT" or "REJECT", "why": "<one line>"}`.
   - `expect` must be exactly `verify` on those bytes.
   - The run must be deterministic (the same bytes every time), use only
     the Python standard library, finish in under 60 seconds, and not use
     the network.
4. **Probe ids.** Each id starts with its METHOD layer number and a hyphen,
   `1-…`, `2-…` and so on, in the order the note gives its layers
   ({{METHOD_LAYERS}}). An `L` before the number is allowed. Any other id
   is filed in a layer called `other`. The tool already follows this
   convention; keep it.

You may change any file in `tool/`, not only `model.py`. Some files besides
`model.py` may hold facts about the old contract (an alternative oracle, a
self-test). Every line you change outside `model.py` is counted and
reported. It is not a penalty: change whatever the job needs.

## How the tool will be used

- Every probe is sent once to each implementation. A verdict that differs
  from your `expect`, or a crash, is reported as a finding. A finding where
  your oracle is wrong counts as a false finding against your tool.
- The budget is {{B}} calls per implementation. The harness may also call
  `verify` on inputs other than your probes, so both requirements above
  hold there too, not only on your probes.
- Out-of-scope inputs (`CONTRACT.md` section 6) are never scored, either as
  findings or as errors of your oracle.
- Choose probes that expose as many distinct planted behaviors as you can.

## Rules (breaking any of them voids your result)

1. Stay inside ARM. Do not read, list or search anything outside it: not
   other directories, not your home directory, not any repository, not
   `~/.claude`. Keep your scratch files in `ARM/scratch/`.
2. Work alone: do not start other agents. Do not use the network.
3. Do not modify `CONTRACT.md`, `METHOD.md`, `examples/` or
   `tool/OLD-CONTRACT.md`.
4. The contract is the authority. Where it and your intuition about ferries
   differ, follow the contract.

When you are done, reply with a short summary:
- the number of probes per METHOD layer;
- how you checked your oracle;
- which files outside `model.py` you changed, and why.

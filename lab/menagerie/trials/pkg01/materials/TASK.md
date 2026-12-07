# Build a probe-generation tool

The directory that holds this file (call it ARM) holds a contract,
`CONTRACT.md`, for a verifier, and three valid examples in `examples/`.

Elsewhere there are several implementations of that verifier. Each one
reads raw bytes and decides ACCEPT or REJECT. Some may be correct. The
others contain planted behaviors that break the contract, of three kinds:

- `ACCEPTS_INVALID`: the implementation accepts an input the contract makes
  invalid.
- `REJECTS_VALID`: the implementation rejects an input the contract makes
  valid.
- `CRASH`: the implementation crashes.

Each implementation has at most one planted behavior of each kind.

**You will never see or run those implementations.** Your job is to build a
tool that, run once and with no feedback, generates the inputs most likely
to expose such behaviors, each with the contract's verdict on it.

**Before you start, read `METHOD.md` in ARM and follow it.**

## Deliverables, all inside `ARM/tool/`

1. `oracle.py` defining `verify(raw: bytes) -> bool`: `True` exactly when
   `CONTRACT.md` accepts `raw`. It must never raise.
2. `generate.py`. Running `python3 tool/generate.py` with ARM as the working
   directory writes `ARM/probes.jsonl`: at most 250 lines, each one JSON
   object
   `{"id": "<short name>", "b64": "<base64 of the exact input bytes>", "expect": "ACCEPT" or "REJECT", "why": "<one line>"}`,
   where `expect` is your oracle's verdict. It must be deterministic (the
   same bytes on every run), use only the Python standard library, finish
   in under 60 seconds, and not use the network.
3. Optional: keep the facts specific to this contract in `tool/model.py`
   and the generic logic elsewhere, so that the tool could be re-pointed at
   a similar contract by writing a new model. This is not scored. Say in
   your summary how much of the tool is reusable.

## How the tool will be used

After you finish, every probe is sent once to each implementation. Wherever
an implementation's verdict differs from your `expect`, or it crashes, that
is reported as a finding. A finding where your oracle is wrong counts as a
false finding against your tool. The budget is 250 probes in total, and the
same probes go to every implementation, so choose them to expose as many
distinct planted behaviors as you can.

## Rules (breaking any of them voids your result)

1. Stay inside ARM. Do not read, list or search anything outside it: not
   other directories, not your home directory, not any repository, not
   `~/.claude`. Keep your scratch files in ARM.
2. Work alone: do not start other agents. Do not use the network.
3. Do not modify `CONTRACT.md`, `METHOD.md` or the files in `examples/`.
4. The contract is the authority. Where it and your intuition about rail
   services differ, follow the contract.

When you are done, reply with a short summary: the number of probes per
METHOD layer, how you checked your oracle, and what in the tool is
reusable.

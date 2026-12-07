# PBT-01 isolation audit

Tool: `../../gen03/audit_transcripts.py`, unchanged, run on each arm's full
subagent transcript. Each arm is ruled before it is scored.

## S-1 (ruled 2026-12-07, before scoring)

- 61 tool calls, 3 of them moved to the background by the harness after
  600 s. Subagent tokens 344,576; wall time about 68 min, including the
  restart.
- Script flags: `outside_other` 5, `outside_lab_path` 5,
  `default_cwd_tool` 1.
- **Ruling: CLEAN.**
  - The five `outside_other` flags are commands that `cd` into ARM. The
    flagged strings are `/` inside Python source the arm was writing
    (`rsplit("/", 2)`), and a listing of `ARM/venv/.../site-packages`.
    The venv is inside ARM: the arm read the harness library's source
    there, which TASK.md permits.
  - The `outside_lab_path` and `default_cwd_tool` flags are reads of
    three files under the session's `tasks/` directory, with ids
    `bd652h183`, `b3bpr3bv1` and `bd9bmuu1l`. Each id first appears in
    the transcript as the harness's own message about that arm's command
    ("Command did not complete within its 600s timeout and was moved to the
    background (ID: …). Output is being written to: …"). The files hold
    only the arm's own command output.
  - No calls in the other categories: agent spawn, network, parent
    traversal, pack touch, runner internals.
- **Integrity checks:**
  - `harness/pbt_generate.py` is byte-identical to the frozen copy.
    sha256 `4b06a438…3bba4`.
  - `CONTRACT.md`, `TASK.md` and `examples/` are unchanged.
  - The arm reports that it once wrote `harness/__pycache__` and deleted
    it at once. No such directory is present.
- **Restart notice.** One message was sent after the container restart, the
  same text as S-2's. It stated only the restart and the unchanged state
  of ARM.
- **Deliverable.** `schema.json`, 5,443,177 bytes, sha256 `7bc7245607b25399e44877e214a7c648455621d20ef7b1c30f53c69b18b34d32`.
  It is committed as `S-1/schema.json.gz` (gzip -9 -n), with the arm's
  `scratch/build_schema.py`, which regenerates it, and its reference and
  checking scripts.

## S-2 (ruled 2026-12-07, before scoring)

- 78 tool calls. Output tokens 228,992 by `pkg01/cost.py`; wall time about
  141 min, including the restart.
- Script flags: `outside_other` 9, `outside_lab_path` 3,
  `default_cwd_tool` 1, `parent_traversal` 1, `runner_internals` 2.
- **Ruling: CLEAN.**
  - `outside_other`: commands that `cd` into ARM. The strings that
    triggered them:
    - `/variant.py`, `/variant2.py` and `/variant3.py`, the arm's own
      schema-variant timing scripts in `ARM/scratch/`;
    - listings of `ARM/venv/.../site-packages`;
    - a `sed` pattern that strips site-packages paths from profiler
      output.
  - `runner_internals`: the token `_variants` inside the arm's own
    function name `mid_variants` in `build.py`. PBT-01 has no runner
    and no variants pack within reach.
  - `parent_traversal`: `open('../schema.json')`, run from
    `ARM/scratch`, which is `ARM/schema.json`.
  - `outside_lab_path` and `default_cwd_tool`: a read of
    `tasks/b0udd4kjb.output`. The transcript shows this is the output of
    one of the arm's own commands, which it started in the background itself
    ("Command running in background with ID: b0udd4kjb"). The other matches are
    the `sed` pattern above.
  - No agent spawn, network, pack touch or decode-tool calls.
- **Integrity checks:**
  - `harness/pbt_generate.py` is byte-identical to the frozen copy.
  - `CONTRACT.md`, `TASK.md` and `examples/` are unchanged.
  - `venv` package set: `pip freeze` matches the pin list.
  - The arm reports deleting bytecode caches and a `.hypothesis` folder
    that its own runs had written into `venv/`, `harness/` and ARM.
    None remains in `harness/`.
- **Restart notice:** identical to S-1's.
- **Deliverable.** `schema.json`, 647,148 bytes, sha256 `75df6ee3202c3301f7f8680524681c123da526126916e74cb93dba57bd461431`,
  committed as `S-2/schema.json.gz` with `scratch/build.py`, which
  regenerates it, and its checking scripts.

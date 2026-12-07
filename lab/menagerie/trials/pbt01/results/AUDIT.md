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

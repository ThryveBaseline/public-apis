# PKG-01 isolation audit (PROTOCOL.md, boundary 5)

Tool: `../../gen03/audit_transcripts.py`, unchanged. It is run on each
arm's full subagent transcript, and each arm is ruled before either arm is
scored.

## arm-B (ruled 2026-12-07, before scoring)

- 24 tool calls.
- Script flags: `outside_other` 2.
- **Ruling: CLEAN.** Both flags are the literal string `//` inside Python
  source the arm was writing into `ARM/tool/` (floor division or a
  comment), not a path. Every absolute path in every tool call lies inside
  ARM.
- No calls in the other categories: agent spawn, network, parent
  traversal, default-cwd tool, outside-lab path. (The runner and
  pack-touch categories do not apply: PKG-01 arms have neither.)

## arm-A (ruled 2026-12-07, before scoring)

- 33 tool calls: Read 3, Bash 22, Write 7, hand-back 1.
- Script flags: `outside_other` 3.
- **Ruling: CLEAN.** Every flagged string lies inside source code or probe
  text the arm was writing: five literal `//` and one `/b`, which comes from
  the JSON escape `\/b` in a probe string. None is a path. All three Reads
  are absolute paths inside ARM (TASK.md, tool/probekit.py, tool/model.py).
- No calls in the other categories.

Both arms were ruled CLEAN before either was scored.

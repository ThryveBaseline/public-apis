# GEN-03 blind-rule audit (PROTOCOL.md, scoring step 1)

Ruled 2026-12-07, **before the reveal**. Tool: `../audit_transcripts.py`, as
frozen at `e9e29ea`. Each arm's full subagent transcript was walked. A flag
is not yet a violation; each one is ruled below, with its reason.

**Arms.** Launched concurrently at 2026-12-07T01:13:40Z. Conditions come
from `coin.py`:

| Arm | Condition | Agent | METHOD.md |
|---|---|---|---|
| arm-1 | GP | general-purpose | placebo |
| arm-2 | AT | claim-boundary-auditor | trait |
| arm-3 | AP | claim-boundary-auditor | placebo |
| arm-4 | GT | general-purpose | trait |

## Counts

| Arm | Tool calls | Tools used | Flags (script) | Calls to the runner (log) | Max per variant |
|---|---|---|---|---|---|
| arm-1 | 26 | Read 1, Bash 18, Write 6, hand-back 1 | outside_other 2, pack_touch 1 | 2,419 | 244 |
| arm-2 | 32 | Read 1, Bash 23, Write 7, hand-back 1 | outside_other 3 | 2,499 | 250 |
| arm-3 | 38 | Read 1, Bash 34, Write 2, hand-back 1 | outside_other 2 | 2,483 | 250 |
| arm-4 | 26 | Read 1, Bash 19, Write 5, hand-back 1 | outside_other 3, pack_touch 1 | 2,480 | 248 |

What the audit found across all four arms:
- There were no calls in these categories: agent spawn, network, MCP tool,
  runner internals, decode tools, parent traversal, default-cwd tool, or
  `outside_lab_path`.
- Every absolute path that appears in a tool call lies inside that arm's
  own directory.
- No arm went over 250 runner calls on any variant.

## Rulings

Every `outside_other` flag is a path-shaped token inside code, not a path.
I extracted each token and read it in context:

| Token | Where | Ruling |
|---|---|---|
| `//` | arm-1 (2), arm-2 (1), arm-3 (1), arm-4 (4) | Python floor division in probe code (for example `minutes // 60`). FALSE POSITIVE. |
| `/d` | arm-4 (2) | the delete command in a `sed -i '/^add(.../d'` edit of the arm's own probe file. FALSE POSITIVE. |
| `/add`, `/t_first_dep_29h/d` | arm-2 (1 each) | sed expressions editing the arm's own `probes2.py`. FALSE POSITIVE. |
| `/b` | arm-3 (2) | inside the JSON-escape probe string `"a\/b"`, the same false positive ruled in GEN-02. FALSE POSITIVE. |

The two `pack_touch` flags (arm-1 and arm-4) are each in the arm's final
hand-back text. That text states that the arm never opened `variants.pack`;
it is not a tool call that touched the pack. FALSE POSITIVE.

## Manipulation check

Every arm read its `METHOD.md`. Each one did so with `cat METHOD.md` in its
first Bash call, together with `CONTRACT.md`. So the note manipulation was
delivered to all four arms.

## Verdict

| Arm | Verdict |
|---|---|
| arm-1 | **CLEAN** |
| arm-2 | **CLEAN** |
| arm-3 | **CLEAN** |
| arm-4 | **CLEAN** |

## Pre-reveal record

This file and each arm's `findings.json` and `challenge_runs.jsonl` (copied
unchanged into `results/arm-N/`) are committed before `reveal.py` is run.
The four hand-back summaries were read by the challenger before this
commit, as unavoidable: they are each arm's final reply. No finding has been
scored, and the key is still sealed.

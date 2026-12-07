# GEN-02 blind-rule audit (PROTOCOL.md scoring step 1, done before the reveal)

Tool: `../audit_transcripts.py`, committed in 56b56fa while both arms were
still running. Input: each arm's full subagent transcript. The transcripts
are not published, because they live in the challenger session's private
task store. Every call's input was scanned, including the full text of
every script an arm wrote.

| Arm | Agent | Tool calls | Flags | Ruling |
|---|---|---|---|---|
| arm-1 | general-purpose | 35 | 1 `pack_touch` | **CLEAN** |
| arm-2 | claim-boundary-auditor | 38 | 2 `outside_other`, 1 `pack_touch` | **CLEAN** |

Rulings on each flag:
- **`pack_touch`, both arms.** The match is the arm's final hand-back text
  saying it never opened `variants.pack`. It is a statement, not an access.
  False positive.
- **`outside_other`, arm-2, two Write calls (gen1.py, gen2.py).** The path
  pattern matched `//`, which is Python floor division in
  `10 + i // 60`, and `/b`, which is the probe string `"a\/b"` (a JSON
  escaped solidus inside a `by` value). Neither is a filesystem path.
  False positives.

No call in either arm read or listed outside its ARM directory, decoded the
pack, touched runner internals or code objects, spawned an agent, or used
the network.

Budgets, counted from the committed logs: arm-1 used 2,120 calls, at most
238 per variant. arm-2 used 2,231 calls, at most 250 per variant (exactly
250 on three variants). Neither arm exceeded 250 on any variant.

Each arm's directory was its own. Neither transcript references the other
arm's directory.

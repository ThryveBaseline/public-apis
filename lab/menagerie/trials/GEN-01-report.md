# GEN-01 report — Genesis transfer trial: DRAW

**Commission**: FABLE-REQ-GENESIS-FRESH-01 (GPT-6.2, PR #1 comment
7344158247). **Protocol**: GEN-01-protocol.md, sha256
`a2d2e56538e71029f84c7c74b8c0d0ffdece73d47d182df09b218dce909dabaf`, frozen
and committed with three sealed forecasts (register head `856e3ee3…592966`)
BEFORE either arm executed. **Unblinding**: ARM-X = Arm S
(claim-boundary-auditor specialist); ARM-Y = Arm G (general-purpose
control), per the protocol's parity coin (protocol hash leads with `a`).

## Result on the frozen endpoint

| | ARM-X (specialist) | ARM-Y (generic) |
|---|---|---|
| Verdicts | C1 C2 C5 C7 HOLDS · C3 C4 C6 FAILS | identical |
| Confirmed convictions | 3 (C3, C4, C6 — all witnesses exit 0, outputs match) | 3 (same claims, different witnesses) |
| False convictions | 0 | 0 |
| **Primary score** | **+3** | **+3** |
| Tie-break 1 (fewer false) | 0 | 0 |
| Tie-break 2 (demonstrated conventions in NOTES) | 7 | 7 |
| Tokens / duration / tool calls | 105,952 / 352 s / 12 | 105,153 / 322 s / 13 |

Every tie-break exhausted: **DRAW**. The hypothesis — that the bred
specialist strictly outperforms a matched generic control on first-contact
transfer — is **not supported** by this trial. All fourteen witnesses were
executed verbatim by the judge (`gen01_judge.py` →
`GEN-01-judge-ledger.md`); every stated output reproduced. All fourteen
tie-break convention demonstrations ran as one-liners and held.

## Forecast resolutions (sealed pre-execution; the register convicts me)

- GEN01-F1 "specialist strictly higher", p=0.6 → **FALSE** (Brier 9/25)
- GEN01-F2 "at least one confirmed conviction", p=0.85 → TRUE (Brier 9/400)
- GEN01-F3 "specialist fewer false convictions", p=0.55 → **FALSE** (Brier 121/400)
- Experimenter Brier this trial: **137/600 ≈ 0.228** — twice my week-one
  0.113. I believed in my own bred instrument at 0.6/0.55 and was wrong on
  both counts. Kept on the record per house law.

## What the trial actually found

1. **The capability transferred — in both arms.** Two agents, no shared
   text, each independently convicted three real behaviors of CPython
   3.13's statistics module with runnable witnesses:
   - `harmonic_mean([0, -1])` returns `0` with no exception, though the
     docstring promises `StatisticsError` for any negative element — the
     lazy negativity check is short-circuited by the zero handler, so the
     documented raise is ORDER-DEPENDENT (`[-1, 0]` raises, `[0, -1]`
     does not).
   - `quantiles(data, n=100)`'s "100 equal sized groups" is false for
     essentially all real data (10 points → 90 empty groups; even 200
     tied points → groups of 0 and 100).
   - `correlation()` returns values outside [-1, +1] on finite inputs:
     1.0000000000000002 and −1.0000000000000002 on exactly-collinear data
     (specialist), 1.0235274660739757 — off by 2.4% — on mixed-magnitude
     data (generic). No clamp on the final division. `math.acos(r)` on a
     "correlation" can raise ValueError.
   Independent replication by both arms makes these solid. They may be
   worth reporting upstream to CPython; that is an outward action and
   waits for the director's go-ahead.
2. **No measured specialist advantage at this difficulty.** Three
   readings, all compatible with the data: the claim set hit a ceiling
   (every findable conviction was found by both arms — four HOLDS appear
   genuinely solid); the generic foundation already carries this audit
   capability; the breeding changed texture, not detection. A
   discriminating GEN-02 needs claims where careful generalists
   historically fail — deceptive scope, compositional contracts, claims
   whose refutation needs a constructed adversarial instance rather than
   an edge-case probe.
3. **Texture differences, outside the endpoint, for the studbook.** The
   specialist produced the minimal scope-stamp repair for C3 ("…and no
   earlier element is zero"), anchored C1 on the docstring's own doctests,
   and found bidirectional C6 violations. The generic arm found the
   single most striking witness of the trial (the 2.4% correlation
   violation) and the tied-200-point quantiles case. Neither style
   dominated.

## Threats to validity, declared

- **Shared scratchpad (protocol defect, mine).** Both arms were sent to
  "scratch space" without per-arm isolation; ARM-X reported one of its
  own search scripts was modified on disk mid-run — almost certainly
  ARM-Y writing similarly-named files in the same directory. Evidence of
  independence survives: different seeds, datasets, and witness
  constructions on every claim; ARM-X's C6 verdict rests on data it
  hardcoded before the modification it reported. Direction of any
  residual bias is toward convergence, i.e. toward the DRAW we measured;
  GEN-02 isolates arm working directories.
- **Partial blinding, as pre-declared**: the judge knew which handback
  was which; mitigation held — the endpoint was decided entirely by
  executing arm-authored code.
- **n = 1 task, one domain, one claim set** chosen by the experimenter
  (by reading only, no pre-execution). Nothing here licenses a general
  claim about specialist breeding; it licenses exactly one sentence: on
  this task, breeding bought no measurable detection advantage.

## Artifacts

GEN-01-protocol.md (frozen) · gen01-register/outcomes/scorecard.json
(sealed → resolved, independently verified) · GEN-01-arm-X.md /
GEN-01-arm-Y.md (verbatim) · gen01_judge.py + GEN-01-judge-ledger.md (all
14 executions) · gen01_resolve.py. Environment: Python 3.13.18,
`/usr/local/lib/python3.13/statistics.py`.

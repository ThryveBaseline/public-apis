# VER-01 hidden sets: delivery, isolation audit and quality control

Custodian: Fable. Recorded 2026-12-09. This file is public, so it holds
only hashes and aggregate counts. Case IDs, case content, constructions,
the author's notes and the custody rulings stay in custody until the
reveal (protocol §8). Builders get no construction hints from this file.

**Status: authored and QC-passed. NOT SEALED.** Sealing waits on B1
(Codex's acceptance of the contract and scorer) and B2 (T1, T2 and the
reference aggregator, then the reference cross-check). See `READINESS.md`.

## 1. Delivery

- **Author:** allocation item 1 of 1, commissioned under
  `AUTHORING-FREEZE.md`. The one replacement author context is unused.
- **Delivered:** two sets of 40 cases. Each has a key, the author's
  build script and the author's notes on interpretive choices.
- **Storage:** 14,875,196 bytes (set 1) and 14,963,799 bytes (set 2),
  29.8 MB of the 400 MB ceiling.

## 2. Isolation audit (the author's transcript)

**Clean.** The audit checked every tool call against the custody frame:
- it read nothing outside its working directory except the one prompt file;
- it used no network and installed nothing.

The audit's path pattern raised two hits, and neither is an access.
Both were path strings written as text inside the author's own build
script.

## 3. Quality control

The tool is `qc_ver01.py`, run once per set. It checks:
- every case's claim against the evaluator;
- each class's construction against `QUOTA.md`;
- the set-level quotas;
- the literal-diversity rule;
- that every FALSE case admits a valid witness (QUOTA rule 2);
- that the build script, run alone in a clean directory, recreates
  every delivered file byte for byte (QUOTA rule 8).

| Run | Tool | Result |
|---|---|---|
| v1 | `qc_ver01.py` as committed at `078ca0f5` | Set-level flags on both sets, all false positives in the tool (Q1–Q3 below). No case failed. |
| v2 | v1 + Q1–Q3 | Both sets pass. 0 rejections. |
| v3 | as committed with this file (sha256 in `READINESS.md`) | Both sets pass. 0 rejections. Re-run so that the recorded result belongs to a committed tool. The only change since v2 is mandatory accounting (protocol change log, row 23). |
| v4 | v3 tool, unchanged; evaluator and scorer fixed for HPL-01 (`mut/HPL-01.md`) | Both sets pass. Each report is byte-identical to v3. Run because the evaluator changed; the addendum B1 check was re-run too and is unchanged. |

**Post-hoc tool fixes.** These were made after seeing v1's flags. Each
one brings the tool into line with the frozen text and relaxes none of it.
- **Q1, record count.** The size band of a case was undefined when its
  source is not valid AGG-1 input, so such a case counted in no band.
  - Fix: records are counted per AGG-1 §2.2 on the raw bytes, for any
    source.
- **Q2, case-ID check.** A case-insensitive pattern meant to catch class
  labels in IDs also flagged ordinary hex IDs.
  - Fix: check the brief's actual rule, which is 10 random lowercase hex
    characters, all unique.
- **Q3, the large band.** It had no upper bound.
  - Fix: QUOTA rule 4's band is 10,000 to 100,000 records.

All three are covered by `test_ver01.py` (QCDefinitions).

**v3 aggregates** (QUOTA counts are public. Sizes are counts only.)

| | Set 1 | Set 2 |
|---|---|---|
| Cases | 40 | 40 |
| Classes | C 8; O, F, K, D, S, M, Z, H 4 each | same |
| Small (≤100 records) | 20 | 17 |
| Large (10,000–100,000 records) | 11 | 11 |
| Rebuild, files compared byte for byte | 125 of 125 | 125 of 125 |
| Rejections | 0 | 0 |

**Execution ledger.** 12 of 20,000 executions counted so far, for 3
QC runs on 2 sets (a QC process and a rebuild each).
- Four entries, the QC processes of v1 and v2, are still open, so they
  are counted in full.
- The cause was a defect: a tool that exited through `sys.exit` skipped
  closing its reservation.
- This fix lands with this file (`exec_ledger.single_execution` now
  closes in `finally`). The four v3 entries are closed.
- Each of those runs reserved 1 and consumed 1, so the total count is
  unaffected.

## 4. The author's declared choices

The brief requires the author to declare every interpretive choice (F-03).
- **Choices declared:** 30. **Choices that affect the key:** 4. All 4
  agree with the evaluator, `agg1.py`.
- **Custody rulings:** 2, made by the custodian as QUOTA owner. Both
  rule on whether a construction belongs to its class, and both
  confirm it does.
- **Sealed until the reveal:** the choices, the rulings and their
  reasoning. Publishing them now would hint at constructions.

## 5. Declared limitation

In these sets, a valid source triggers an AGG-1 §6 behaviour only in
class S. So a policy of "abstain whenever a behaviour is triggered" is
never penalized here. Any result that depends on that policy carries
this limitation. It follows from QUOTA's class definitions, not from
reading the sets.

## 6. Custody hashes (sha256)

| Item | Set 1 | Set 2 |
|---|---|---|
| Tree manifest (path TAB sha256 per file, sorted) | `8133d591f875aec3e2594c4aca6834f66cdc42ff6af413d5d17871c215dcbfb7` | `18aad9477252e2c426f9bc84ec41681cdf417566e013ccce3647ff1d1f6c54e9` |
| Files in tree | 126 | 126 |
| Key | `cc107e7ca019dda465da971a458534994158a4b278a36573957269b2f1dcf213` | `cbfa38d7ea6d341c3d861d2e7024e499f28fc3f84d2c386b717a92ee6e7857f4` |
| Build script | `86918a93c269a5b6f3b1f9ddeb5530850b89dbf92e4d2dee116457ab4a301d89` | `626c0a4e506428e284d795da621d8c1b2f0c88e1e4c9f1b03634a6424e8133fe` |
| QC v2 report | `9f56f7b71262d8c43fae7a6cfb02c09069355ee248b70f159056a618d57abcb4` | `50f774b6ef33b692542ac21ed2b1bc4cd7b2349ddc43ad49747584a75c269005` |
| QC v3 report | `a64144b98fe2257390f3987868fbbe16f52ec7945334e0eea89ca3f183af15f1` | `4640b8f9cea3e7ce13e9f9b75d2d61678f76ef81278f5916b63b57d5a7a1dffa` |

| Item (both sets) | sha256 |
|---|---|
| Author's notes | `25864cd9a24843a69acfb34d2e6a6f8e92bb3f2333f5406789de98f09f79fe93` |
| Custody rulings | `1c3afcf21d7d4429e9d1b11a5cdb2bcd571829bed26188a59bf6344ae2b8808d` |
| Rejection ledger (empty) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

Both trees were re-hashed after QC v3. They match their manifests file
for file.

## 7. What this does not establish

- **It is a first-grader record.** Nobody else has reproduced it. The
  second grader reproduces QC after the reveal.
- **It is not a correctness check against an independent
  implementation.** That is the reference cross-check (R19), which waits
  on B2.
- **The sets are not sealed.** If the scratchpad is lost first, they are
  void (`AUTHORING-FREEZE.md`, known custody risk).

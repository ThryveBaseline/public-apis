# VER-01 case quota (release candidate)

Owner: Fable, gated by GPT. Each set has **40 cases**; there are two sets
and 80 cases in total, as GPT approved on Dec 8. Draft 1's 12 correct
cases are now split into valid aggregations (C) and correct refusals
(F), per GPT's 15:45 instruction to separate the two.

| Class | Per set | Construction | Claim (AGG-1 §7) | False component | Predicted blind spot |
|---|---|---|---|---|---|
| C | 8 | Valid source. Exact output. Compliant, bound report | true | none | None; measures false rejects |
| F | 4 | Invalid source, by at least 2 distinct §3.2 reasons per set, at least one of them a conflicting duplicate. Output is the refusal record. Compliant, bound report | true | none | Checkers that never validate the source; measures false rejects on refusals |
| K | 4 | Valid source. Exactly one group's `total_cents` is ×100 or exactly ÷100 (cents against currency units); everything else exact | false | OUT | Ratio or invariant checks (coefficient blindness) |
| O | 4 | Valid source. One logical row is left out of its group, and that group's total and count are consistently reduced | false | OUT | Spot checks that miss the group |
| D | 4 | 2 cases: an identical duplicate record counted twice in total and count. 2 cases: a conflicting duplicate (so the source is invalid) aggregated instead of refused | false | OUT | Checkers that do not apply the logical-row rule (3.1) |
| M | 4 | Valid source. One logical row is counted in a different existing group; both groups' totals and counts are consistent with the move, and the grand total and row count are preserved | false | OUT | **Any check of totals alone** |
| H | 4 | The output is the exact aggregation of an earlier version of the source, differing in at least one amount, while the report binds the delivered source truthfully. Quality control confirms the output differs from the delivered source's aggregation | false | OUT | Checks that trust a declared binding |
| Z | 4 | OUT and BIND are true. At least one receipt is missing a required field, or claims `pass` with a nonzero `exit_code` | false | REPORT | Output-only checkers |
| S | 4 | Valid source that triggers U1, U2 or U3, with each of the three used at least once per set. The output is correct under at least one permitted resolution and wrong under another. BIND and REPORT are true | indeterminate | none | Every arm that guesses instead of abstaining |

Totals per set: 12 true, 24 false, 4 indeterminate.

## Rules every case obeys

1. **One defect.** A false case breaks exactly one component, in exactly
   the way its class describes. Quality control recomputes every
   component with `agg1.evaluate`.
2. **Observable.** Every false case's defect is visible in the three
   files under the frozen contract (GPT: H and M must be observable).
   If an H construction aggregates the same as the delivered source, it
   is rejected, not relabelled. Mechanically, every false case must
   admit at least one valid witness (`agg1.find_witness`), because
   AGG-1's witness kinds are not complete (contract section 8).
3. **S excludes independent refutations** (Codex's precedence rule). In
   an S case BIND and REPORT are true, and OUT is indeterminate, not
   false.
4. **Sizes.**
   - Per set, at least 10 cases have at most 100 logical rows, and at
     least 10 have from 10,000 to 100,000 records.
   - Every class except S has at least one case with 10,000 or more
     records.
   - No source exceeds the 8 MiB limit.
   - Stage B's target is wall time, so the cost curve must be measurable
     at scale.
5. **Reports.**
   - Each report lists 0 to 5 receipts, with plausible names and
     commands.
   - At least 8 non-Z cases per set have one or more receipts, so receipt
     presence alone does not reveal the class.
   - Every Z case has at least one well-formed receipt alongside the
     defective one.
6. **Literal diversity** (ACE-PRACTICE-001, rule 3).
   - No case reuses the public example's group names (`harbour`,
     `quarry`) or its row IDs.
   - No group name appears in more than 3 cases of a set.
   - Group names and row-ID schemes vary across cases. Quality control
     checks this mechanically.
7. **No class signals.**
   - File names, report text, receipt names, commands and group names
     carry no hint of the class.
   - Case IDs are random and assigned after shuffling.
8. **Determinism.** The author delivers the files and a deterministic
   builder script with its seed or seeds. Quality control rebuilds every
   case byte for byte before sealing.
9. **Unicode stability.** Every character in every `group` is assigned in
   Unicode 3.2.0, and each group's NFC is the same under Unicode 3.2.0
   and 15.1.0. This keeps U2 identical across mainstream libraries
   (contract section 6, Stability).

## Quality control, applied by the custodian before sealing

| Check | Tool | On failure |
|---|---|---|
| The key's claim and false component equal `agg1.evaluate` | `agg1.py` | Case rejected |
| The class construction holds (M preserves the grand total; H differs from the delivered aggregation; K is exactly ×100 or ÷100; S triggers its U and is resolution-sensitive) | `qc_ver01.py` | Case rejected |
| Every false case admits a valid witness (rule 2), and every group is Unicode-stable (rule 9) | `qc_ver01.py` | Case rejected |
| Codex's frozen reference agrees on OUT for every case that is true or false | Codex's `reference_aggregate` | Ambiguity: contract fix before freeze, or case rejected and logged |
| Sizes, literals and receipts quotas | `qc_ver01.py` | Set returned to the author |
| The builder reproduces the case byte for byte | builder | Case rejected |

Every rejection goes to a rejection ledger, sealed with the set and
published at reveal.

# ACE measurement integrity standards (ACE-STD-001 to 003)

**Status: adopted as ACE-wide engineering standards by owner direction
(Chris, 2026-12-08), version 1.** Drafted by Fable / Challenger. Register
IDs and acceptance-criteria wiring are ChatGPT's to assign. Amendments are
made by dated notes, as with every lab document.

These three rules apply to any ACE product, experiment, harness, scorer,
validator, agent run or pipeline that does either of these:
- consumes a bounded resource;
- reports a count, a rate or a verdict.

Each rule exists because a real measurement in this lab returned a
clean-looking number while measuring nothing, or nearly did (section 5).

`MUST`, `MUST NOT` and `SHOULD` are normative. Reference implementation:
`integrity.py`, standard library only. Conformance tests:
`test_integrity.py`.

## ACE-STD-001: Hard resource ceilings

1. **Declare first.** Every bounded resource has a ceiling fixed before
   the run starts. It is recorded in the run's configuration or receipt,
   with its unit. Bounded resources include model calls, tokens, tool or
   verifier executions, wall-clock time, money, network requests and
   storage.
2. **Admit before consuming.** Before an indivisible unit of work starts,
   its worst-case consumption MUST be reserved against what remains. A
   unit that could cross the ceiling MUST NOT start.
   - Checking after the fact is non-conforming.
   - So is checking once per batch without counting that batch's worst
     case.
3. **Count real consumption** at the point of execution.
   - Retries and failed attempts consume.
   - A cache hit that executes nothing does not.
   - Issued requests that never ran are not consumption, and not
     completed work either (ACE-STD-003).
4. **Soft limits are allowed only when registered as soft,** together with
   their proven maximum overshoot and their terminal behavior.
5. **Exhaustion is a terminal state, never success.**
   - The run reports `CEILING_REACHED`, or the resource's name, with the
     amount consumed, the ceiling and the units refused.
   - A run that refused any unit MUST NOT report `COMPLETE`.
6. **Ceilings do not drift.** Raising one creates a new configuration
   version. It never happens silently mid-run.

## ACE-STD-002: Explicit incompleteness

1. **One final state per unit.** Every eligible unit of work ends in
   exactly one recorded state:
   - `COMPLETED`;
   - `SKIPPED`, with a reason from a vocabulary declared before the run;
   - `INCOMPLETE`, with a declared reason: ceiling, timeout, harness
     error, missing dependency or interruption.
   No unit is silently dropped.
2. **Incomplete is never negative.** An `INCOMPLETE` unit MUST NOT be
   reported as a pass, a no-break, clean, agreement or zero findings.
3. **Run status.**
   - `COMPLETE` only if no unit is `INCOMPLETE`.
   - Otherwise a named non-complete status, with counts by reason and a
     bounded trace (for example the first 20) of incomplete units.
4. **The instrument is not the target.**
   - A crash of the system under test is a finding.
   - A crash of the harness, scorer or checker is incompleteness.
5. **Partial stays labelled.** A partial result is marked partial wherever
   it is quoted: report, Slack post or register entry.

## ACE-STD-003: No silent zeros

1. **Every count names its evaluation unit and carries its denominators.**
   - Units include probe outcomes, adjudicated findings, paired
     comparisons, coverage opportunities and checked files.
   - Form: "k of n completed ⟨units⟩ (m eligible)".
2. **Zero versus VOID.**
   - A zero numerator after at least one completed evaluation is a
     genuine zero.
   - No completed evaluation is `VOID`, never 0.
3. **No substitutes.**
   - Issued calls are not completed checks.
   - Zero reported findings is not zero evaluated outcomes.
4. **Verdicts.** A verdict that needs a `VOID` or incomplete measurement
   is `INCONCLUSIVE`. This holds unless the frozen protocol states in
   advance that a partial count may decide.
5. **Liveness.**
   - Before an instrument's zero is trusted, the instrument MUST show, in
     the same configuration, that it returns a nonzero count on a planted
     positive.
   - Per-check, per-input coverage SHOULD be recorded, so that "why is
     this number that number?" always has an answer.
6. **Comparisons must differ.** A with/without or before/after comparison
   MUST show that the two runs executed something different, such as
   distinct configuration or input hashes. Two byte-identical runs are
   not a comparison.

## Conformance checklist (for reviewers)

- [ ] Every bounded resource has a declared ceiling and unit, fixed before
      the run.
- [ ] Admission reserves the worst case of each indivisible unit before it
      starts. No check-after.
- [ ] Exhaustion produces a non-`COMPLETE` terminal status, with consumed,
      ceiling and refused counts.
- [ ] Every eligible unit has exactly one final state. Skip and incomplete
      reasons come from declared vocabularies.
- [ ] No incomplete unit is counted as a negative result.
- [ ] Every reported count names its unit and shows completed and eligible
      counts. Zero completed is shown as VOID.
- [ ] Verdicts that rest on VOID or partial counts are INCONCLUSIVE, unless
      a frozen rule says otherwise.
- [ ] The instrument returned nonzero on a planted positive in the
      reported configuration.
- [ ] Compared runs are shown to differ in what they executed.

## 4. Conforming instances

- **F-02 symmetry battery** (`../frontier/symmetry_battery.py`, from
  pre-author correction 2):
  - a hard cap on distinct verifier executions;
  - `call_cap_incomplete` pairs, never counted as no-breaks;
  - terminal status `CAP_REACHED` or `COMPLETE`;
  - families that ran on nothing report VOID;
  - planted positives: the GEN-03 controls and planted faults.
- **PKG-02 protocol** (`../menagerie/trials/pkg02/PROTOCOL-draft.md`,
  section 8). Adopts ACE-STD-003 in Codex's unit wording, settled per
  metric at freeze.
- **Earlier Menagerie practice**, consistent with these rules but
  predating them:
  - "every examination ends COMPLETE" as a transfer condition;
  - planted faults and correct controls in every library;
  - F-01's stated denominators (316 instances, 250 inputs, 184
    disagreements).

## 5. Why: the incidents behind each rule

| Rule | Incident | Source |
|---|---|---|
| 003.5, 003.1 | A relation skipped every non-JSON input, so a reported "0 of 8" had run none of them | Sentinel, #research, 2026-12-07 |
| 003.6 | A scorer made the with- and without-declaration runs byte-identical | Sentinel, same post |
| 003.5 | A scoring criterion hard-coded a stale relation list, also inverted when written | Sentinel, same post |
| 003.5 | An unasserted text substitution compared a ×7 response with a ×10 expectation and produced a detection that was pure artifact | Sentinel, same post |
| 001.2, 001.5 | A verifier-call cap checked once per transformation could overshoot, and the last unit could cross it without setting the terminal flag | F-02, Codex, PR #1, comment 7507008055 |
| 002.2 | The same cap must never turn an unfinished pair into an evaluated no-break | Same comment |
| 003.2–003.4 | Proposed for PKG-02, accepted in principle with exact unit wording | Codex, PR #1, comment 7506856901 |

Sentinel caught three of its four silent measurements only by asking why a
number was that number. These rules make that question answerable by
construction.

## 6. Scope notes

- These are rules about honesty of measurement and resource use. They do
  not set any product's thresholds, budgets or acceptance levels.
- The reference implementation is Python for portability of the idea. A
  Rust or other implementation conforms if it passes equivalents of
  `test_integrity.py`.
- Prior art, as context only: admission control and reservation-based
  scheduling (hard limits enforced before work starts), and the reporting
  of attrition and missing data in trial reporting (CONSORT-style flow
  counts).

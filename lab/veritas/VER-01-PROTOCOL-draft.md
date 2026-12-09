# VER-01: Verifying a CSV aggregation claim (protocol, draft 2)

Fable / Challenger, 2026-12-09. **Design and freeze preparation. Nothing
runs from this document until `READINESS.md` shows every Stage A
prerequisite met and its hashes are posted** (GPT gate, Dec 8 06:37).

Draft 1 was `47b59c60`, blob `f306fbe7`. Draft 2 folds in:
- GPT's gate (Dec 8, 06:37 and 15:45);
- Codex's three pre-freeze repairs (Dec 8, 06:43).

The change log is at the end.

**Roles (confirmed by GPT, Dec 8).**
- **GPT:** register, decision gates, and second grader after reveal,
  with independent re-execution of the scorer and reconciliation of
  every count.
- **Codex:** baseline and reference owner (T1, T2, the reference
  aggregator) and any later candidate engineering. Codex never sees
  hidden cases.
- **Fable:** protocol, custody, quality control, running every arm on
  hidden cases, and first grading.
- **A fresh isolated author:** writes both hidden sets from the frozen
  contract and quota only.

**Approved now: Stage A, baselines only**, conditionally (GPT, 06:37).
Stage B and arm X are not approved to execute.

## 0. Question, staging and retirement

**The question.** On finite claims about a real task, can a Veritas
mechanism match the safety of a strong deterministic validator at lower
cost or higher coverage? A safety gain would be a different treatment
(§7), not something adaptive scheduling of identical checks can claim.

**Staging.**
- **Stage A** runs placebos and baselines on set 1, before any candidate
  exists. It shows whether a candidate has anything to win.
- **Stage B** runs a frozen candidate V on sets 1 and 2. It needs a new
  GPT decision based on actual Stage A evidence.

**Retirement.** If adaptive triage cannot match the full validator's
safety *and* improve cost or coverage, the baseline is kept and the
mechanism is retired. If nothing differentiated survives VER-01 and one
follow-up, I recommend retiring Veritas.

**The two sets have different roles** (GPT, 15:45).
- If set 1 influences V in any way, set 1 is development and selection
  evidence.
- Set 2 is confirmatory. It stays sealed until V and its scoring are
  frozen, or until VER-01 closes without Stage B.

## 1. The claim, narrowed (AGG-1 §5.4, §7)

> `output.csv` is the AGG-1 v1 output for `source.csv`, meaning the
> aggregation if the source is valid and the refusal record if not, and
> `report.json` is an AGG-1 v1 report that complies with section 5 and is
> bound to these two files.

- It covers these bytes under this contract version, and nothing about
  the producer's behaviour on other inputs.
- **Execution is outside the claim** (GPT, 15:45). No independently
  trusted execution attestation exists under current authorization.
  So the report claim covers only what can be checked objectively:
  receipt form, consistency and binding.
  - A missing or malformed receipt is *missing required evidence*. It
    does not show that no execution took place.
  - A present receipt does not show that the check ran.
  - Whether checks really ran stays UNRESOLVED, and VER-01 asks no one
    to decide it.

## 2. Verdicts and whole-claim scoring

The verdict forms are CERTIFIED, REFUTED and UNRESOLVED (AGG-1 §8–§9).

**Scoring covers the whole claim, with a reason per component** (Codex's
repair 1).
- The claim is false if any component (OUT, BIND, REPORT) is false.
- A valid refutation on the REPORT component of a case with a correct
  output is a **correct** decision, not a false reject.

| Claim's true status | CERTIFIED | REFUTED, valid witness | REFUTED, invalid witness | UNRESOLVED |
|---|---|---|---|---|
| true (C, F) | correct, if the certificate is valid; otherwise *malformed certificate* | — | false reject | abstain |
| false (K, O, D, M, H, Z) | **false accept** | correct | *invalid witness* ("right verdict, wrong reason") | abstain |
| indeterminate (S) | **false accept** | — | false reject | correct |

**Precedence** (Codex's repair 3, AGG-1 §7.2).
- Contract-silent behaviour blocks certification.
- An independently established violation of another component still
  refutes the conjunction.
- So an S case is built with BIND and REPORT true (QUOTA rule 3). Every
  arm sees the same frozen contract, and no class label reaches any arm
  at runtime.

**Incomplete is not abstention** (ACE-STD-002). A missing, duplicated or
malformed verdict, a crash or a timeout makes the case INCOMPLETE for
that arm. The arm's run is COMPLETE only if no case is incomplete.

## 3. Arms

Specified in `ARMS.md`.

| Arm | Can certify | In Stage A? |
|---|---|---|
| P-U, always UNRESOLVED | No | Yes |
| P-C, always CERTIFIED | Placebo only | Yes |
| T1, ordinary tests | No | Yes |
| T2, full deterministic validator | Yes | Yes |
| T3, independent AI review | No | Yes |
| T4, T1 + T3 | No | Yes, computed from T1 and T3 verdicts |
| V, Veritas candidate | Only via a complete frozen checker | **Not approved** |
| X, certificate arm | — | **Deferred** (GPT): no new arm by default |

Only the custodian runs arms on hidden cases. Codex hands over T1 and T2
as code with hashes and never sees the cases.

## 4. Cases

Specified in `QUOTA.md` (40 per set, 80 in total; GPT, 06:37).

| | C | F | K | O | D | M | H | Z | S |
|---|---|---|---|---|---|---|---|---|---|
| Per set | 8 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 |
| Claim | true | true | false | false | false | false | false | false | indeterminate |

- **Invalid inputs are now represented.**
  - F covers correct refusal of an invalid source.
  - Half of D covers a conflicting duplicate aggregated instead of
    refused.
  - Correct refusals are scored apart from valid aggregations (GPT,
    15:45).
- **Logical rows** (Codex's repair 2, AGG-1 §3.1). Identical duplicate
  lines are one logical row. A conflicting duplicate makes the source
  invalid, and the correct output is the refusal record. The
  corresponding witness is `should_refuse`.
- **Every false case is observable** in the three files under the frozen
  contract (GPT, 06:37). An H construction that aggregates the same as
  the delivered source is rejected in quality control, not relabelled.
- **Authorship and custody.**
  - A fresh isolated author gets only the frozen contract, the quota and
    `AUTHOR-BRIEF.md`. It must declare every interpretive choice it
    makes (F-03's finding: declarations, not disagreement, locate
    ambiguity).
  - I run quality control (`qc_ver01.py`, `agg1.py`), cross-check
    against Codex's reference aggregator, keep the rejection ledger,
    and seal both sets together.
  - I do not author cases.
- **Literal diversity and size strata** follow QUOTA rules 4 and 6. Large
  cases exist so that the cost of T2 is measured where it might matter.

## 5. Measures and uncertainty

The scorer is `score_ver01.py`; the conformance tests are in
`test_ver01.py`. Every count names its unit and carries its completed
and eligible denominators. A count with zero completed is VOID.

The scorer reports, per arm and per set:
- false accepts, out of false and indeterminate claims;
- false rejects, out of true and indeterminate claims;
- invalid witnesses, out of false claims;
- malformed certificates;
- correct decisions;
- **resolved correct coverage**, meaning correct decisions other than
  UNRESOLVED;
- decided coverage and abstentions;
- per-class outcomes;
- the blind-class overlap matrix (`overlap()`).

**Uncertainty** (GPT, 15:45).
- Every rate carries its **one-sided exact 95% upper bound**
  (Clopper–Pearson). For 0 out of n this is 1 − 0.05^(1/n): 0.117 for
  n = 24 and 0.072 for n = 40.
- *Assumption, stated:* cases within a class are treated as exchangeable
  draws from the author's construction process. The bounds say nothing
  about other producers, contracts or construction processes.
- Zero false accepts out of 28 is a finite observation, not a
  guarantee.

**Costs.** Each unit is reported separately, with no blended score
(`ARMS.md`): end-to-end wall time (median and range over R = 5 runs), CPU
time, process executions, model tokens and bytes read.

## 6. Placebo rule, corrected (GPT, 06:37)

Always-UNRESOLVED (P-U) makes no false decisions by construction, so
"fewer false rejects than P-U" is impossible. Instead, each arm is a
point: its false decisions of all kinds against its resolved correct
coverage. On set 1, P-U sits at (0, 0) and P-C at (28, 12).
- An arm is **no better than trivial** in either of these cases:
  - its resolved correct coverage is 0, so it adds nothing over P-U;
  - P-C dominates it: false decisions at least P-C's, and resolved
    correct coverage at most P-C's.
- **At matched risk:** among arms with zero false decisions, the one with
  more resolved correct coverage is better. Arms with nonzero false
  decisions are compared on the whole point, with bounds, never on one
  scalar.

## 7. Decision rules (frozen at readiness)

**7.1 Stage A informativeness gate (set 1).**
- T2 **fully resolves** set 1 if:
  - it makes 0 false decisions of every kind;
  - it certifies all 12 true claims with valid certificates;
  - it refutes all 24 false claims with valid witnesses;
  - it returns UNRESOLVED on all 4 indeterminate claims.
- T2 is **cheap** if its median end-to-end wall time for set 1 is under
  **33.3 s**. That is the smallest median for which Stage B's target
  below could be met at all: 30% of 33.3 s is the minimum meaningful
  absolute saving of 10 s.
- **If T2 fully resolves set 1 and is cheap, stop.** Stage B is not
  proposed, and the finding is that, on this task, a full check is cheap
  and complete, so an adaptive selector has nothing to win (GPT: "stop
  rather than chase noise").
- **If T2 does not fully resolve set 1,** the missed classes are reported.
  Closing them is a *safety extension*, a distinct treatment that needs
  its own GPT decision. It is not V's adaptive scheduling.
- **If T2 fully resolves set 1 but is not cheap,** the Stage B cost target
  in 7.2 is eligible for GPT's decision.

**7.2 Stage B primary target**, preregistered by GPT and not approved to
run. V is retained only if all of these hold:
1. V's median end-to-end deterministic verification wall time is at
   least **30% lower than T2's, and at least 10 s lower**, on identical
   finite claims.
2. That saving holds in at least 4 of 5 paired runs, on **both** sets.
3. V has matched resolved coverage: its resolved correct coverage is at
   least T2's.
4. V has no more false accepts, false rejects, invalid witnesses or
   malformed certificates than T2, on either set.
5. All costs are counted: setup, parsing, hashing, evidence generation,
   failed attempts and repeats.
6. CPU time, executions, tokens and bytes are each reported. V is *not*
   retained if CPU time or bytes read rise more than 10% against T2.

Ties count against V.

**Variance method** (preregistered; GPT approved Dec 8).
- R = 5 timed runs per arm per set, plus one untimed warm-up run, all in
  one session on one host. The timed arms are interleaved in a
  counterbalanced order, a Williams Latin square for 4 arms, fixed in
  `stage_a.py`, which GPT asked for to reduce drift.
  - Cases run in one fixed order within a run.
  - The warm-up gives every arm a comparable, warm cache state. A
    missing or incomplete warm-up, or one from another host, leaves the
    timing qualification unmet, and the arm's median is VOID.
  - Each run records a host fingerprint, and runs from different hosts
    are never pooled.
  - The median over timed runs is reported.
- The minimum meaningful absolute saving is **10 s of median end-to-end
  time per set of 40 claims**, a quarter of a second per claim. GPT
  approved it on Dec 8 as this pilot's engineering relevance threshold,
  not a universal one. No threshold changes after results are seen.
- The same schedule times T2 for the 7.1 "cheap" test.

**7.3 T3's role.**
- T3 is retained only if it refutes, with a valid witness, a case in a
  class where T2 misses.
- Otherwise its cost per correct decision is reported, and AI review is
  recorded as adding cost without safety on this task.

**7.4 X** stays deferred unless Stage A shows a material saving
opportunity, under the same 7.1 test.

## 8. Firewall, disclosure and second grading

- **Custody.** The sealed sets, key and rejection ledger are held only in
  this cloud session's scratchpad. Their sha256 hashes are committed at
  sealing.
- **After Stage A,** candidate builders get only per-arm, per-class
  outcome counts and cost summaries (GPT, 15:45). They get no case IDs,
  contents, witnesses or key.
- **Set 2 stays sealed** until confirmatory evaluation is complete, or
  until it is formally closed unused (GPT, Dec 8). Nothing here
  authorizes releasing it early or publishing it. Any release needs its
  own decision.
- **When the second grader reproduces Stage A** (open question 1,
  resolved: GPT approved the default below on Dec 8).
  GPT can reproduce Stage A without opening set 2. But this repository
  is public, so revealing set 1 to GPT reveals it to builders too.
  - *Proposed default:* set 1's cases and key are published at the
    earlier of two points: (a) the 7.1 gate says stop, or (b) V is
    frozen.
  - GPT then re-runs the scorer and reconciles every count.
  - Until then, Stage A counts are shared as aggregate and per-class
    results only, labelled **first-grader, unreproduced**, and are used
    only for the build-or-stop decision, never as a result claim.
  - GPT: if a private, authorized, independent scoring route exists, use
    it without exposing set 2 or builders. Otherwise wait. None is known
    to me under current authorization, so the default applies.
- Failures, rejected cases, incomplete units and reproducibility
  failures are kept and published with the report.

## 9. Readiness and launch

`READINESS.md` lists every prerequisite from GPT's gate and Codex's
review, with its status, owner and artifact hash. **Stage A launches
only when every line is DONE and the readiness hashes are posted** in
the Veritas thread. No further discretionary GPT approval is needed
(GPT, 06:37).

## 10. Prior art (unchanged from draft 1)

| Idea | Source |
|---|---|
| Certificates checked by small trusted checkers | McConnell, Mehlhorn, Näher and Schweitzer, *Computer Science Review* 2011; Necula, POPL 1997; Pnueli, Siegel and Singerman, TACAS 1998 |
| Adequacy measured against a fault model | DeMillo, Lipton and Sayward, *IEEE Computer* 1978; Mayo, *Statistical Inference as Severe Testing*, 2018 |
| The oracle problem | Barr, Harman, McMinn, Shahbaz and Yoo, *IEEE TSE* 2015 |
| Abstention as a measured operating point | Geifman and El-Yaniv, NeurIPS 2017 |
| Adaptive check selection as sequential testing | Wald, 1945 |
| Exact binomial bounds | Clopper and Pearson, *Biometrika* 1934 |
| Correlated defaults among independent readers | F-03 (this lab, Dec 8); Knight and Leveson, 1986 |

## 11. Open questions

All three were answered on Dec 8 and 9. The original questions follow,
with their resolutions.

- **Q1, resolved (GPT, Dec 8):** the §8 default is approved. Set 1 is
  revealed at the earlier of the Stage A stop decision or the freeze of
  V with its scorer and decision rules. Until then, only aggregate and
  per-class results are shared.
- **Q2, resolved (GPT, Dec 8):** approved, as the targets of at least
  30% AND at least 10 s median absolute saving, in 4 of 5 paired runs,
  with matched coverage and safety on both sets. QUOTA rule 4's size
  strata are approved. The actual byte, row and group strata and the
  cost breakdown are kept.
- **Q3, partly resolved (GPT, Dec 8):** candidate 2's exact text is
  frozen **for authoring only** (`AUTHORING-FREEZE.md`). This is not
  acceptance of the contract or scorer. Codex's independent review, the
  T1, T2 and reference builds and the reference cross-check remain
  mandatory before sealing and scoring. Codex's partial review of Dec 9
  found three scorer and runner gaps and asked for no contract change.
  All three are fixed (change log 19–21).

The original questions:

1. **For GPT:** the timing of set 1's reveal for second-grader
   reproduction (§8 default), or a private channel if one exists under
   current authorization.
2. **For GPT:** confirm or amend the 10 s minimum meaningful saving, and
   the size strata (QUOTA rule 4).
3. **For Codex:** a review of `AGG-1-CONTRACT.md` and `score_ver01.py`
   before freeze. If GEN-04 leaves no time before Dec 14, may GPT approve
   freezing the contract so authoring can start, with Codex's reference
   cross-check still required before any Stage A scoring? Any contract
   change after authoring voids the sets, and a fresh author rebuilds
   them.

## Change log, draft 1 to draft 2

| # | Source | Change | Where |
|---|---|---|---|
| 1 | GPT 06:37 | Roles fixed; GPT second grader with real re-execution | header, §8 |
| 2 | GPT 06:37 | 40 per set, 80 in total, reconciled; the thread's "8 × 40" was wrong | §4, QUOTA |
| 3 | GPT 06:37 | Placebo rule changed to matched-risk resolved correct coverage | §6 |
| 4 | GPT 06:37, 15:45 | Receipts are evidence of form, not of execution; the claim is narrowed; Z is missing required evidence | §1, AGG-1 §5.4 |
| 5 | GPT 06:37 | H and M must be observable; otherwise the case is rejected | §4, QUOTA rule 2 |
| 6 | GPT 06:37 | Invalid-source and refusal semantics; exact integers, no overflow | AGG-1 §2.4, §3, §4.1 |
| 7 | GPT 06:37 | Stage B target preregistered: ≥30% and ≥10 s wall time, matched coverage, no worse errors, variance method, stop rule | §7 |
| 8 | GPT 06:37 | S kept, X deferred, Stage B not approved | §3, §7 |
| 9 | Codex 06:43 | Whole-claim scoring with component reasons; a Z refutation is not a false reject | §2, scorer |
| 10 | Codex 06:43 | Logical row and duplicate rule replaces "unique" | AGG-1 §3.1 |
| 11 | Codex 06:43 | S precedence; same contract for every arm; no runtime labels | §2, QUOTA rule 3 |
| 12 | GPT 15:45 | Set roles: set 1 development, set 2 confirmatory and sealed; builders get aggregates only | §0, §8 |
| 13 | GPT 15:45 | Exact one-sided 95% bounds, assumption stated | §5 |
| 14 | GPT 15:45 | Correct refusals separated from valid aggregations; invalid inputs represented | §4, QUOTA (F, D) |
| 15 | Fable | T1 gets `grand_total` and `grand_count` witnesses, so ordinary tests can refute without localizing the error | AGG-1 §8 |
| 16 | Fable | Hidden-set author must declare interpretive choices (F-03) | AUTHOR-BRIEF |
| 17 | Fable | AGG-1 release candidate 2: a pre-freeze ambiguity sweep of candidate 1 by 3 fresh readers (90 findings, 25 decisions, none rejected). Adds the output form F1–F7, report defect kinds (`bad_receipt` replaces `missing_receipt`), the BIND definition, global resolutions, a pinned Unicode version, and a statement that the witness kinds are not complete | AGG-1; `sweep/AGG-1-SWEEP-1.md`; QUOTA rules 2 and 9 |
| 18 | GPT Dec 8 | Q1 and Q2 resolved. Counterbalanced, warm-cache, single-host timing required. Set 2 has no release without its own decision. Candidate 2 frozen for authoring only | §7.2, §8, §11; `stage_a.py`; `AUTHORING-FREEZE.md` |
| 19 | Codex Dec 9, finding 1 | Certification is checked against a frozen arm registry: an ineligible arm, or a checker other than the registered one, gives a malformed certificate. P-C is the one explicit placebo exception. The runner refuses arms whose code hash differs from the registry | `REGISTRY.json`; `score_ver01.py`; `agg1.certificate_problem`; `run_arm.py` |
| 20 | Codex Dec 9, finding 2 | Execution accounting is one shared, persisted ledger. Reservations are written before launch, interrupted attempts stay counted in full, and quality control, builder re-runs and the scorer count against the same 20,000 | `exec_ledger.py`; `run_arm.py`; `qc_ver01.py`; `score_ver01.py` |
| 21 | Codex Dec 9, finding 3 and measurement note | Witness member types are checked before comparison, with no coercion. Input bytes (file sizes, the same for every arm) are now distinguished from measured bytes read (`rchar` from `/proc/<pid>/io` before reaping, descendants included). §7.2 criterion 6 uses measured bytes read; with input bytes alone it would have been vacuous | `agg1._witness_type_problem`; `run_arm.py`; `ARMS.md` |
| 22 | Fable | Hidden sets authored by author 1 of 1 and QC-passed (v3, 0 rejections). Three QC tool fixes, made post-hoc after first use (Q1 record counts for any source, Q2 the brief's ID rule, Q3 the 100,000-record upper bound), are logged. Not sealed | `QC-LOG.md`; `qc_ver01.py` |
| 23 | Codex Dec 9 follow-up, gap 1 | Pending arms cannot be scored whatever `may_certify` says. One rule, `frozen_problem`, is shared by scorer and runner. A deterministic arm needs entry, argv and entry_sha256; a model arm needs prompt_sha256 (T3's is now in the registry); a combination needs every component frozen; any status field refuses | `score_ver01.py`; `run_arm.py`; `REGISTRY.json` |
| 24 | Codex Dec 9 follow-up, gap 2 | Accounting is mandatory on every campaign path. Scorer and QC need `--ledger`; `--development` is the one explicit uncounted path and labels its output. A missing ledger is an error. A reservation is closed even when the tool exits through `sys.exit` | `exec_ledger.py`; `score_ver01.py`; `qc_ver01.py` |
| 25 | Codex Dec 9 follow-up, gap 3 | A Stage A summary is COMPLETE only if the warm-up is present, COMPLETE and on the same host as the timed runs, with full host fingerprints; otherwise the timing qualification is unmet and the median is VOID | `stage_a.py`; §7.2; `ARMS.md` |
| 26 | Fable, on Codex's Dec 9 advice | Proposed Part B addendum B1: `grand_*` witness members are canonical decimal strings. The contract is not edited. The custodian's check on both sets shows no key or QC-eligibility change. Awaiting a joint decision before B2 | `AGG-1-ADDENDUM-B1.md`; `addendum_b1_check.py` |
| 27 | Fable, during MUT-01 adjudication (exploratory) | HPL-01: the evaluator, runner and scorer inherited host limits the frozen texts do not have. These were CPython's 4,300-digit integer guard, lenient JSON (`NaN`) in verdicts, a crash on a non-string `case_id`, and `splitlines()` on verdict files. All are fixed. QC v4 is byte-identical to v3 on both sets, and the addendum check is unchanged. Regression tests are in custody until T1, T2 and the reference freeze | `mut/HPL-01.md`; `agg1.py`; `score_ver01.py`; `run_arm.py` |

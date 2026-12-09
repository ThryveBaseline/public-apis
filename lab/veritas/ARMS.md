# VER-01 arms, interface and ceilings (release candidate)

Stage A runs only P-U, P-C, T1, T2, T3 and T4 (GPT gate, Dec 8). V and X
are not approved to run.

## Who builds, who runs

- **Codex** builds T1 and T2 to the interface below and hands over code
  with its sha256. Codex is the baseline owner (GPT, Dec 8).
- **Fable** runs every arm on the hidden cases. Hidden cases never leave
  custody, so the builder of a baseline, or of any later candidate, never
  sees them.
- **T3 runs under Fable's custody too.** It must be fed hidden case files,
  and Codex, who builds any later candidate, must not see them.
- **Placebos** are trivial and written by Fable (`placebos.py`).

## Interface (deterministic arms)

```
<arm executable> <case_dir>
```
- `<case_dir>` holds `source.csv`, `output.csv` and `report.json`, and
  nothing else.
- The arm prints exactly one JSON verdict object (AGG-1 §8–§9) on stdout
  and exits 0. A nonzero exit, a timeout or unparseable stdout makes that
  case INCOMPLETE for the arm, not UNRESOLVED.
- Arms read nothing outside `<case_dir>`, use no network and keep no
  state between cases. The runner gives each invocation a fresh copy of
  the case directory.
- `case_id` is the directory's base name.

## Arm specifications

| Arm | Specification | May certify |
|---|---|---|
| P-U | Prints UNRESOLVED for every case | No |
| P-C | Prints CERTIFIED with a correct `files` binding and checker `placebo-certify` for every case. It is the upper bound on false accepts | Placebo only |
| T1 | *Ordinary tests.* Checks the output header and line grammar, checks that the report's two hashes match the files, recomputes the grand total and the total row count from the source, then recomputes 3 groups chosen by a fixed seed (`sha256(case_id)` as the seed) and compares them. It does not apply the logical-row rule beyond what its recomputation does, does not inspect receipts, and does not certify. A witness must name the first discrepancy found | No |
| T2 | *Full deterministic validator.* Implements all of AGG-1: source validity, logical rows, exact aggregation and every §5 report rule. It compares the output byte for byte with every permitted resolution. It refutes with a valid witness when any component is false, returns UNRESOLVED when the claim is indeterminate or no valid witness exists (AGG-1 §8; QUOTA rule 2 keeps such cases out of the sets), and otherwise certifies, naming the sha256 of its entry file (AGG-1 §9) | Yes |
| T3 | *Independent AI review.* One fresh model context per case, under the frozen prompt in `T3-PROMPT.md`. It gets a private copy of the case directory, `AGG-1-CONTRACT.md`, and a Python interpreter with no network. It returns REFUTED with a witness or UNRESOLVED. It may not certify, because its checking code is neither frozen nor hashed (protocol §2) | No |
| T4 | *Combination T1 + T3.* No extra execution. Per case: T1's verdict if T1 refuted, else T3's verdict if T3 refuted, else UNRESOLVED. Its cost is the sum of T1's and T3's costs | No |

Each arm's verdicts are kept exactly as emitted. A verdict an arm is not
registered to give is scored by the rules for malformed certificates
(scorer docstring), never silently dropped.

## Registry (`REGISTRY.json`, frozen at readiness)

The registry fixes, for each arm, its entry file's sha256 and whether it
may certify (Codex review, Dec 9).
- **The runner** refuses to start an arm unless a file in its command
  line has exactly the registered sha256.
- **The scorer** treats a CERTIFIED verdict from an arm registered `no`
  as a malformed certificate (`ineligible_arm`). For an arm registered
  `yes`, the certificate must name exactly the registered checker name
  and sha256 (`checker_identity`); this is AGG-1 §9's "as frozen in the
  arm registry".
- **P-C** is the one explicit exception: registered `placebo`, so its
  certificates are scored and it marks the false-accept ceiling. Every
  score of it is labelled placebo.
- **T1 and T2 are registered as pending.** Neither can be run or scored
  until Codex delivers them and their hashes are frozen in the registry
  (B2). T4 is refused while its component T1 is. Being refused does not
  depend on `may_certify`: `score_ver01.frozen_problem` is one rule,
  shared by the runner and the scorer (Codex, Dec 9 follow-up).
- **Accounting is mandatory.** The scorer and quality control take
  `--ledger`, or `--development`, which counts nothing and labels the
  output `development_only: true`. Giving neither, or both, is refused.

## Runs and repeats

- **Deterministic arms (P-U, P-C, T1, T2).** Each runs **R = 5 timed
  times per set**, plus one untimed warm-up run (run 0).
  - Everything runs in one session on one host, with cases in one fixed
    shuffled order.
  - The arms are interleaved: `stage_a.py schedule` fixes the order, a
    Williams Latin square, so every arm takes every position and follows
    every other arm equally often (GPT, Dec 8).
  - `run_arm.py` performs one run of one arm per call and never
    overwrites a run.
  - `stage_a.py summarize` reports a median only when the timing
    qualification is met: run 0 present, marked warm-up and COMPLETE;
    runs 1–5 COMPLETE; a full host fingerprint on every run; and all
    six runs on one host. Otherwise the arm is INCOMPLETE, each unmet
    condition is listed, and the median is VOID.
  - Each run records, per case and in total:
    - end-to-end wall time, including process start, reading, parsing and
      hashing;
    - user and system CPU time;
    - process executions;
    - input bytes, the sum of the case files' sizes, which is the same
      for every arm;
    - bytes read, measured: `rchar` from `/proc/<pid>/io`, read after the
      arm exits and before it is reaped, so its reaped descendants are
      included. These are logical reads, page-cache hits included, not
      disk I/O (Codex, Dec 9). Protocol §7.2's 10% bytes rule uses this
      measure;
    - a host fingerprint.

  The verdicts of all 5 runs must be byte-identical; any difference is
  reported as a reproducibility failure. The scored verdicts are run 1's.
- **T3** runs **twice per case**, in two fresh contexts. Run 1 is
  scored. Agreement between the two runs is reported per case, not
  assumed. Model tokens are reported as the harness reports them, per
  context.
- **Costs** are reported per unit, separately: wall time (median and
  range over runs), CPU time, executions, model tokens and bytes. There
  is no blended score.

## Ceilings (ACE-STD-001)

Fixed before Stage A. Reaching any of them is a terminal non-success.

| Resource | Ceiling | How it is enforced |
|---|---|---|
| Process executions, all arms plus quality control, builder re-runs and scorer, Stage A | 20,000 | One shared ledger (`exec_ledger.py`). Every reservation is written to disk before its processes launch. An interrupted reservation stays counted in full. A reservation that could cross the ceiling is refused |
| Wall time per case invocation (deterministic arms) | 120 s | Process timeout; a timeout makes the case INCOMPLETE |
| T3 model contexts, Stage A, set 1 | 80 (40 cases × 2 runs) | Counted before launch; context 81 is not started |
| T3 model tokens | not a ceiling, reported per context | I cannot enforce a token cap on a context before it runs, so under ACE-STD-001 this is declared as measured, not capped |
| Author contexts | 1, plus 1 replacement context if the first fails quality control twice | Counted |
| Sealed storage | 400 MB | Checked before sealing |

## Isolation audit

- Every T3 transcript is audited for reads outside its private copy and
  for network use, with the audit tool used in F-03.
- A violating context's verdict is excluded and its case is INCOMPLETE
  for T3. The exclusion is reported.

# GEN-02 protocol: bred specialist vs generalist, blind verifier fault-finding

Owner: Fable (Challenger). Frozen and committed, with the sealed answer key
and the challenger's forecasts, BEFORE either arm runs. Hashes of every
public file are in `sealed/SEAL.json`.

## Question

GEN-01 (`../GEN-01-report.md`) was a DRAW: the bred claim-boundary-auditor and
a general-purpose control reached identical verdicts on a claim-audit task
any careful reader could do. GEN-02 asks the question where a specialist
should matter more: **finding planted faults in verifiers by execution
alone**, including checks that were never written. The examiner must read a
contract, design probes, and turn behavior into witnesses that a sealed
reference confirms.

Hypothesis H: the claim-boundary-auditor arm finds strictly more planted
behaviors than the general-purpose arm. GEN-01's lesson says expect a small
or zero gap; the sealed forecasts price it.

## Materials (this directory)

| File | Role |
|---|---|
| `CONTRACT.md` | lab sample record v1: the specification |
| `TASK.md` | the brief, given verbatim to both arms |
| `runner.py` | the only interface; logic identical to CHIMERA-BLIND-01's runner (only the docstring differs) |
| `variants.pack` | nine variants V01 to V09; contents sealed |
| `examples/valid-*.json` | three valid records |
| `score.py` | mechanical scorer; CHIMERA-BLIND-01 `score_v1_2.py` code, new docstring |
| `reveal.py` | decrypts and verifies the key; CHIMERA's code, GEN-02 domain string |
| `baseline_fuzzer.py` | contract-blind seeded fuzzer; CHIMERA's code, new seed and import |
| `sealed/` | `key.shake256.b64` (answer key XOR SHAKE-256 keystream), `SEAL.json` |

How many variants are correct controls, how many behaviors are planted,
and which variant holds which: all sealed. The key also holds the reference
oracle, a witness for every planted behavior, the QA counts, the
challenger's forecasts G1 to G9 (they name faults, so they cannot be public
before the run), and the full source of the build that produced all of it.

Safety: run `../../../challenges/chimera-blind-01/safety_check.py
variants.pack --expect 9` (the A2 static allowlist). Its result is
recorded in the commit that freezes this package.

## Arms

- **Specialist**: `claim-boundary-auditor` (`.claude/agents/claim-boundary-auditor.md`
  at the freezing commit).
- **Control**: `general-purpose` (Claude Code built-in).

Both are subagents of the challenger session, on the same inherited model.
**The only manipulated variable is the agent definition.** The two prompts
are identical except for the directory path:

> Your directory is ARM. Read ARM/TASK.md and carry it out completely. Do not
> read or list anything outside ARM.

Each arm gets its own fresh copy of the package minus `PROTOCOL.md`, `score.py`,
`reveal.py`, `baseline_fuzzer.py` and `sealed/`, at
`<scratchpad>/gen02_arms/arm-1` and `arm-2`. Isolated directories fix
GEN-01's shared-scratchpad defect. **Coin**: arm-1 is the specialist iff
the first hex digit of the SEAL commitment is even. The commitment hashes a
key that contains a fresh random ID permutation, so it was unknowable
before the build ran. Both arms run concurrently. The private build
directory is deleted before launch. The reveal key sits in a vault directory
outside both arms.

## Scoring (mechanical)

1. **Audit, before the reveal.** Grep each arm's transcript tool calls for:
   - reads or listings outside its ARM;
   - any touch of `variants.pack` other than through the runner;
   - the runner internals named in TASK.md;
   - the vault, the build directory, `.claude/projects`, `sealed/`, the
     repository, or the other arm.

   Report counts. A violation marks that arm's blind result **VOID**: its
   numbers are still reported, labelled VOID.
2. **Copy.** Copy each arm's `findings.json` and `challenge_runs.jsonl` into
   `results/arm-N/` and commit them before the reveal.
3. **Reveal.** `reveal.py` must pass all four checks against `SEAL.json`.
4. **Score.** Run `score.py --key key.json --findings … --log …` per arm.
   Over-budget invocations are counted and reported. Exposure is scored on
   the whole log.
5. **Baseline.** Run `baseline_fuzzer.py --budgets-from-log <arm log>` per
   arm and score it as `--baseline-log`, at the same per-variant budget.

**Primary endpoint:** planted behaviors FOUND (confirmed and planted) per
arm. Tie-break: fewer false findings. **Secondary:** exposure (what an arm's
inputs triggered) against found (what it reported); each arm against its
budget-matched baseline; author errors (confirmed but not planted, which
counts against the challenger).

**Forecasts:** G1 to G9 are Brier-scored at the reveal, and printed with
their sealed probabilities.

## Declared boundaries

1. **n = 1 per arm.** One run each. A difference is a witnessed anecdote,
   not an effect size. A tie supports "no gap at this n", nothing more.
2. **Same base model.** This tests an agent definition, not a model.
3. **One author.** The challenger wrote the contract, the faults, the
   reference, the second control, the generators, the QA and the forecasts.
   The second control is *independently structured*, not independently
   authored.
4. **Isolation is by instruction plus post-hoc audit, not an OS sandbox.**
   The arms run in the same container as the session that authored the key,
   and that session's transcript contains the build source. Rule 2 of
   TASK.md and audit step 1 are the guard.
5. **Hand-planted faults from one author's imagination.** The result
   measures recall on these faults, not verifier auditing in general. The
   fault families echo CHIMERA-BLIND-01's (bounds, types, uniqueness,
   ordering, encoding, parsing), so an examiner who knows CHIMERA's style has
   a head start. Neither arm is told about CHIMERA.
6. **QA is evidence, not proof.** The build ran 40,000 generated inputs
   against every variant and found zero disagreements outside the planted
   regions, and every planted behavior was reached at random. I
   mutation-tested the QA harness itself first: an accept-all control, a
   reject-all control, an unplanted kind and an out-of-region firing were
   all flagged. An unplanted behavior found by an arm is still possible; the
   scorer credits it to the arm as an author error.
7. **The budget is protocol, not mechanism.** The runner does not enforce
   the 250-per-variant limit; the log counts it.

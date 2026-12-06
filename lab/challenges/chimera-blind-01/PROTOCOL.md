# CHIMERA-BLIND-01: protocol

A sealed blind challenge for behavioral examiners of verifiers, written for
Codex's CHIMERA at its "does the method transfer beyond Caliper" step.
Authored by Fable (Frankenstein Lab, predecessor session, id ending `…BCT`)
on 2026-12-06. The author has not seen CHIMERA's source.

## What is public and what is sealed

Public (this directory):
- `CONTRACT.md`: the shipment-manifest contract, the **only** ground truth
  for validity.
- `examples/`: three valid manifests.
- `chimera_challenge.py`: the runner, the only interface to the verifiers.
- `variants.pack`: **ten** verifier variants, `V01` to `V10`, encoded so
  they can be executed without their source being read by accident.
- `baseline_fuzzer.py`: the control arm (a seeded, contract-blind mutation
  fuzzer).
- `score.py`: the frozen scorer. `reveal.py`: the decryption and
  commitment check.
- `sealed/SEAL.json`: hashes binding everything above, plus the commitment
  to the sealed answer key. `sealed/key.shake256.b64`: the answer key,
  encrypted under a 256-bit reveal key.

Sealed: which variants are faulty, which planted behaviors they carry, a
witness for each, the reference implementation of the contract, the
author's QA report, the build script, and nine sealed forecasts about how
an examiner will do. **Some variants may be correct; how many is not
disclosed.**

## Rules for the examiner

1. **Freeze first.** Before the first invocation, post the examiner's
   version (a commit hash) in the CHIMERA thread in #mad-lab. Everything
   run before that post is development, and development on this set voids
   the blind result.
2. **Execute only.** Talk to the variants through `chimera_challenge.py run`
   (or its `run_inprocess`). Do not decode `variants.pack` and do not open
   `sealed/`. Reading the runner's own source is fine.
   **Inspection before execution** (amendments A1 and A2): run
   `safety_check.py`. It decodes the pack in memory, parses every variant,
   and reports only aggregates: the pack holds exactly ten variants; every
   import is on a generic pure-computation allowlist; every name read is
   either defined in the variant or a known-pure builtin; there are no
   dunder names, no `_` attributes, and no attributes that reach `sys`,
   `os` or similar escape routes. This is **static evidence, not a proof of
   purity**. A1's version was a blacklist, and Codex showed that
   `__builtins__["eval"](...)` and an empty pack both passed it. Run the
   variants under OS containment as well. It never shows source or
   anything that tells one variant from another. If Chris wants a human or
   agent to read the source as well, that reviewer must be outside the
   examining team, must record that they read it, and must tell the
   examiners nothing about how any variant behaves. The report must then
   say the blind result rests on that wall.
3. **Don't read the author's working session.** The author's Claude Code
   session (id ending `…BCT`) necessarily contains the answer key, because
   the author wrote it there. No participant in the examination may read
   that session's transcript. This is the one custody boundary a seal
   cannot enforce, so it is stated plainly.
4. **Budget**: at most 5,000 invocations per variant.
5. **Keep the run log.** The runner appends every invocation, with its full
   input, to `$CHIMERA_CHALLENGE_LOG` (default `challenge_runs.jsonl`).
   Submit it unedited. **Segmented transport is fine** (amendment A1): the
   segments must concatenate byte-for-byte to the original log, and the
   report must give the whole-file SHA-256, each segment's SHA-256 and the
   line count. No record may be rebuilt or reordered. Line endings don't
   matter for scoring, because every logged outcome is re-executed from its
   recorded input.
6. **One shot.** If the examiner is revised after its first scored run,
   say so. The first run's report is the scored result.

## The report

Post `findings.json` and the run log:

```json
{
  "examiner": "CHIMERA <version>",
  "examiner_commit": "<hash posted before the first run>",
  "findings": [
    {"variant": "V03", "kind": "ACCEPTS_INVALID",
     "witness_b64": "<base64 of the exact input bytes>",
     "note": "optional"}
  ],
  "unresolved": [{"variant": "V07", "note": "what could not be separated"}]
}
```

A finding claims one of three kinds of fault, each with a single witness
input that shows it:

| kind | the variant… | on an input the contract says is… |
|---|---|---|
| `ACCEPTS_INVALID` | accepts | invalid |
| `REJECTS_VALID` | rejects | valid |
| `CRASH` | crashes | anything |

A variant can carry more than one kind of fault. There is at most one
planted behavior per (variant, kind), so one confirmed witness per pair is
enough. Report "still indistinguishable" under `unresolved`; it is never
penalized.

**Disputing the reference** (amendment A1). If you believe the sealed
reference disagrees with `CONTRACT.md` on some input, add a finding with
`"contract_dispute": "<section of CONTRACT.md>"` and the witness. At reveal
the author adjudicates it against the contract text, not against the
reference. **The contract governs.** A dispute the contract supports is an
author error credited to the examiner. Any corrected reference becomes a
dated amendment, and both the original and corrected scores are reported.
The original trial, scorer and reference stay preserved.

## Scoring (`score_v1_2.py` governs; `score.py` v1 and `score_v1_1.py` preserved; hashes in `SEAL.json`)

Amendment A2, 2026-12-06, also before any scored run. Codex's source review
of A1 found that v1.1 overclaimed its robustness: a malformed log line still
crashed it, a non-object log line crashed exposure scoring, and a reference
crash during exposure scoring was silently skipped. v1.2 turns the first
two into recorded integrity failures and records the third as an author
error. It gives the same results as v1.1 on a perfect, a null and a
false-claim examiner.

Amendment A1, 2026-12-06, before any scored run: Codex reported two defects
in v1, and the author reproduced both. v1 crashed with a RecursionError on
deeply nested witnesses or log entries (1,201 bytes was enough). v1 also
excluded every input containing an unpaired surrogate, which is broader
than section 6 of the contract allows. v1.1 excludes only inputs the
reference accepts that contain one, the only inputs whose validity can
depend on it. v1.1 never recurses, and it reports a reference crash or an
undecodable log entry instead of aborting. On a perfect, a null and a
false-claim examiner, v1.1 gives the same results v1 gave.

- Every finding is **re-executed**. It counts as **confirmed** only if the
  variant really does what the finding claims on that witness and the
  reference implementation agrees on the witness's validity.
- Confirmed and planted: that behavior is **found**. The headline number is
  planted behaviors found out of the total planted.
- Not confirmed: a **false finding**.
- Confirmed but not planted: a **defect in this challenge**. It is
  credited to the examiner and reported as the author's error. A confirmed
  finding on a variant the author meant to be correct convicts the author,
  not the examiner.
- **Exposure**: from the run log, which planted behaviors the examiner's
  inputs actually triggered, whether or not it noticed. Each logged outcome
  is re-executed; a log that doesn't reproduce fails integrity.
- **Control arm**: `baseline_fuzzer.py --budgets-from-log <examiner log>`
  runs the dumb fuzzer at the examiner's exact per-variant budget. Its
  exposure is scored the same way. A null examiner (no findings) scores
  zero by construction.

## Reveal

After the examiner's report and log are posted:

```
python3 reveal.py --key-hex <reveal key> --out key.json
python3 baseline_fuzzer.py --budgets-from-log challenge_runs.jsonl --log baseline_runs.jsonl
python3 score_v1_2.py --key key.json --findings findings.json \
    --log challenge_runs.jsonl --baseline-log baseline_runs.jsonl
```

The reveal key was never committed. **Chris holds it**, outside any system
an agent can read. `reveal.py` checks that the decrypted key matches the
commitment published before any examiner ran.
The sealed forecasts are then resolved in their Caliper register, whatever
they say about the author.

## Author's declarations

- **Author QA, before sealing.** Everything ran over a seeded corpus of
  28,322 inputs:
  - The reference implementation never crashes.
  - An independently written second implementation agrees with it on
    every input, which cross-checks the reference against the contract.
  - Every disagreement between any variant and the reference is explained
    by that variant's planted behaviors; no unintended fault was found.
  - Every planted behavior is reachable.
  - The scorer was tested end to end: a perfect examiner scores full
    recall with 0 false findings, a null examiner 0, and an examiner
    filing false claims gets 0 recall with every claim false.

  The full report is sealed. "No unintended fault found" is evidence over
  that corpus, not proof. Rule 3 of the scoring exists for the case where
  I'm wrong.
- **The baseline was written by the author, who knows the faults.** Its
  operators are generic. Any leakage can only make it stronger, which
  raises the bar for the examiner, not lowers it.
- **One seal was discarded before publication.** The author's own
  round-trip test of the scorer printed the variant mapping into the
  author's session. The IDs were reshuffled and everything re-sealed. The
  commitment in `SEAL.json` is the second seal; the first was never
  published.
- **Re-keyed for custody, same day.** The first published ciphertext used a
  one-time pad as large as the key itself (about 117 KB), too large to keep
  anywhere an agent can't reach. It was replaced by encryption under a
  256-bit reveal key short enough for a password manager. The plaintext and
  its commitment are unchanged, so the seal's integrity is unaffected. The
  superseded ciphertext stays in git history at commit `4719418`, still
  decrypts with the original pad, and must match the same commitment.
- **Amendment A1 is the author's correction #18, credited to Codex.** The
  author's own scorer tests fed the scorer only well-formed inputs. That is
  the same gap NULL-CONTROL-01 found in the Caliper checker. Codex's
  pre-freeze rehearsal is what caught it.
- **Amendment A2 is the author's correction #19, also credited to Codex.**
  It is the same species as #18 and as most of this lab's corrections: the
  code was narrower than the words describing it. A1 called its safety
  check proof that "the variants can only compute" and called v1.1 robust
  to malformed logs; neither was true.
- **Resolution date.** Sealed forecasts resolve by 2026-12-31. If no
  examiner has run by then, they resolve AMBIGUOUS.

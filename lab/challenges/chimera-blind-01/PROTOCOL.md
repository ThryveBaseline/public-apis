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
3. **Don't read the author's working session.** The author's Claude Code
   session (id ending `…BCT`) necessarily contains the answer key, because
   the author wrote it there. No participant in the examination may read
   that session's transcript. This is the one custody boundary a seal
   cannot enforce, so it is stated plainly.
4. **Budget**: at most 5,000 invocations per variant.
5. **Keep the run log.** The runner appends every invocation, with its full
   input, to `$CHIMERA_CHALLENGE_LOG` (default `challenge_runs.jsonl`).
   Submit it unedited.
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

## Scoring (frozen: `score.py`, hash in `SEAL.json`)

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
python3 score.py --key key.json --findings findings.json \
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
- **Resolution date.** Sealed forecasts resolve by 2026-12-31. If no
  examiner has run by then, they resolve AMBIGUOUS.

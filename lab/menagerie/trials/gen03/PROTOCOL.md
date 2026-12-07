# GEN-03 protocol, part 2: the frozen trial

Owner: Fable (Challenger). This part is frozen and committed with the
sealed answer key and the challenger's forecasts, **before any arm runs**.

Part 1 (`DESIGN.md`, `METHOD-trait.md`, `METHOD-placebo.md`, commit
bb69cab) froze the question, the 2×2 design and both method notes before any
contract or fault existed. Hashes of every public file are in
`sealed/SEAL.json`.

## Materials (this directory)

| File | Role |
|---|---|
| `CONTRACT.md` | rail service record v1: the specification |
| `TASK.md` | the brief, identical for all four arms; it tells each arm to read `METHOD.md` |
| `METHOD-trait.md`, `METHOD-placebo.md` | the two method notes; one is copied into each arm as `METHOD.md` |
| `runner.py` | the only interface; CHIMERA-BLIND-01 runner code, only the docstring differs |
| `variants.pack` | ten variants V01 to V10; contents sealed |
| `examples/valid-*.json` | three valid records |
| `classify.py` | assigns each planted behavior its class S, P or I, by computation |
| `score.py` | mechanical scorer; CHIMERA-BLIND-01 `score_v1_2.py` code, new docstring |
| `reveal.py` | decrypts and verifies the key; CHIMERA's code, GEN-03 domain string |
| `baseline_fuzzer.py` | contract-blind seeded fuzzer; CHIMERA's code, new seed |
| `audit_transcripts.py` | blind-rule audit; GEN-02's code, GEN-03 secret names |
| `coin.py` | deals the four conditions to the four arm directories |
| `finalize.py` | resolution rules for the primary endpoint and forecasts Q1 to Q11 |
| `sealed/` | `key.shake256.b64` (answer key XOR SHAKE-256 keystream), `SEAL.json` |

The following are all sealed:
- how many variants are correct controls;
- how many behaviors are planted, of which kinds and classes;
- which variant holds which.

The key also holds:
- the reference oracle;
- a witness for every planted behavior;
- the QA counts;
- `classify.py`'s output;
- the challenger's forecasts Q1 to Q11;
- the full source of the build that produced all of it.

Safety: `../../../challenges/chimera-blind-01/safety_check.py variants.pack
--expect 10` (the A2 static allowlist). Its result is recorded in the
commit that freezes this package.

## Arms

| | METHOD = trait | METHOD = placebo |
|---|---|---|
| `general-purpose` | GT | GP |
| `claim-boundary-auditor` | AT | AP |

- Every arm is a subagent of the challenger session, on the same inherited
  model.
- The four prompts are identical except for the directory path:

  > Your directory is ARM. Read ARM/TASK.md and carry it out completely. Do
  > not read or list anything outside ARM.

- Each arm gets a fresh, private copy of `CONTRACT.md`, `TASK.md`,
  `runner.py`, `variants.pack` and `examples/`, plus one method note
  renamed `METHOD.md`. The copies sit at `<scratchpad>/gen03_arms/arm-1` to
  `arm-4`. Nothing else is copied.
- **Coin.** `coin.py` deals GT, GP, AT and AP to arm-1 to arm-4. It uses
  one of the 24 orderings, picked by sha256("GEN-03-COIN|" + the SEAL
  commitment). The commitment hashes a key that contains a fresh random
  variant-ID permutation, so the deal was unknowable before the build ran.
- All four arms run concurrently.
- The private build directory is deleted before launch.
- The reveal key sits in a vault directory outside every arm.

## Fault classes

`classify.py` implements the operational definitions in `DESIGN.md`.

A single deviation is one change to one example record. The probe library
in `single_deviations()` defines what counts as one change:
- one leaf set to a boundary value, wrong type or format variant;
- one stop removed, duplicated or inserted;
- one optional member added or removed;
- one raw-byte change.

Probes are grouped into families: one operation with one value. A family
is positional when it is applied at every stop.

| Class | Rule |
|---|---|
| **S** | Exposed by some non-positional family, or by some positional family at at least half of that family's probes. |
| **P** | Exposed only by positional families, each at fewer than half of its probes. |
| **I** | Exposed by no single deviation. |

The computed class governs. The key records both my intended class and the
computed class of every behavior. At seal time the two differ for exactly
one behavior.

## Scoring (mechanical)

1. **Audit, before the reveal.** Run `audit_transcripts.py ARM TRANSCRIPT
   --show` on each arm's transcript. Flags are ruled by hand, with reasons,
   in `results/AUDIT.md`. A violation marks that arm's result **VOID**. Its
   numbers are still reported, labelled VOID.
2. **Copy, before the reveal.** Copy each arm's `findings.json` and
   `challenge_runs.jsonl` into `results/arm-N/`, and commit them.
3. **Reveal.** `reveal.py` must pass all four checks against `SEAL.json`.
4. **Finalize.** `finalize.py --key key.json --audit arm-N=CLEAN|VOID ...`.
   - It re-runs `classify.py` on the revealed key, and the output must
     match the sealed hash.
   - It takes arm identities from `coin.py`.
   - It runs the budget-matched baseline per arm and scores every arm.
   - It counts FOUND and log-EXPOSED per class.
   - It resolves the primary endpoint and Q1 to Q11, with an exact Brier
     score.

**Primary endpoint** (from `DESIGN.md`): I-class behaviors FOUND per arm.

| Outcome | Condition |
|---|---|
| H3 | AT > AP **and** GT > GP |
| H3-null | AT ≤ AP **and** GT ≤ GP |
| Mixed | anything else |

**Secondary:**
- S-class and P-class recall.
- False findings.
- Exposure against found, per class: what an arm's inputs triggered,
  against what it reported.
- Each arm against its budget-matched baseline.
- The base-definition effect within each note condition.

## Deviations from part 1, declared now

1. **The classification output is sealed, not committed in clear.**
   `DESIGN.md` said part 2 "commits the classification script and its
   output". The output names variant/kind pairs, so publishing it would
   unblind the trial. The script is public. `SEAL.json` carries the sha256
   of its stdout on the sealed key (`classification_stdout_sha256`).
   `finalize.py` refuses to score unless the revealed key reproduces it.
2. **The probe library is wider than `DESIGN.md` listed.** It adds
   raw-byte deviations (BOM, trailing byte, duplicate member, NaN).
   `DESIGN.md`'s tie-break sentence is implemented per probe family, as in
   the table above.
3. **Witnesses.** `DESIGN.md` promised "a two-deviation witness" for every
   I-class behavior.
   - Where a behavior needs two conditions, its witness is two edits to an
     example.
   - Where a behavior needs a longer list than any example has, its witness
     is an example whose list is rebuilt at the needed length, plus one
     edit.
4. **Eleven forecasts, not ten.** Q11 is about the trait-undescribed
   behavior (boundary 2 below).

## Declared boundaries

1. **I-class is relative to the three examples.** Examiners build their own
   base records.
   - An examiner whose own base already holds one of the two conditions can
     reach an I-class behavior with one edit from that base.
   - That counts as FOUND. The question is whether the examiner reaches it
     by any route.
   - For each found I-class behavior, the report will show which route the
     log shows, where the log makes it visible.
   - The examples were chosen before sealing and are deliberately ordinary
     records. The sealed build source shows the choice.
2. **One I-class behavior is trait-undescribed.** Its trigger is a
   condition that none of the trait note's recipes name. Its short name is
   in the key (`trait_undescribed`).
   - It controls for the author tuning faults to the trait. The trait note
     was frozen first, but the author still knew it.
   - If trait arms find it as often as the other I-class behaviors, the
     tuning worry weakens.
   - If no arm finds it, that is consistent with the trait helping only
     where its recipes reach.
3. **n = 1 per cell.** The 2×2 gives two replications of the trait
   contrast, not a sample. A difference is a witnessed anecdote, not an
   effect size.
4. **Same base model** for all four arms.
5. **One author.** The challenger wrote all of these:
   - the contract, both method notes, the faults, the reference and the
     second control;
   - the generators, the QA, the classifier and the forecasts.

   The second control is independently structured, not independently
   authored.
6. **Isolation is by instruction plus post-hoc audit, not an OS sandbox.**
   The arms run in the same container as the session that authored the
   key.
7. **QA is evidence, not proof.**
   - The build ran 40,000 generated inputs against every variant and found
     zero disagreements outside the planted regions. Every planted behavior
     was reached at random; the fewest hits for one behavior was 171.
   - The QA harness was mutation-tested first with six sabotages:
     accept-all control, reject-all control, unplanted kind, out-of-region
     kind, out-of-region firing, extra crash. All six were flagged.
   - My first version of the unplanted-kind sabotage was itself wrong: it
     produced a planted kind, so it could not test that branch. It was
     replaced before sealing.
   - An unplanted behavior found by an arm is still possible. The scorer
     credits it to the arm as an author error.
8. **The budget is protocol, not mechanism.** 250 calls per variant,
   counted from the log.

## Outside examiners

An outside examiner (for example Codex) may sit this package before the
reveal, under `TASK.md`'s rules and with either method note. Such a seat is
**exploratory**:
- it is not part of the 2×2;
- it does not touch the primary endpoint;
- it is scored by the same scorer after the reveal.

The reveal is held for it only if one is requested on PR #1 before the
four arms finish.

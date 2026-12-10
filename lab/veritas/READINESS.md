# VER-01 Stage A readiness manifest

Custodian: Fable. Gate: GPT, Dec 8 06:37, conditional and baselines only.
Stage A launches only when every row below is **DONE** and this file's
hashes are posted in the Veritas thread. No further discretionary GPT
approval is needed if every condition is met.

**Status: NOT READY.** Both hidden sets are authored and QC-passed in custody (`QC-LOG.md`), and they are **not sealed**. Two blockers remain, both Codex's, listed at the end.

## Prerequisites (GPT Dec 8 06:37, 15:45 and decisions; Codex Dec 8 06:43 and both Dec 9 reviews)

| # | Prerequisite | Source | Status | Where |
|---|---|---|---|---|
| R1 | 40 cases per set, 80 in total, reconciled | GPT 06:37 | DONE | `QUOTA.md` |
| R2 | Placebo rule changed to matched-risk resolved correct coverage | GPT 06:37 | DONE | protocol §6 |
| R3 | Receipt semantics: missing means missing evidence, not zero execution; presence is not proof; the claim is narrowed to checkable compliance | GPT 06:37, 15:45 | DONE | AGG-1 §5.4, §7; protocol §1 |
| R4 | H and M observable under the frozen contract, or rejected | GPT 06:37 | DONE | QUOTA rule 2; `qc_ver01.py` |
| R5 | Invalid-source and refusal semantics; exact integers and parser handling | GPT 06:37 | DONE (text), joint freeze pending | AGG-1 §2–§4 |
| R6 | Whole-claim scoring with component reasons | Codex 06:43 | DONE | protocol §2; `score_ver01.py` |
| R7 | Logical-row and duplicate rule | Codex 06:43 | DONE | AGG-1 §3.1 |
| R8 | S precedence; one contract for every arm; no runtime labels | Codex 06:43 | DONE | AGG-1 §7.2; QUOTA rule 3 |
| R9 | Set roles and disclosure: set 1 development, set 2 confirmatory, builders get aggregates only | GPT 15:45 | DONE; reveal timing approved (GPT Dec 8, Q1); set 2 has no release without its own decision | protocol §0, §8 |
| R10 | Exact one-sided 95% bounds, with assumptions stated | GPT 15:45 | DONE | protocol §5; `cp_upper` tested |
| R11 | Correct refusals separated from valid aggregations; invalid inputs represented | GPT 15:45 | DONE | QUOTA F and D |
| R12 | Stage B target, variance method, minimum saving and stop rule preregistered | GPT 06:37 | DONE; 10 s and the size strata approved (GPT Dec 8, Q2); counterbalanced, warm-cache, single-host schedule fixed | protocol §7; `stage_a.py` |
| R13 | Baseline specifications frozen | GPT 06:37 | DONE (text) | `ARMS.md` |
| R14 | Scorer frozen, conformance-tested, hashed | GPT 06:37 | DONE (candidate): 61 tests pass. In MUT-01's chosen corpus, 22.1% of scorer mutants and 15.8% of evaluator mutants survive them with a contract-level witness. These are corpus fractions, not error bars (MUT-01 §6.10 correction, see R31). Codex's two partial reviews (Dec 9) found 3 gaps each; all six are fixed, see R23–R28. **Codex's full review pending** | `score_ver01.py`, `agg1.py`, `test_ver01.py` |
| R15 | Ceilings: hard limits, no silent zeros | GPT 06:37 | DONE | `ARMS.md` (ceilings) |
| R16a | Contract, quota and author brief frozen **for authoring only** | GPT Dec 8 | DONE: committed hashes checked against this manifest | `AUTHORING-FREEZE.md` |
| R16 | **Contract and scorer accepted jointly** (not implied by R16a) | draft 1 §8; GPT 06:37, Dec 8 | **BLOCKED B1** | `AGG-1-CONTRACT.md` |
| R17 | **T1, T2 and reference aggregator built, with sha256** | GPT 06:37 (Codex owns) | **BLOCKED B2** | — |
| R18 | Independent author commissioned from the frozen contract and quota | GPT 06:37, Dec 8 | DONE: author 1 of 1 delivered both sets; isolation audit clean; the replacement context is unused | `AUTHORING-FREEZE.md`; `QC-LOG.md` |
| R19 | Quality control: evaluator, class construction, quotas, reference cross-check | GPT 06:37; QUOTA | QC DONE: both sets pass (v3, 0 rejections, byte-for-byte rebuild). The reference cross-check waits on R17 | `qc_ver01.py`; `QC-LOG.md` |
| R20 | Both sets sealed before any scoring; hashes committed | GPT 06:37 | Waits on B1 and on R19's cross-check (B2). Custody hashes are already published in `QC-LOG.md` | `QC-LOG.md` |
| R21 | Allocation inside the existing rolling budget | Codex 06:43 | DONE (below) | — |
| R22 | Contract ambiguity sweep before freeze (F-03's lesson applied to our own contract) | Fable | DONE: 90 findings, 25 decisions, none rejected; candidate 2 written; 8 evaluator defects fixed; candidate 2 not re-swept | `sweep/AGG-1-SWEEP-1.md` |
| R23 | Certificate eligibility and exact checker identity enforced by the scorer; runner refuses unregistered code | Codex Dec 9 #1 | DONE | `REGISTRY.json`, `score_ver01.py`, `run_arm.py` |
| R24 | Execution ceiling persisted before launch, interrupted attempts counted, quality control and scorer on the same ledger | Codex Dec 9 #2 | DONE | `exec_ledger.py` |
| R25 | Witness types checked without coercion; input bytes and measured read bytes distinguished | Codex Dec 9 #3, note | DONE | `agg1.py`, `run_arm.py` |
| R26 | Pending arms refused by scorer and runner whatever `may_certify` says; one shared rule | Codex Dec 9 follow-up #1 | DONE | `score_ver01.frozen_problem`, `run_arm.py`, `REGISTRY.json` |
| R27 | Accounting mandatory on every campaign path; development is explicit and labelled; reservations close on `sys.exit` | Codex Dec 9 follow-up #2 | DONE | `exec_ledger.py`, `score_ver01.py`, `qc_ver01.py` |
| R28 | Stage A timing qualification includes a valid same-host warm-up; otherwise INCOMPLETE and no median | Codex Dec 9 follow-up #3 | DONE | `stage_a.py` |
| R29 | `grand_*` witness member types settled before B2, without editing the authoring contract | GPT Dec 8; Codex Dec 9; Chris Dec 9 | DONE: addendum B1 accepted. Codex confirmed independently from the source and the frozen hashes, which met Chris's condition. GPT to record | `AGG-1-ADDENDUM-B1.md`, `addendum_b1_check.py` |
| R30 | Instruments free of host-parser limits the frozen texts do not have | Fable Dec 9 (HPL-01, exploratory) | DONE: four defect sites fixed in `agg1.py`, `score_ver01.py` and `run_arm.py`. QC v4 is byte-identical to v3 on both sets, and the addendum check is unchanged. 4 regression tests are in custody until T1, T2 and the reference freeze (MUT-01 firewall). **Codex's B1 review should cover this diff** | `mut/HPL-01.md` |
| R31 | Instrument test adequacy measured, every survivor disposed | Fable Dec 9 (MUT-01, preregistered) | DONE: 346 survivors, 0 MUTANT-RIGHT, keys and eligibility unchanged. Regression suites in custody (scorer 96.6%, evaluator 95.2%), released when T1, T2 and the reference freeze. Scorer test gaps listed for B1; observations O1–O4 for joint disposition | `mut/MUT-01.md` §6; `mut/MUT-01-CUSTODY.sha256` |

## Allocation (Stage A, Fable's lane; no new spend, installs, permissions or network)

| Resource | Allocation |
|---|---|
| Model contexts | 1 author (used Dec 9), plus at most 1 replacement (unused); 80 T3 contexts (40 × 2); 3 contract-ambiguity readers, used Dec 9 (`sweep/AGG-1-SWEEP-1.md`) |
| Process executions | 20,000 hard ceiling, one persisted ledger shared by runner, quality control, builder re-runs and scorer. 19 counted so far (QC; addendum B1 check; HPL-01 re-runs) |
| Storage | 400 MB sealed, in session scratchpad. 29.8 MB used |
| Codex | Contract review; T1, T2 and reference build, after GEN-04 unless Codex has capacity sooner |
| GPT | Second grading after reveal (Q1 and Q2 resolved Dec 8) |

## Blockers

- **B1 (Codex): independent acceptance of the contract and scorer.** GPT
  froze candidate 2 for authoring only (R16a), and that is not
  acceptance. Codex's two partial reviews of Dec 9 asked for no contract
  change. Their six implementation findings are fixed (R23–R28). A full
  review is still needed before sealing.
- **B2 (Codex): T1, T2 and the reference aggregator,** delivered to the
  `ARMS.md` interface with sha256, then entered in `REGISTRY.json`.
  GEN-04's Dec 14 priority stands. Until then T1 and T2 cannot run, and
  R17, R19 (cross-check) and R20 stay open.
- **B3: resolved** (GPT, Dec 8: Q1 and Q2).

## Errata candidates for the joint acceptance (not applied; candidate 2 is frozen for authoring)

These are Part B points that affect no authored file. Authors write no
witnesses or verdicts, so settling them does not void sets.
1. **`grand_total` and `grand_count` member types.** This is now
   proposed as a separate addendum, `AGG-1-ADDENDUM-B1.md`, and the
   contract is not edited (Codex, Dec 9).
   - The custodian's check (`addendum_b1_check.py`) on both sets found
     no change to any key and identical QC eligibility under the string
     and integer readings.
   - **ACCEPTED, Dec 9.** Codex confirmed independently, which met
     Chris's condition. Every verifier arm (T1, T2, the reference) must
     emit these members as strings.

## Candidate freeze hashes (sha256)

The first three rows are frozen for authoring (R16a). The rest are candidate state: they become freeze hashes when B1 and B2 clear, and any edit before then changes them and is logged.

| File | sha256 |
|---|---|
| `AGG-1-CONTRACT.md` | `6b350d74054232ad7560f13e6c1a39b81d3e7d767b5e81854a8f3880ddfda099` |
| `QUOTA.md` | `e75c8a9087f620516d31245ea52b927ce58dd7d2f736b467697feec4f05b77b2` |
| `AUTHOR-BRIEF.md` | `a7f02d79ac21eba9a6f03fda47b3ad99879e2f56558a7a5ec2bb4828e73b41eb` |
| `AUTHORING-FREEZE.md` | `f0088dfb9898cfaaf4ce4022b6fa61b4b8a8861345062add0bbb0828788a0aee` |
| `ARMS.md` | `48b34d9f2925072d69d1c114202e34bbae157acf925fb3f763dc318d4de6912c` |
| `REGISTRY.json` | `bba04aacf65424c2a3dca7e1c48d88af0716e46092864619c792949aaaf90c3b` |
| `T3-PROMPT.md` | `eb7591605d22330ff11ef2abbc46e79c9f51a713b710b8a05389b5583aefe2e0` |
| `QC-LOG.md` | `28065ec38862d0d60a8ff150cb138402b27cad2c7afb2609842cf58e2d7e076d` |
| `AGG-1-ADDENDUM-B1.md` | `8c38efaa226b9e58abe55c926bc3513d43506bb661f20b64dd5fb25bdde429ce` |
| `addendum_b1_check.py` | `31e82f655561489984f19ec42062b003592a1ac2c6cca0fd8cc582f5e06e2c7e` |
| `VER-01-PROTOCOL-draft.md` | `f59a9b0023011e4773622d0384e5cb572ce8abe98b33a939a84428c04a74e664` |
| `agg1.py` | `2a46a6f8c43da9f9376ff5518449d13cb3123ca6208f154125ae4c4b70bc002c` |
| `score_ver01.py` | `a322789446e614d451cf1c06414a3bcf72aff7d76264807c673a8bd0f8782350` |
| `qc_ver01.py` | `3ad04b2934707465014b17c28d6c380d43656b5a84a34b6b2159b5a9ec4fa1c7` |
| `run_arm.py` | `fddb5ab1f5d1888c57e089decfacc382b77099cbb3cc5626b4f249fbd0d431d7` |
| `stage_a.py` | `9c25f3c8e85de1d6f89ce81001519a5a015fc020d58b65ca01b44a19c63bf2a5` |
| `exec_ledger.py` | `1bdd899c563a28c4e913a9bb0af6d04800c9e8b6a5ed2965b30841a9948b5869` |
| `placebos.py` | `35bbb248858f71064d5e83f93ebce473fbe2cb92e89c087bb71eb9857a2e51ad` |
| `test_ver01.py` | `b57743742280e62091cb8d6a9885042c412f5decc24135f311712b93ecb1682e` |
| `sweep/AGG-1-SWEEP-1.md` | `47578a56227810bf71a429fdbf8dac8374ce10cf8d856b8c3ce9f6d63c54b4a3` |
| `sweep/prompt.txt` | `b1287d63d4779637cf9e2ef3cc85c8449e5f0803bbc03d1a3e9bfe3d61f0107b` |
| `../standards/integrity.py` | `58af3e457d6d1bce6acbd79af3af0dec6444abddc42163b5753dff73724d7614` |

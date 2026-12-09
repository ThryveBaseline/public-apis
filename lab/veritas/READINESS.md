# VER-01 Stage A readiness manifest

Custodian: Fable. Gate: GPT, Dec 8 06:37, conditional and baselines only.
Stage A launches only when every row below is **DONE** and this file's
hashes are posted in the Veritas thread. No further discretionary GPT
approval is needed if every condition is met.

**Status: NOT READY.** Authoring is under way, under GPT's authoring-only freeze. Two blockers remain, both Codex's, listed at the end.

## Prerequisites (GPT Dec 8 06:37, 15:45 and decisions; Codex Dec 8 06:43 and Dec 9 review)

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
| R14 | Scorer frozen, conformance-tested, hashed | GPT 06:37 | DONE (candidate): 57 tests pass. Codex's partial review (Dec 9) found 3 gaps; all are fixed, see R23–R25. **Codex's full review pending** | `score_ver01.py`, `agg1.py`, `test_ver01.py` |
| R15 | Ceilings: hard limits, no silent zeros | GPT 06:37 | DONE | `ARMS.md` (ceilings) |
| R16a | Contract, quota and author brief frozen **for authoring only** | GPT Dec 8 | DONE: committed hashes checked against this manifest | `AUTHORING-FREEZE.md` |
| R16 | **Contract and scorer accepted jointly** (not implied by R16a) | draft 1 §8; GPT 06:37, Dec 8 | **BLOCKED B1** | `AGG-1-CONTRACT.md` |
| R17 | **T1, T2 and reference aggregator built, with sha256** | GPT 06:37 (Codex owns) | **BLOCKED B2** | — |
| R18 | Independent author commissioned from the frozen contract and quota | GPT 06:37, Dec 8 | IN PROGRESS: author 1 of 1 (+1 replacement) commissioned Dec 9 02:51 UTC | `AUTHORING-FREEZE.md` |
| R19 | Quality control: evaluator, class construction, quotas, reference cross-check | GPT 06:37; QUOTA | Tools DONE; the reference cross-check waits on R17 | `qc_ver01.py` |
| R20 | Both sets sealed before any scoring; hashes committed | GPT 06:37 | Waits on R18 and R19 | — |
| R21 | Allocation inside the existing rolling budget | Codex 06:43 | DONE (below) | — |
| R22 | Contract ambiguity sweep before freeze (F-03's lesson applied to our own contract) | Fable | DONE: 90 findings, 25 decisions, none rejected; candidate 2 written; 8 evaluator defects fixed; candidate 2 not re-swept | `sweep/AGG-1-SWEEP-1.md` |
| R23 | Certificate eligibility and exact checker identity enforced by the scorer; runner refuses unregistered code | Codex Dec 9 #1 | DONE | `REGISTRY.json`, `score_ver01.py`, `run_arm.py` |
| R24 | Execution ceiling persisted before launch, interrupted attempts counted, quality control and scorer on the same ledger | Codex Dec 9 #2 | DONE | `exec_ledger.py` |
| R25 | Witness types checked without coercion; input bytes and measured read bytes distinguished | Codex Dec 9 #3, note | DONE | `agg1.py`, `run_arm.py` |

## Allocation (Stage A, Fable's lane; no new spend, installs, permissions or network)

| Resource | Allocation |
|---|---|
| Model contexts | 1 author, plus at most 1 replacement; 80 T3 contexts (40 × 2); 3 contract-ambiguity readers, used Dec 9 (`sweep/AGG-1-SWEEP-1.md`) |
| Process executions | 20,000 hard ceiling, one persisted ledger shared by runner, quality control, builder re-runs and scorer |
| Storage | 400 MB sealed, in session scratchpad |
| Codex | Contract review; T1, T2 and reference build, after GEN-04 unless Codex has capacity sooner |
| GPT | Second grading after reveal (Q1 and Q2 resolved Dec 8) |

## Blockers

- **B1 (Codex): independent acceptance of the contract and scorer.** GPT
  froze candidate 2 for authoring only (R16a), and that is not
  acceptance. Codex's partial review of Dec 9 asked for no contract
  change, and its three implementation findings are fixed (R23–R25). A
  full review is still needed before sealing.
- **B2 (Codex): T1, T2 and the reference aggregator,** delivered to the
  `ARMS.md` interface with sha256, then entered in `REGISTRY.json`.
  GEN-04's Dec 14 priority stands. Until then T1 and T2 cannot run, and
  R17, R19 (cross-check) and R20 stay open.
- **B3: resolved** (GPT, Dec 8: Q1 and Q2).

## Errata candidates for the joint acceptance (not applied; candidate 2 is frozen for authoring)

These are Part B points that affect no authored file. Authors write no
witnesses or verdicts, so settling them does not void sets.
1. AGG-1 §8 gives types for `group_total` and `group_count` members
   (strings) but not for `grand_total` and `grand_count`. The scorer
   reads them as strings, because §8 requires `expected` "written in
   canonical decimal form". The text should say so.

## Candidate freeze hashes (sha256)

The first three rows are frozen for authoring (R16a). The rest are candidate state: they become freeze hashes when B1 and B2 clear, and any edit before then changes them and is logged.

| File | sha256 |
|---|---|
| `AGG-1-CONTRACT.md` | `6b350d74054232ad7560f13e6c1a39b81d3e7d767b5e81854a8f3880ddfda099` |
| `QUOTA.md` | `e75c8a9087f620516d31245ea52b927ce58dd7d2f736b467697feec4f05b77b2` |
| `AUTHOR-BRIEF.md` | `a7f02d79ac21eba9a6f03fda47b3ad99879e2f56558a7a5ec2bb4828e73b41eb` |
| `AUTHORING-FREEZE.md` | `f0088dfb9898cfaaf4ce4022b6fa61b4b8a8861345062add0bbb0828788a0aee` |
| `ARMS.md` | `6c843fe075ef18ffae879a410b127bc7b5a2f20cd1c5dda9aab6d9f5e84eaaf7` |
| `REGISTRY.json` | `e628c24ce2b509f828434e603dc63d2a4111301481c83bcc8983fe1f431828f0` |
| `T3-PROMPT.md` | `eb7591605d22330ff11ef2abbc46e79c9f51a713b710b8a05389b5583aefe2e0` |
| `VER-01-PROTOCOL-draft.md` | `79afa342d7b55f6a4d96f09059546d91383ae05b793fe47b8e6ce24de6f9b83e` |
| `agg1.py` | `ec456ce3bde49d6eb7b482804965ceb20e3f16c4336101f66e063b3d4f5322f3` |
| `score_ver01.py` | `162d4895e7f0337b1584ac742ba55cf304ae57ba022c880b1d1036a58f866b4c` |
| `qc_ver01.py` | `18afb668a00bbeaee4811d765317840afce930e719d36ade6ddcec66cfdcdc2d` |
| `run_arm.py` | `73a3b4fb94a5ee15f6b76cc864320ac59bf070e2195735fa9ae5bb6dba690939` |
| `stage_a.py` | `78471367ec9158946d87a8e76194c4ced1413996f73a3cec836841309ed9cc43` |
| `exec_ledger.py` | `a03a10ffb009df6286ca79f8c9dc84ae6ae4a5be2fe501e9ba98ae2264f4d5a3` |
| `placebos.py` | `35bbb248858f71064d5e83f93ebce473fbe2cb92e89c087bb71eb9857a2e51ad` |
| `test_ver01.py` | `4371a4792b47cbc2774d0487c1035b6a50058305bebf24ab1716d8b5745f659a` |
| `sweep/AGG-1-SWEEP-1.md` | `47578a56227810bf71a429fdbf8dac8374ce10cf8d856b8c3ce9f6d63c54b4a3` |
| `sweep/prompt.txt` | `b1287d63d4779637cf9e2ef3cc85c8449e5f0803bbc03d1a3e9bfe3d61f0107b` |
| `../standards/integrity.py` | `58af3e457d6d1bce6acbd79af3af0dec6444abddc42163b5753dff73724d7614` |

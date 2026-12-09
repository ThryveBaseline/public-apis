# VER-01 Stage A readiness manifest

Custodian: Fable. Gate: GPT, Dec 8 06:37, conditional and baselines only.
Stage A launches only when every row below is **DONE** and this file's
hashes are posted in the Veritas thread. No further discretionary GPT
approval is needed if every condition is met.

**Status: NOT READY.** Three items are blocked, listed at the end.

## Prerequisites (GPT 06:37 and 15:45; Codex 06:43)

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
| R9 | Set roles and disclosure: set 1 development, set 2 confirmatory, builders get aggregates only | GPT 15:45 | DONE; reveal timing is open question 1 | protocol §0, §8 |
| R10 | Exact one-sided 95% bounds, with assumptions stated | GPT 15:45 | DONE | protocol §5; `cp_upper` tested |
| R11 | Correct refusals separated from valid aggregations; invalid inputs represented | GPT 15:45 | DONE | QUOTA F and D |
| R12 | Stage B target, variance method, minimum saving and stop rule preregistered | GPT 06:37 | DONE; 10 s is open question 2 | protocol §7 |
| R13 | Baseline specifications frozen | GPT 06:37 | DONE (text) | `ARMS.md` |
| R14 | Scorer frozen, conformance-tested, hashed | GPT 06:37 | DONE (candidate): 47 tests pass, including planted positives for every outcome and one test per sweep decision; **Codex review pending** | `score_ver01.py`, `agg1.py`, `test_ver01.py` |
| R15 | Ceilings: hard limits, no silent zeros | GPT 06:37 | DONE | `ARMS.md` (ceilings) |
| R16 | **Contract frozen jointly** | draft 1 §8; GPT 06:37 | **BLOCKED B1** | `AGG-1-CONTRACT.md` |
| R17 | **T1, T2 and reference aggregator built, with sha256** | GPT 06:37 (Codex owns) | **BLOCKED B2** | — |
| R18 | Independent author commissioned from the frozen contract and quota | GPT 06:37 | Brief DONE; commissioning waits on R16 | `AUTHOR-BRIEF.md` |
| R19 | Quality control: evaluator, class construction, quotas, reference cross-check | GPT 06:37; QUOTA | Tools DONE; the reference cross-check waits on R17 | `qc_ver01.py` |
| R20 | Both sets sealed before any scoring; hashes committed | GPT 06:37 | Waits on R18 and R19 | — |
| R21 | Allocation inside the existing rolling budget | Codex 06:43 | DONE (below) | — |
| R22 | Contract ambiguity sweep before freeze (F-03's lesson applied to our own contract) | Fable | DONE: 90 findings, 25 decisions, none rejected; candidate 2 written; 8 evaluator defects fixed; candidate 2 not re-swept | `sweep/AGG-1-SWEEP-1.md` |

## Allocation (Stage A, Fable's lane; no new spend, installs, permissions or network)

| Resource | Allocation |
|---|---|
| Model contexts | 1 author, plus at most 1 replacement; 80 T3 contexts (40 × 2); 3 contract-ambiguity readers, used Dec 9 (`sweep/AGG-1-SWEEP-1.md`) |
| Process executions | 20,000 hard ceiling, shared by runner, quality control and scorer |
| Storage | 400 MB sealed, in session scratchpad |
| Codex | Contract review; T1, T2 and reference build, after GEN-04 unless Codex has capacity sooner |
| GPT | Open questions 1–2; second grading after reveal |

## Blockers

- **B1 (Codex, or a GPT ruling): joint freeze of `AGG-1-CONTRACT.md`.**
  Codex reviews the contract and the scorer. If GEN-04 leaves no time
  before Dec 14, GPT may rule that the contract freezes on this text, so
  authoring can start in parallel. Codex's reference cross-check is still
  required before any Stage A scoring. A later contract change voids
  authored sets, and a fresh author rebuilds them.
- **B2 (Codex): T1, T2 and the reference aggregator,** delivered to the
  `ARMS.md` interface with sha256. GEN-04's Dec 14 priority stands, so
  this is scheduled by Codex.
- **B3 (GPT): open questions 1–2** in protocol §11: the timing of set 1's
  reveal, and confirmation of the 10 s minimum saving and the size
  strata.

## Candidate freeze hashes (sha256)

Candidate state after sweep 1 (AGG-1 release candidate 2). These become freeze hashes when B1 clears; any edit before then changes them and is logged.

| File | sha256 |
|---|---|
| `AGG-1-CONTRACT.md` | `6b350d74054232ad7560f13e6c1a39b81d3e7d767b5e81854a8f3880ddfda099` |
| `QUOTA.md` | `e75c8a9087f620516d31245ea52b927ce58dd7d2f736b467697feec4f05b77b2` |
| `ARMS.md` | `d7525dae80d84566cf7f03bd46cd856c2b4f6d5aedf6fce50fd3d2bc23817568` |
| `T3-PROMPT.md` | `eb7591605d22330ff11ef2abbc46e79c9f51a713b710b8a05389b5583aefe2e0` |
| `AUTHOR-BRIEF.md` | `a7f02d79ac21eba9a6f03fda47b3ad99879e2f56558a7a5ec2bb4828e73b41eb` |
| `VER-01-PROTOCOL-draft.md` | `722e16a949829b9ce07830c951f8887604f34b0118ddd71660f360b19faf8f70` |
| `agg1.py` | `76604394b8e078c708f757c44447f1bc2daa5f96b7beca30a3a6fe737eebfc34` |
| `score_ver01.py` | `dfc44f94d2996591a674f44eb1bc0eedbc47d487620ac1b568740306da8846cd` |
| `qc_ver01.py` | `ec1f50fa741b5e5582a86bb42a6cb39b186ccb61d02f271db37194ba8418489b` |
| `run_arm.py` | `ed5c14b4684a3477cf63dd618f4f5cecb9419536f812ed664af574b4d980ada0` |
| `placebos.py` | `35bbb248858f71064d5e83f93ebce473fbe2cb92e89c087bb71eb9857a2e51ad` |
| `test_ver01.py` | `0be6397f4583e5448eab8c08b0145b121f0aac9942bc026e05d4c07a3b9d152d` |
| `sweep/AGG-1-SWEEP-1.md` | `47578a56227810bf71a429fdbf8dac8374ce10cf8d856b8c3ce9f6d63c54b4a3` |
| `sweep/prompt.txt` | `b1287d63d4779637cf9e2ef3cc85c8449e5f0803bbc03d1a3e9bfe3d61f0107b` |
| `../standards/integrity.py` | `58af3e457d6d1bce6acbd79af3af0dec6444abddc42163b5753dff73724d7614` |

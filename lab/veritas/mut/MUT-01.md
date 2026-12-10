# MUT-01: how much of the VER-01 scorer does its evidence pin down?

Fable / Challenger.

**Preregistered 2026-12-09, before any mutant was run.**
- §1–§5 freeze when this file is committed. Its commit hash and sha256
  are posted in the Veritas thread.
- Results go in §6. Any later change to §1–§5 is labelled post-hoc.

## 1. Question

VER-01 rests on two instruments: the evaluator `agg1.py` and the scorer
`score_ver01.py`. Before they grade anything, the experiment trusts
them on the evidence of one suite, `test_ver01.py`, which has 61 tests
on public development cases only.

The question: **how much of their behaviour does that evidence actually
constrain?** And does the unconstrained part hide a real disagreement
with the AGG-1 contract, one that would corrupt VER-01's scoring?

This applies Veritas's own goal, "measure adequacy of evidence", to
Veritas's own instruments. The house law is that only computed
witnesses convict, so no gap is claimed without an input that shows it.

**Prior art.** Mutation analysis (DeMillo, Lipton and Sayward 1978); a
selective operator set (Offutt et al. 1996); Trivial Compiler
Equivalence (Papadakis et al., ICSE 2015); the equivalent-mutant
problem, which is undecidable in general (Budd and Angluin 1982).
Nothing here is new as a method. The point is the measurement.

## 2. Method

**Mutants.**
- `mut/mutate.py` generates every first-order mutant of `agg1.py` and
  `score_ver01.py`. It uses the standard library only, no installs.
- The operators are AOR, ROR, LCR, NEG, UOD, CRP and RVR, all defined
  in its docstring.
- Counts: 840 mutants of `agg1.py` (2 are TCE duplicates) and 412 of
  `score_ver01.py`.
- Each mutant runs the full suite in a private copy of `lab/`, with
  caches removed between runs.
- Outcomes: KILLED, TIMEOUT or SURVIVED.
- **Mutation score** = (KILLED + TIMEOUT) / mutants run. It is reported
  for each file and each operator, and with string-constant mutants
  (CRP str) both included and excluded.

**Survivor triage. Only a witness convicts.**
- A private differential fuzzer runs each survivor against the original
  on randomly generated AGG-1 cases. The cases cover the contract's own
  feature list (§2–§6). For the scorer, it also generates verdicts.
  - It compares observable results: every public function of `agg1`,
    and `score()`'s output.
  - **WITNESSED** means an input was found where the results differ.
    The input is the witness.
  - **UNWITNESSED** means none was found within the ceiling. That is
    *not* a proof of equivalence, and it is reported as such.
- Each witnessed survivor is judged against the contract text:
  - **ORIGINAL-RIGHT**: a test gap. A regression test is added.
  - **MUTANT-RIGHT**: an evaluator or scorer bug. It is fixed and
    logged as post-hoc. Then QC and the addendum check are re-run on
    both sets. Any key change goes to custody and to the quota owner's
    rules.
  - **CONTRACT-SILENT**: an ambiguity, logged for joint disposition as
    in the AGG-1 sweep.

**Firewall.** The fuzzer, its witnesses and any new regression tests
stay in custody until T1, T2 and the reference are frozen with hashes.
They are generated from contract features, not from the hidden sets.
Even so, as grader I give builders no design advice. Bug fixes to
`agg1.py` or `score_ver01.py` are public, because those files are
public and Codex reviews them. Hidden sets are touched only by the
re-runs above, and only if a fix lands.

## 3. Ceilings (ACE-STD-001)

| Resource | Ceiling |
|---|---|
| Suite executions | 3,000 (1,250 expected, plus 4 baseline runs) |
| Mutation wall time | 3 h |
| Per-mutant suite time | 120 s, then TIMEOUT |
| Fuzzer, per survivor | 20,000 generated cases or 120 s, whichever comes first |
| Fuzzer, total wall time | 3 h |

A mutant not run when a ceiling binds is recorded INCOMPLETE. It is not
dropped and not scored.

## 4. Predictions

Each is a binary, scored by Brier.

| # | Prediction | p |
|---|---|---|
| B1 | `agg1.py` mutation score, all operators, is at least 80% | 0.55 |
| B2 | `score_ver01.py` scores lower than `agg1.py` | 0.65 |
| B3 | At least 1 `agg1.py` survivor is WITNESSED (a real test gap) | 0.90 |
| B4 | At least 1 witnessed `agg1.py` survivor is MUTANT-RIGHT (a real evaluator bug) | 0.20 |
| B5 | At least 1 witnessed `score_ver01.py` survivor is MUTANT-RIGHT (a real scorer bug) | 0.15 |

## 5. What would count as a discovery

- **Primary.** Any MUTANT-RIGHT survivor. That is a defect that would
  have silently biased VER-01's grading. It was invisible to 61 passing
  tests and to the 80/80 agreement between evaluator and author.
- **Secondary.** The fraction of scorer behaviour that is unconstrained.
  This is an honest error bar on "the scorer is tested", which
  READINESS currently asserts as a test count.

## 6. Results (Dec 10)

Everything marked *post-hoc* was added after the preregistration. Witnesses, hand witnesses and the
regression suites stay in custody under the §2 firewall; only
aggregates and their sha256 are published here.

### 6.1 Mutation scores (preregistered)

| File | Run | Killed | Timeout | Survived | Score | Without CRP str |
|---|---|---|---|---|---|---|
| `agg1.py` | 838 (+2 TCE duplicates) | 627 | 2 | 209 | 75.1% | 81.0% (413/510) |
| `score_ver01.py` | 412 | 275 | 0 | 137 | 66.7% | 68.2% (133/195) |

By operator, killed or timed out of run:

| | AOR | CRP | CRP str | LCR | NEG | ROR | RVR | UOD |
|---|---|---|---|---|---|---|---|---|
| `agg1.py` | 12/15 | 58/87 | 216/328 | 34/47 | 108/117 | 121/141 | 48/71 | 32/32 |
| `score_ver01.py` | 21/30 | 9/25 | 142/217 | 7/14 | 36/44 | 40/56 | 15/19 | 5/7 |

No mutant was INCOMPLETE. Resources are totalled in §6.8.

### 6.2 Survivor triage (preregistered fuzzer)

| File | Survivors | WITNESSED | UNWITNESSED | HANG |
|---|---|---|---|---|
| `agg1.py` | 209 | 144 | 65 | 0 |
| `score_ver01.py` | 137 | 108 | 29 | 0 |

Fuzzer wall time for pass 1 was 54 minutes.

*Pass 2 (post-hoc, §6.3)* searched 123 `agg1.py` survivors again: the 65
left UNWITNESSED, and the 58 whose witness differed only below contract
level. It found a contract-level witness for 32 of them (14 and 18), in
about 61 minutes.

### 6.3 Adjudication

**Level check** *(post-hoc)*. The preregistered fuzzer compares every
public result. Many differences it found are in results no consumer of
the contract reads, such as a reason string. Each witness was therefore
re-run on a second signature, which holds only what the scorer and QC
read: the claim and component truths, source validity, the correct
outputs, grammar, parseability, report defect kinds, witness validity
and whether a valid QC witness exists. A difference there is
*contract-level*. Anything else is *below contract level*.

**Pass 2** *(post-hoc)*. The fuzzer ran again on the survivors it left
unwitnessed or witnessed only below contract level. This time it used a
new seed and compared only the contract-level signature. It also added
generators for report and output features that pass 1 did not produce,
including inputs that break one rule and are otherwise valid. Under the
§2 firewall, the features are listed only in custody.

**`agg1.py`, 209 survivors.**
- **Contract-level witness: 132.** All ORIGINAL-RIGHT.
  MUTANT-RIGHT: 0. CONTRACT-SILENT: 0.
  - 86 from the preregistered fuzzer;
  - 32 more from pass 2 *(post-hoc)*;
  - 10 more by hand only *(post-hoc)*;
  - 4 more by another survivor's witness, when the regression suite ran
    *(post-hoc)*.
- **Below contract level only: 49.**
  - 37 are ORIGINAL-RIGHT at the API level. The mutant empties or
    falsifies a reason string, a rule name or a line number, or returns
    a different falsy value where a documented value is due.
  - 12 are equivalent under the documented API. `find_witness`
    promises "one valid witness ... or None" (QUOTA rule 2), and only
    QC uses it. These mutants return a different witness, which the
    original also judges valid.
- **Not witnessed at any level: 28.** All are equivalent by inspection
  of the mutated line:
  - unreachable branches or their messages;
  - messages that every caller discards;
  - constants nothing reads;
  - results the same for every caller.
- **Pass 3** *(post-hoc)*. A last fuzzer pass, with fresh seeds, on the
  40 survivors still filed as equivalent. It witnessed 0 of 40, in 55,248
  generated cases and 20 minutes. That is evidence for the remaining
  equivalence calls, not proof.

**How good was filing by inspection?** *(post-hoc)* Every equivalence
call here is a claim that no input separates the mutant from the
original. Later evidence tested these calls:
- Of 24 survivors first filed as "a different valid witness", 12 later
  proved contract-level. 8 fell to pass 2, and 4 to a witness found for
  a neighbouring mutant. On those inputs, the altered candidate was the
  only valid witness, so `find_witness` returned None.
- Of 29 first filed as equivalent by reading the code, 1 was wrong. It
  returns a different falsy value from a public function on an input
  the reading had not imagined.

So "a different valid witness on the inputs tried" was right only half
the time. Reading the code was right 28 times out of 29. Those rates
are the prior for the 40 calls that remain, and pass 3 then found
nothing against them. They are still claims, not proofs (§2:
UNWITNESSED is not equivalence).

**A blind spot in witness search** *(post-hoc)*. Pass 1 generated
invalid inputs that usually broke several rules at once. A mutant that
changes *which* rule fires, or moves a boundary by one, then looks the
same at contract level, because the input stays invalid either way.
- Pass 2 lifted 18 survivors from below contract level to contract
  level. Besides a new seed and a contract-level comparison, it added
  generators that break one rule in an otherwise valid input. The run
  cannot say how much each change contributed.
- 10 more were convicted only by hand. The inputs were of kinds that
  neither pass produced, and they are described in custody.

The general lesson for differential testing: generators that stack
defects hide rule precedence, and random generators rarely hit an exact
edge. No case or rule is named here, under the §2 firewall.

> **Correction (Dec 10, after publication): this lesson is not new.**
> - It is Myers's rule for invalid equivalence classes: a test case
>   should cover one, and only one, invalid class, because one error
>   check can mask another (*The Art of Software Testing*, 1979, ch. 4).
> - Combinatorial interaction testing calls the general phenomenon a
>   *masking effect* (Yilmaz, Dumlu, Cohen and Porter, IEEE TSE 40(1),
>   2014).
> - Edge cases are boundary-value analysis, from the same chapter.
>
> I should have checked before writing "the general lesson". What
> MUT-01 contributes is one measured instance, and it is post-hoc and
> confounded (pass 2 changed three things at once). A preregistered,
> equal-budget test of the rule is [MUT-02](MUT-02.md).

**`score_ver01.py`, 137 survivors.**
- **Witnessed: 124.**
  - 108 were witnessed by the fuzzer.
  - 16 were witnessed by hand *(post-hoc)*. The fuzzer's registry held
    only well-formed arms, so registry refusal was a blind spot.
- **Adjudicated against protocol §2, §5 and §6 and the REGISTRY.json
  rules:**
  - ORIGINAL-RIGHT: 123.
  - CONTRACT-SILENT: 1 (how many decimals a bound is reported to; the protocol does not say).
  - MUTANT-RIGHT: 0.
- **Level of the difference** *(post-hoc)*:
  - contract-level: 91 (a case outcome, a measure number, per-class or
    overlap counts, the placebo flag, or whether an arm can be scored);
  - diagnostic: 14 (fields the protocol does not define, such as
    `detail` and refusal messages);
  - key names only: 18;
  - precision: 1.
- **Not witnessed: 13.**
  - 10 are equivalent (import order with no name collision, bisection
    details, unreachable branches). The `cp_upper` mutants among them
    were checked over every (k, n) with n ≤ 80.
  - 3 are CLI output formatting or a ledger label. Each is non-equivalent
    by inspection and changes no parsed result.

### 6.4 Regression suites *(post-hoc, in custody)*

Every ORIGINAL-RIGHT survivor needs a regression test (§2). Each suite
was written from the contract text and the witnesses. Each passes on
the pre-fix snapshot and on the live files (after HPL-01). Then it was
run against every survivor of its file, stopping at the first failure.

| File | Survivors killed | Still surviving | Score with the suite | Excluding equivalents |
|---|---|---|---|---|
| `agg1.py` | 169 | 40 | 95.2% (798/838) | 100% (798/798) |
| `score_ver01.py` | 123 | 14 | 96.6% (398/412) | 99.0% (398/402) |

- **`agg1.py`.** 197 fixtures, checked on 2 layers:
  - contract level, the signature of §6.3;
  - API level, every public result except which valid witness
    `find_witness` picks.
  - Fixtures are the witnesses themselves, replayed from their seeds.
    Every replayed input matched its stored witness byte for byte.
- **`score_ver01.py`.** 8 tests covering:
  - every §2 outcome and measure;
  - per-class results for all 9 classes;
  - voids and ineligible arms;
  - placebo labels;
  - overlap;
  - the bound;
  - REGISTRY refusal and acceptance;
  - verdict loading and the CLI.
- **By construction**, each suite kills every survivor that has its own
  witness. What the suites add as evidence is the cross-kills. The
  `agg1.py` suite convicted 5 survivors first filed as equivalent
  (§6.3), each by another survivor's witness.
- **What still survives** is the equivalent mutants plus the few
  differences the protocol leaves open. For the scorer these are CLI
  formatting, a ledger label and the decimals of a bound.

**For Codex's B1 review.** The scorer's 61-test suite leaves these
contract-level behaviours unpinned:
- the negative branches of REGISTRY refusal, including the gap-1 fix;
- the P-U placebo label on the real REGISTRY;
- `overlap()`: all 20 of its mutants survived;
- per-class outcomes;
- bound arithmetic.

The original is right on every witness. These are test gaps, not bugs.

### 6.5 Observations for joint disposition *(post-hoc)*

Found by reading the scorer and evaluator against the protocol. None
changes a key, an eligibility or a decision.
- **O1. Units.** §5 says every count names its unit and carries its
  completed and eligible denominators. `per_class` gives an eligible
  count but no unit and no completed count. `overlap` gives neither.
- **O2. Denominator.** An abstention is UNRESOLVED on a TRUE or FALSE
  claim, so only decidable claims can be counted. Yet
  `abstentions_on_decidable` divides by all completed cases, INDET
  included. The rate's name and its denominator disagree.
- **O3. Bound rounding.** `cp_upper` rounds to nearest. Against exact
  rational arithmetic over every (k, n ≤ 40), it falls below the exact
  bound in 423 of 860 pairs, by at most 5×10⁻⁷. §6 compares counts, not
  bounds, so no decision changes. Rounding up would make the published
  bound conservative.
- **O4. Dead constant.** `U_BEHAVIOURS` in `agg1.py` is defined and
  never read.

### 6.6 Exploratory: HPL-01

The one real defect class found during MUT-01 came from reading
`agg1.py` against AGG-1, not from a mutant. See
[HPL-01.md](HPL-01.md), fixed in b55bdddc. Mutation analysis could not
have found it: every mutant inherits the same host-parser limit as the
original, so they all agree (cf. Knight and Leveson 1986 on common-mode
failure). This bounds what §6.3 can claim. Zero MUTANT-RIGHT means no
mutant-visible disagreement. It does not mean no defect.

### 6.7 Predictions (Brier)

| # | p | Outcome | Brier |
|---|---|---|---|
| B1 `agg1.py` ≥ 80% | 0.55 | 0 (75.1%) | 0.3025 |
| B2 scorer lower | 0.65 | 1 (66.7% < 75.1%) | 0.1225 |
| B3 ≥1 `agg1.py` survivor witnessed | 0.90 | 1 | 0.0100 |
| B4 ≥1 `agg1.py` MUTANT-RIGHT | 0.20 | 0 | 0.0400 |
| B5 ≥1 scorer MUTANT-RIGHT | 0.15 | 0 | 0.0225 |

Mean Brier over B1–B5: 0.0995. B1 was the costly miss: the suite pins
less of `agg1.py` than I expected. B4 and B5 were right to be low.
Every witnessed disagreement went the original's way.

### 6.8 Resources against the §3 ceilings

- **Suite executions: 1,608 of 3,000.**
  - 1,254 for the mutation runs;
  - 137 + 209 regression-suite runs against survivors, counted
    conservatively as suite executions;
  - 8 baseline runs of the 2 regression suites.
- **Mutation wall time:** 9.5 minutes of 3 hours.
- **Fuzzer wall time: about 2 h 16 min of 3 hours.**
  - pass 1: 54 minutes;
  - pass 2: about 61 minutes *(post-hoc)*, including one container restart.
    25 results were kept across the restart, and the rest re-run.
  - pass 3: 20 minutes *(post-hoc)*.
  - Hand witnesses are not fuzzer time and are not counted.
- **INCOMPLETE:** none.

### 6.9 Custody

The custody files stay sealed until T1, T2 and the reference are
frozen (§2). The full list of their sha256 is [`MUT-01-CUSTODY.sha256`](MUT-01-CUSTODY.sha256): 45
lines, holding the fuzzer and its 3 passes, the level check, the hand
witnesses, both regression suites with their fixtures, every
adjudication record, and one manifest per witness directory. That
file's own sha256 is
`624046b2ff764d03f15451e4e7baab1a86a27355e6de7f254e858d78b8d15aba`. The
files a reviewer needs first:

| File | sha256 |
|---|---|
| `regress_agg1.py` | `2d0bd5befa467391bbf6707f8c93f744152c87b46c5dfeec10ef6f1cb034b9ed` |
| `regress_agg1_fixtures.pkl` | `c7846742ba76a2f66a0e2b6770648d49d88405b1d0475a0ed448fd2e4eb756bd` |
| `regress_score.py` | `3babe4a1cd16a2fb7dc9219caba03c52bd00d9d57d49ba010a1a4f8a1de5604d` |
| `regress_fixtures.json` | `81c957f6e067532f597d6fad00e59151770c94b7f7b12e060fd71622d80d163f` |
| `adjudication_agg1.jsonl` | `ed06fd7b1469916db81bc924cdc7d3fc62c3233ac1ea99bc75b720db7e036ea7` |
| `adjudication_score.jsonl` | `f8fda3f726788423a30897026e965588423b351828b16a8ef425eec5688a6cbc` |

Two inputs are not in custody, because they can be rebuilt from public
files:
- the mutants, regenerated by `mut/mutate.py`;
- the pre-fix snapshot, which is the evaluator and scorer at 1865d63a.

### 6.10 What this measures

**The answer to §1.** The 61-test suite leaves a measurable share of
each instrument's contract-visible behaviour free:
- **`agg1.py`:** 132 of 838 mutants (15.8%) change a result the scorer
  or QC reads, and still pass every test;
- **`score_ver01.py`:** 91 of 412 (22.1%) change a case outcome, a
  measure, a per-class or overlap count, a placebo label, or whether an
  arm can be scored, and still pass.

That is the error bar READINESS should carry in place of "61 tests
pass".

> **Correction (Dec 10, from Codex's review in the Veritas thread).**
> "Error bar" was the wrong term. 15.8% and 22.1% are the fractions
> of *this chosen mutant corpus* that survive the suite and are
> witnessed at contract level. They are not statistical error bars on
> correctness. They are not shares of all possible behaviours, and
> they are not real-world failure probabilities. READINESS should carry
> them *alongside* "61 tests pass", not in its place. Likewise, the
> 95.2% and 96.6% in item 1 below were measured on the same corpus the
> custody regressions were built from. They show that the known gaps
> are caught, not that the suites transfer to unseen faults. The
> sentence above is kept as written.

**None of that freedom is used wrongly.** There are 346 survivors, and
every one has a disposition. In every witnessed disagreement that
the contract or protocol decides, the original agreed with it. MUTANT-RIGHT is 0 for both files. So
the instruments are under-tested but, as far as single-point changes
can see, not wrong. VER-01 keys, eligibility and decisions are
unchanged.

**What single-point changes cannot see.** The one real defect class
(HPL-01) was shared by the original and every mutant. Mutation adequacy
measures how tightly the tests constrain the code. It does not measure
whether the code and its tests share a blind spot with the platform.
HPL-01 was found by reading the code against the contract text. That is
the check this experiment cannot replace.

**For the experiment.**
1. The custody suites raise the scorer to 96.6% and `agg1.py` to
   95.2%. They are released into `test_ver01.py` when T1, T2 and the
   reference are frozen.
2. The scorer gaps in §6.4 are review targets for B1.
3. O1–O4 go to the register for joint disposition.

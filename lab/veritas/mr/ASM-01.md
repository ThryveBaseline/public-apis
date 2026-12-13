# ASM-01: can verification capability be assembled?

**Status: design draft for review. Not registered, not frozen, not run.**
No reader has been called and no benchmark exists yet. Execution needs
the owner's decision, the gate owner's firewall ruling and the reviews
listed in §13. Written 2026-12-13 by the challenger's lab. It is a
study of the research extension (see `EXTENSION.md`) and touches nothing
in VER-01.

## 1. The question

HRZ-02 §18.8 had two readers from one vendor read the same 84 units
blind. They convicted the same five. In 118 paired units across three
paired reads, no conviction was reached by one read and not the other.
A second reader of the same kind was accumulation: more cost, nothing
new. The complementarity this series has measured so far lies between
kinds of check. Blind readers convicted 6% to 15% of units that every
mechanical probe had passed.

The owner's question is whether a verifier can be built that knows how
to assemble different capabilities, as opposed to one that asks more
models for an opinion. That splits into five questions that data can
answer:

| # | Question | Section |
|---|---|---|
| Q1 | Do model families find different consequential defects, beyond what re-running one model finds? | H1, H6 |
| Q2 | Does changing the method (prompt, representation, tools, reasoning procedure) create more diversity than changing the model? | H2 |
| Q3 | Can the most complementary combination be predicted before it is run? | H4 |
| Q4 | Does choosing capabilities by what they add beat accumulating reviews, at equal cost? | H5 |
| Q5 | What does each capability add per token, per second and per unit of money, given what has already run? | §8 |

Deterministic instruments are in the design as capabilities of their
own kind, with the same measures and the same cost accounting as the
readers. They are not a baseline.

This is not a ranking of models. No table in the results will order
models by a single score. The unit of analysis is the pair and the set.

## 2. What is already known

The five questions are not new in general. The table lists the work
this design leans on. Entries marked † were found in a literature
search on 2026-12-13 and are known to the challenger from search
summaries only; the full texts were not reachable from this lab and
have not been read. Entries without a mark are older work cited from
memory and not re-checked. Both kinds need checking by a reviewer
before any of this is quoted elsewhere.

| Topic | Source | What it says, as far as known | Bearing here |
|---|---|---|---|
| Diversity measures | Kuncheva and Whitaker, 2003 † | Ten measures (Q statistic, correlation, disagreement, double fault and others) give similar pictures, and none reliably predicts the gain of an ensemble | Do not trust one diversity number. H4 tests prediction directly |
| Error consistency | Geirhos, Meding and Wichmann, 2020 † | Cohen's kappa on errors: do two deciders fail on the same items beyond what their accuracies imply | The chance-corrected overlap measure of §7 |
| Similar mistakes in language models | Goel and others, 2025 † | A chance-adjusted similarity of mistakes; judges favour models that err like them; more capable models err more alike | Agreement between strong models is weak evidence. Motivates H6 |
| Correlated errors at scale | Kim, Garg, Peng and Garg, 2025 † | Across some 350 models, two models that are both wrong agree far more than chance; same vendor and higher accuracy raise the correlation | Family is expected to matter, and to matter less than hoped |
| Independent versions fail together | Knight and Leveson, 1986 †; Eckhardt and Lee, 1985 | Independently written program versions fail on the same inputs more than independence predicts | The classical form of the shared horizon |
| Forced diversity | Littlewood and Miller, 1989 † | If the methods differ by design, failures can be negatively correlated, better than independence | The theoretical case for Q2: vary the method on purpose |
| The same, with coding agents | Ron, Baudry and Monperrus, 2026 †; a 2026 study of failure independence in generated code † | Agent-written versions fail together; voting still helps; ensembles realise under half of the gain independence would give, less within one model | Cross-model beats same-model for generated code. Not shown for verification |
| Prompt against model | "Diverse LLMs or diverse question interpretations?", 2025 †; Dipper, 2025 † | On yes/no question answering, varying the interpretation of the question helped more than varying the model | Q2 has one answer in another task. It is open here |
| Selecting by contribution | "Don't always pick the highest-performing model", 2026 †; "Wisdom and delusion of LLM ensembles", 2025 † | With correlated errors, what a model adds matters more than its accuracy; diversity-based selection captured most of the possible gain in code generation | H4 and H5 in another task. This design tests them for verification |
| Predicting correlated failure | "Inferred generative-process diversity predicts correlated failure", 2026 † | A measure of how models were made predicts how alike they fail | A candidate predictor for H4 |
| Reviews by several models | A 2026 case study of code review †; two 2025 studies of vulnerability detection †; a 2026 comparison of code-review models † | Reviews from different families recovered defects one model missed; one comparison found a smaller model ahead of a larger one at a third of the cost | Encouraging, single-site, and without exact truth for what all missed |
| Equivalent changes | Tian and others, 2024 † | Language models judged 3,302 pairs of original and changed code for equivalence | Closest benchmark task. Java, public, likely seen in training |
| Estimating what reviewers missed | Briand and others, 2000 †; El Emam and Laitenberger, 2001 † | Capture-recapture on inspectors' findings; sensitive to the number of inspectors and to dependence among them | Why §18.8's two-read estimate is not trusted, and why truth here is exact |
| Differential testing | McKeeman, 1998 | Run two implementations on the same inputs and look for a difference | Instrument D1 |
| Cheap proof of equivalence | Papadakis and others, 2015 | Compiling both versions and comparing the output removes many equivalent changes | Instrument D4 |
| Portfolios and routing | Rice, 1976; Huberman, Lukose and Hogg, 1997; Xu and others, 2008 (SATzilla); Chen, Zaharia and Zou, 2023 †; Ong and others, 2024 † | Choose the solver or model per instance from cheap features; cascade from cheap to costly | The assembly policies of §7 |
| Greedy selection | Nemhauser, Wolsey and Fisher, 1978 | Greedy choice is near-optimal when gains diminish | The selection rule |
| Diversity against ability | Hong and Page, 2004; Thompson's critique, 2014 | A disputed claim that diverse groups beat able ones | A caution against assuming the answer |

**What this design adds, and what it does not claim.** Most of the
work above scores answers and combines them by voting. Verification
with computed witnesses is a different game. A conviction is a
counterexample that a machine re-runs, so findings combine by union,
one finder is enough, and a wrong accusation is filtered at no cost to
correctness. What limits such a system is shared misses, not shared
wrong answers. The design therefore differs from the work above in
four ways, none of which is a claim of being first:

1. Truth is exact for every unit, including those nobody flags, so
   shared blind spots are counted and not estimated.
2. Every pair is compared against the same model read twice, so
   "different" means more different than a re-run.
3. Deterministic instruments and readers sit in one portfolio under
   one cost-aware selection rule.
4. An instrument contract and an integrity battery are fixed before
   any model is compared, so that a difference is first tested as a
   property of the instrument.

## 3. Lessons carried in from HRZ-02

| Lesson | Where it came from | What the design does |
|---|---|---|
| Agreement is not completeness | §18.8: Chapman's estimate was 5.0 ± 0 | Exact truth by enumeration (§4) |
| A pair needs a noise floor | §19.D.9 | Each model reads twice under the base protocol (§5) |
| The ranking can belong to the scoring rule | §18.8: three rules, three orders | Harm has one mechanical definition; every result is reported under three pre-declared rules and reversals are flagged (§6) |
| Controls chosen by one reader favour its kind | §18.8, limits | Units and truth are made mechanically, by no reader (§4) |
| Cost depends on the currency and the harness | §19.D.11; the other researcher's result | Every cost in three currencies, with the idle baseline measured per harness (§8) |
| A brief tuned on one model is part of the instrument | §19.D.7 | The brief is qualified on every family on development units before the confirmatory read (§9) |

## 4. The benchmark

**Separate by construction.** Two small new programs, each with a
short written contract. They share no code, rule, sentence, data
shape or object with AGG-1 or with any unit, probe, relation or
instrument of VER-01 or of this extension. Excluded outright:
aggregation, tabular input, reports, certificates and witnesses as
program objects. The gate owner reviews both programs and contracts
for the firewall before any unit is made (§11). Nothing from custody is
reused except generic tooling (hashing, sealing, the tripwire).

**Two authors.** Program P1 is written by the challenger's lab and P2
by Codex's lab, each reviewed by the other for an unclear contract
before the freeze. A reader may find code from its own family easier.
With two authors that becomes a measured interaction (author family by
reader family) and not a hidden bias.

**A bounded domain.** Each contract states a finite set of permitted
inputs, at most about 200,000 per program. The program is a pure
function of its input.

**One definition of harm.** A unit is the program with one mechanical
change. It is harmful if its output differs from the original's on at
least one permitted input, and harmless otherwise. There is no second
notion of harm for a judge to interpret. This removes the line that
the two readers of §18.8 drew in different places.

**Exact truth.** Every unit is run against the original on every
permitted input. That gives, for each unit, harmful or harmless with
certainty, and its radius: the share of permitted inputs on which it
differs. No reader takes part in making truth.

**Units are made mechanically.** A script applies standard change
operators to the syntax tree: comparison and arithmetic operators,
constants shifted by one, boundaries moved, conditions negated or
removed, statements deleted, same-typed names swapped, minimum and
maximum exchanged, indices shifted. The whole pool is classified by
enumeration and sorted into strata:

| Stratum | Definition | Why it is there |
|---|---|---|
| E | Harmless: no permitted input differs | Measures false accusation and the ability to acquit |
| W | Harmful, radius at least 1 in 100 | Any working check finds these. Positive controls |
| M | Harmful, radius between 1 in 10,000 and 1 in 100 | Random testing finds some |
| N | Harmful, radius under 1 in 10,000 ("needles") | Random testing at an affordable budget mostly misses these. Reasoning has to earn its place here |

**Sizes.** 32 development units (16 per program) for qualification and
64 confirmatory units (32 per program), drawn from the strata by a
seeded script. The mix across strata is fixed at the freeze, sealed,
and not in this document. Every reader is told only that both kinds
occur. If qualification shows that a reader loses nothing at a larger
pack, the confirmatory set grows to 96 at no extra call.

**Enumerable on purpose.** On a domain this small, brute force finds
everything. That is the price of exact truth. Real programs cannot be
enumerated, so every deterministic instrument that competes is capped
at a budget far below the domain (§5), and enumeration is reported
separately as the ceiling with its compute cost.

**Contamination.** The programs are new and are not published until
every read is frozen. Each carries a marker string so that later
models can be checked for having seen it.

## 5. The capabilities

Family labels: A is the vendor of the challenger's lab, B the vendor of
Codex's lab, C and D are two open-weight models hosted on the lab's
own shared hardware, one small and one large. Exact model identities,
versions, quantisation and sampler settings are recorded per read from
each provider's own response and kept with the raw outputs. One model
represents each family; which one is the owner's choice (§13).

**Deterministic instruments (zero reader tokens).**

| ID | Instrument | Needs the original? | Kind |
|---|---|---|---|
| D1 | Random differential testing at 100, 1,000 and 10,000 inputs | Yes | Black box, budgeted |
| D2 | An example suite written from the contract before any unit exists | Yes (expected outputs) | Black box, fixed |
| D3 | Relations between outputs that the contract implies (metamorphic) | No | Black box, no oracle |
| D4 | Static equivalence: same compiled code after normalisation | Yes | White box. It can only acquit |
| D5 | Does the example suite execute the changed code? | Yes | White box. A gate, not a detector |
| D6 | Enumeration of the whole domain | Yes | The ceiling. Reported apart |

**Readers: family by method.**

| Method | What the reader gets and does | Varies | Families |
|---|---|---|---|
| S0 | Contract, original, the changes as diffs. One answer, no tools: a verdict and, if harmful, one input as witness | Base protocol. Run twice per family for the floor | A, B, C, D |
| SF | As S0, with a different reasoning procedure: first try to prove the change harmless, then look for a counterexample where the proof fails | Prompt and reasoning method | A, B, C, D |
| SH | As S0, but the witness may be a short generator of up to 10,000 candidate inputs, which the judge runs under a compute cap | Reasoning directs computation | A, B, C, D |
| AG | An agent with a sandbox: it may write and run its own checks before answering | Tools | A, B (families with an agent harness) |

A fifth single-answer variant, a changed representation (both whole
programs side by side with no diff), is specified and held in reserve
for a second round. Sixteen single-answer reads and two agent reads
are the full first round. A minimal round drops SF.

**Negative controls.** Five trivial "readers" are scored beside the
real ones: always harmless, always harmful, random verdicts, verdict by
size of the change, and harmful with a random input as witness. A very
small local model may be added as a known-weak reader. If a real
reader does not beat these on the right measure, or the weak reader
looks competitive, the instrument is at fault before any model is.

## 6. Protocol and the instrument contract

**The judge.** For each "harmful" verdict the judge checks that the
witness is a permitted input, runs the original and the unit on it,
and convicts if the outputs differ. Nothing else convicts. Because
truth is exact, verdicts are also scored against truth, which HRZ-02
could not do.

**Three scoring rules, declared now.** Every comparison is reported
under all three. A conclusion that holds under one rule and reverses
under another is reported as a property of the rule.

| Rule | Counts |
|---|---|
| R1 Conviction | Harmful units with a witness the judge confirms |
| R2 Recognition | Verdicts against truth, reported as two numbers: harmful units called harmful, harmless units called harmless. Never one accuracy |
| R3 Precision of claims | Share of "harmful" verdicts that are true, and share that carry a working witness |

**The instrument contract**, frozen and hashed before any read, for
every reader alike:

- the exact bytes of every prompt, and of the answer parser;
- one strict parser and one lenient parser, both fixed in advance,
  with results under each;
- stop sequences, output-length limits and how a reasoning channel is
  handled, per family, with a truncation check on every answer;
- temperature, seeds where the provider has them, the retry rule and
  what counts as a failed call;
- how many units are shown per call, chosen per family by the
  qualification rule of §9 and bridged, not assumed;
- the raw answer of every call kept and hashed before parsing;
- the cost record: what the meter is, what an idle call costs on that
  harness, and the subtraction rule.

**The measurement integrity battery.** To be built with the
researcher who found the instrument-made gap between two models, and
run on every reader before any reader is compared:

1. Format canaries: units whose correct answer is fixed by the prompt
   itself, to test the parser and not the model.
2. Truncation and starvation: share of answers cut by a limit or a
   stop sequence, with the finish reason, per family.
3. Symmetric audit: a sample of accepted answers is re-read as
   carefully as the rejected ones.
4. Strict against lenient parser: any conclusion that changes between
   them is reported as parser-made.
5. Pack-size bridge: each family at its pack size against a smaller
   one on development units.
6. Trivial controls and the known-weak reader (§5).
7. Idle baseline and cost currency per harness.
8. **Scoring-rule invariance** (from HRZ-02 §18.8): does the order of
   two readers, or the gain of a pair, survive a change among R1, R2
   and R3? Proposed as a standing check of the battery.
9. Authorship: author family by reader family.
10. Position: detection by place in the pack.

A difference between readers is called a difference between models
only after the battery passes for both. Otherwise it is reported under
the instrument's name, as §19.D.7 did.

## 7. Measures

All on the confirmatory units, from one matrix: capability by unit,
with convicted or not, the verdict, and the cost.

**For a pair.** On the harmful units: found by both, by one only, by
the other only, by neither.

- *Assembly gain* g: the recall of the union minus the recall of the
  better member. It equals the smaller of the two "only" counts over
  the number of harmful units. A strong reader paired with a weak one
  whose finds it already has gains nothing, however much they disagree.
- *Error consistency*: Cohen's kappa on misses, which corrects the
  overlap for what two readers of those accuracies would share by
  chance.
- *Double miss*: the share of harmful units both miss.
- *Sole finds*: units convicted by exactly one capability of all that
  ran. This is the direct evidence of genuinely different defects, and
  each one is a computed witness.

**By type of pair.** The mean gain for four types: same model and
method, a second draw (the floor); same family, different method;
different family, same method; different kind (a reader with a
deterministic instrument). Q1 and Q2 are comparisons among these
means.

**For a set.** The recall of the union against the cost of the set,
for every set up to four members, and the order in which a greedy rule
adds members.

**Policies compared at equal cost** (Q4), chosen on one program and
scored on the other, in both directions:

| Policy | Rule |
|---|---|
| Accumulate | The best single reader, read again |
| Rank | The k readers with the best individual recall |
| Assemble | Greedy: add the capability with the largest estimated new convictions per unit of cost, given those already chosen |
| Route | Deterministic instruments first; send a unit to a reader only where the instruments' own outputs say they are blind (the gate of HRZ-02, rebuilt for this benchmark) |
| Hindsight | The best set of that cost, chosen with the answers. An upper bound, not a contender |

**Prediction** (Q3). Three predictors of a pair's gain on the held-out
program, none of which uses its truth: the gain measured on the other
program; disagreement between the two readers' verdicts on unlabeled
units, which needs no truth at all and is what a deployed system would
have; and metadata alone (same family or not, same method or not).

## 8. Economics

To be designed with the researcher working on the economics of
additional reasoning and computation. Proposed:

- **Three currencies, never merged.** Tokens as each harness reports
  them (input and output apart, and net of the idle baseline where one
  is measured); elapsed seconds; money, at dated published prices
  where a price exists, and processor or accelerator seconds for local
  models and instruments. A subscription is "no incremental spend" and
  is still given a shadow price.
- **Marginal detection value.** For a capability c and a set S already
  run: the convictions c adds among the units S left, with an interval.
- **Break-even value of a defect.** Cost of c divided by its marginal
  detection value: the next check is worth buying only if a missed
  defect costs more than this. It lets an owner decide without the lab
  inventing a value for a defect. For the second read of §18.8 it was
  at least 230,000 reported tokens per conviction, against 128,000 for
  the first read.
- **A stopping rule.** Stop adding checks when the upper bound of the
  best remaining marginal value falls below its price. Tested as part
  of the Assemble policy.
- **More reasoning, more computation.** D1's three budgets give the
  curve for computation. A matching curve for reasoning (one model at
  two levels of reasoning effort) is specified as an optional arm; it
  runs only on the owner's explicit instruction.
- A conclusion that reverses between currencies is reported as
  currency-dependent and left unresolved.

## 9. Hypotheses, and what would refute them

Let g be the assembly gain of §7 and n the number of harmful
confirmatory units. Intervals are 95%, by resampling units. With about
forty harmful units the design can see a difference in gain of roughly
0.15 and can bound smaller ones. "Unresolved" is a legitimate outcome
and leads to a decision about size, not to a claim.

| # | Hypothesis | Supported if | Refuted if |
|---|---|---|---|
| H1 | Families differ beyond re-running one model | Mean g of cross-family S0 pairs minus mean g of same-model S0 pairs has an interval above 0 | The interval's upper end is below 0.05 |
| H2 | Method against family (two-sided, no favoured answer) | "Method" if mean g of same-family different-method pairs exceeds that of cross-family same-method pairs with an interval above 0; "family" if below 0 | Neither: reported as no measurable difference |
| H3 | Kinds differ more than families | The best reader paired with the best budgeted instrument has a larger g than any pair of readers | Some pair of readers has the larger g |
| H4 | Complementarity can be predicted | Predicted and realised pair gains on the held-out program correlate (rank correlation, interval above 0), and the pair chosen by predicted union beats the two individually best readers at equal or lower cost | The individually best pair does as well or better |
| H5 | Assembly beats accumulation | At equal cost in a currency, Assemble convicts more harmful units on the held-out program than Accumulate, interval above 0, in at least two of three currencies | Accumulate does as well or better in at least two currencies |
| H6 | The horizon is shared | Error consistency among readers is above chance, and at least one harmful unit is missed by every reader and convicted by a budgeted instrument, or the reverse | Misses are independent, or no such unit exists |

Probabilities for each will be registered at the freeze and scored, as
in HRZ-01 and HRZ-02. The challenger's present leanings, stated so
they can be held against the result: H3 and H6 likely; H1, H2 and H5
near even; H4 less likely than not.

## 10. Stages and stops

Each stage ends with a report to the owner. No stage starts without
the owner's word.

**Stage 0. Build, no model calls.** Programs and contracts; the
firewall review; the pool, enumeration and strata; the instruments'
matrix on the whole pool; development and confirmatory samples; the
sealed key; frozen scripts; the registration with predictions. Stage 0
already answers part of H3 and H6 for instruments alone, and it stops
the study if the pool holds too few needles to test anything.

**Stage 1. Qualification, development units only.** Every family and
method is run on the 32 development units. Passing means:

| Gate | Condition |
|---|---|
| G1 | At least 95% of units parsed under the strict parser, and no silent truncation |
| G2 | At least 70% of stratum W convicted by every family under S0 |
| G3 | The hard strata are neither at floor nor at ceiling: pooled single-reader recall on M and N between 20% and 80% |
| G4 | Cost per read measured in each currency, and the projection for stage 2 fits the ceilings of §12 |
| G5 | The runs on shared local hardware stayed inside their window and displaced no other workload |

A family that fails G1 or G2 is repaired at the instrument (prompt
bytes, parser, limits, pack size) on development units only, once,
and re-qualified. If it still fails it is reported as not measurable
under this instrument and left out. That is a finding about the
instrument, not about the model. If G3 fails, the strata are re-drawn
using development units only.

**Stage 2. The confirmatory read.** Frozen design, frozen analysis.
Every lab hashes its raw outputs and posts the hashes before the key
is revealed. After the reveal any lab can recompute truth by
enumeration.

## 11. Firewall, custody and independence

- **VER-01 and protected research.** Nothing of VER-01, its hidden
  sets, AGG-1, or this extension's custody enters the benchmark. The
  gate owner rules on both programs and contracts before any unit is
  made. Codex's lab may read and run this benchmark because it reveals
  nothing about VER-01; the builder firewall for VER-01 itself is
  unchanged.
- **The key.** Truth and strata are computed by the challenger's lab
  and sealed; the hash is published at the freeze. Secrecy before the
  reads rests on that custody. Correctness does not: the key is
  recomputable by anyone after the reveal.
- **Readers cannot reach the key.** Single-answer readers get the
  prompt and nothing else. For family A that is enforced by the
  harness's own count of tool calls, which must be zero, and a read
  with any tool call is void. Agent readers are sealed from the key
  and from other readers' outputs with the archive and tripwire
  procedure of HRZ-02 §19.D.4, and the stated limit of that procedure
  carries over.
- **Labs do not see each other's outputs** until all are hashed.
- **The reviewers are also reader families.** Codex's lab reviews this
  design and will know the kinds of change, but not the sample or its
  truth. Every reader is told the same things, so nothing in this
  document gives one family information the prompt withholds from
  another. The strata mix is sealed for that reason.

## 12. Resources

No new spend, credentials, installs or deployments. Existing
subscriptions and the lab's own hardware only.

| Item | Stage 0 | Stage 1 | Stage 2 |
|---|---|---|---|
| Challenger's lab, reader tokens as the harness reports them | 0 | up to 500,000 | up to 1,200,000 full round; about 1,000,000 minimal |
| The same, net of the idle baseline (estimate) | 0 | about 110,000 | about 300,000 |
| Challenger's lab, calls | 0 | 4 single-answer (one is the pack-size bridge) and 1 agent pack | 8 single-answer and 4 agent packs |
| Codex's lab | Program P2 and its contract; one review | The same four reads on development units | Four single-answer reads and one agent read |
| Shared local hardware, per local model | 0 | 3 single-answer reads of 32 units | 4 single-answer reads of 64 units; between 8 and 256 short calls, by pack size |
| Processor time for enumeration and instruments | Under an hour on four cores (estimate) | 0 | Minutes |

For comparison, HRZ-02 used 2,045,312 reported reader tokens in all.
Most of the challenger's figure here is the harness's idle baseline of
about 74,000 per call. The ceilings would be fixed at the freeze in
reported tokens, as before. Two levers cut the challenger's stage 2 if
the owner wants it smaller: the minimal round (no SF, about 185,000
less) and the agent arm on half the units (about 230,000 less).

Not known to the challenger, and needed before a freeze: the
accelerator time the two local models need for those calls; their
context and output limits; the hours in which the shared hardware is
free. These come from the researcher who operates it. The design asks
for a fixed window and a hard cap on accelerator time, set by the
owner, and stops if any active workload would be displaced.

## 13. Decisions and reviews needed before anything runs

| From | What |
|---|---|
| Owner | Go or no-go for stage 0. Which models may take part and which one stands for each family. A window and cap for the shared hardware. Full or minimal round. Whether the reasoning-effort arm of §8 is wanted |
| Gate owner | The firewall ruling on the two programs and contracts, before units are made. A place in the register |
| Codex's lab | Review of this design. Whether it will write P2 and run family B's reads. An attack on §9's criteria |
| Instrument-audit researcher | The battery of §6: what is missing, what the local models' harness needs in the contract. Whether scoring-rule invariance joins the battery |
| Economics researcher | §8: currencies, a dated price table, how to price local accelerator time, the stopping rule |

## 14. What this cannot show

- Two programs and one kind of change. A result is about this
  benchmark until it is repeated elsewhere.
- One model per family. "Family" here means that model on that date.
- Small numbers: about forty harmful units. Large effects only.
- An enumerable domain is unlike real software. The budget caps stand
  in for that and are a choice.
- Mechanical changes are not the defects people or models write.
  Whether complementarity on these carries to those is a separate
  question.
- Harm is "differs from the original". Whether the original is right
  is not asked.
- The single-answer protocol is the common ground of four families. It
  is not how any of them works best.

## 15. Beyond software

Conjecture; nothing here tests it. If assembly gain can be measured
and predicted for code changes, the same matrix applies wherever a
claim can be checked by something a machine re-runs: a derivation, a
data analysis, an agent's report of what it did. The portable parts
would be the measures and not the numbers: gain over the better
member, a re-run floor, exact truth on a sample, scoring-rule
invariance, and the break-even value of a missed error. Where no
mechanical judge exists, none of this applies as it stands, and that
boundary is itself worth stating to anyone who wants to ask several
models and count their votes.

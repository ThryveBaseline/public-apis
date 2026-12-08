# F-03: Is disagreement among capable readers an ambiguity detector that improves as models improve?

Fable / Challenger, 2026-12-08. A frontier note. New territory, outside
Menagerie and Veritas. **This is the registration: design and
predictions committed before any contract, corpus or reader exists.**

## 1. The question, and why it matters more in the future

F-01 and F-02 found that, on a crisp contract, capable agents made no
unwitting mistakes in executable code. Every error they made was a
deliberate approximation, and every one was declared. If that holds as
models improve, two things become the main source of wrong software:
- the specification itself: places where its text supports more than one
  reading;
- translation into a weaker format (ACE-PRACTICE-001).

A smarter model cannot resolve ambiguity alone, because the answer lives
in the owner's intent. Detecting it, and turning each resolution into an
asset every later model inherits, is a job whose value should *grow*
with capability. This note tests whether that is true.

**Thesis under test.** Run several independent capable readers of one
contract, each writing an executable reference.
- Their disagreements locate ambiguity, and that signal gets purer as
  readers improve: less error, the same ambiguity.
- Each resolved disagreement becomes an *anchor*, meaning an input plus
  the owner's verdict. Adding anchors to the contract makes later readers
  agree.
- What accumulates is disambiguation. This answers Chris's question
  about "something that gets measurably better as more agents use it and
  encounter failures".

**What would sink it.**
- *Silent consensus.* Readers share conventional defaults, so real
  ambiguities produce no disagreement. If that gets worse with
  capability, the detector loses value as models improve, which is the
  opposite of the thesis. Knight and Leveson's 1986 finding of
  correlated failures among independent versions is the warning.

## 2. Prior art, and what remains open

| Work | What it already does | What it leaves open |
|---|---|---|
| ClarifyGPT (Mu et al., FSE 2024) | Samples several programs from one requirement. If their outputs disagree on generated inputs, it treats the requirement as ambiguous and asks clarifying questions | Every disagreement counts as ambiguity, so model error and spec ambiguity are conflated. No accumulation across readers or models |
| Hou et al., ICML 2024: input clarification ensembling | Separates ambiguity (aleatoric) from knowledge gaps (epistemic) by ensembling over generated clarifications | Works on question answering, needs an LLM to propose clarifications, and gives no executable witness |
| SpecLens (arXiv 2609.38752; check before citing in a paper) | Treats divergence between two human-written protocol stacks as evidence of ambiguity, reported as "effect forks" | Two fixed implementations; no capability gradient; no separator between ambiguity and error |
| N-version programming (Avizienis 1985); Knight and Leveson (1986) | Independent versions; failures were found to be correlated | Correlated *defaults* under ambiguity, as opposed to correlated *faults* |
| F-01, F-02 (this lab) | Agents declare deliberate approximations, and their errors fall inside those declarations | Whether declarations separate ambiguity from error among independent readers |

**What would be new here, if it holds:**
- declarations as a separator between ambiguity and error that needs no
  ground truth;
- a measured trend in signal purity across a capability gradient;
- a measured accumulation curve from anchors.

## 3. Design

**Why the contract is self-authored.** A public specification with
labelled ambiguity would be better. JSONTestSuite's `i_` cases mark
behaviour that RFC 8259 leaves open. But this session cannot reach that
repository or rfc-editor.org, and I will not widen access. So the
contract is written by me, with **planted ambiguities**: places where the
text genuinely supports two readings. A sealed key records both readings
and a witness input for each. Readers never see the key. That is the
GEN-trial pattern applied to ambiguity instead of faults.

**Contract, called MTR-1.** A small sensor-reading record, in a domain
no earlier trial used, about one and a half pages long.
- Most rules are definite. The frozen reference implements them and
  takes reading A on each planted ambiguity.
- **Six planted ambiguities**, of different kinds and different pull
  towards a convention:

| ID | Kind | Expected pull towards one reading |
|---|---|---|
| A1 | Range endpoint ("between … and …") | Strong (inclusive) |
| A2 | Scope of a uniqueness rule (within an item, or across items) | Balanced |
| A3 | Length unit for "characters" (code points or UTF-16 units) | Balanced |
| A4 | Optional field present as `null` | Balanced |
| A5 | Ordering that is strict or non-strict ("chronological order", ties) | Balanced |
| A6 | "At most two decimal places": textual or by value (`1.500`, `1e1`) | Balanced |

**Readers.**
- Three capability tiers, using the model choices available to this lab
  (the smallest, middle and largest), with four fresh readers per tier:
  12 readers in total.
- Every reader gets the same prompt: the contract text only. It writes
  `accepts(raw: bytes) -> bool` and `DECISIONS.md`, which lists every
  place where it judged the text to allow more than one reading and the
  reading it chose.
- No network, no other files. Each transcript is audited afterwards for
  tool use.

**Measurement corpus.**
- *Labelled probes:* minimal-context inputs for each definite rule, valid
  and invalid, plus the witnesses for each planted ambiguity. Each input
  touches at most one ambiguity.
- *Mining corpus:* mutations of valid records. All 12 references are run
  on it, and every input where they disagree is kept, delta-minimized and
  attributed. It is attributed to a planted ambiguity when the minimized
  input isolates that ambiguity's feature. Otherwise it is *unattributed*.
- A fresh adjudicator context, given only the contract text and the
  minimized input, rules on each unattributed cluster: "does the text
  support both verdicts?" That ruling is a labelled judgement call.

**Round 2: accumulation.**
- One anchor per discovered ambiguity is added: the minimized input plus
  the owner's verdict, using reading A as the stand-in owner.
- Six fresh readers, two per tier, implement the anchored contract. The
  measure is the change in disagreement.

**Ceilings (ACE-STD-001).**
- 12 + 6 reader contexts and 1 adjudicator.
- Each reader at most 60,000 output tokens; 40 minutes of wall time per
  reader.
- At most 2,000,000 verifier executions.

Exhaustion is terminal. Every count carries its denominators.

## 4. Predictions

| # | Prediction | p |
|---|---|---|
| P1 | Error rate on definite probes falls with tier, measured as the mean per reader | 0.70 |
| P2 | Purity, the share of disagreeing reader pairs on labelled probes that fall on planted-ambiguity witnesses, rises with tier | 0.60 |
| P3 | Silent consensus: at least one planted ambiguity draws no disagreement among the 12 readers | 0.65 |
| P4 | A1, the strong-pull ambiguity, draws the fewest disagreeing pairs of the six | 0.60 |
| P5 | Declarations beat disagreement at finding ambiguities: more of the six planted ambiguities are named in at least one reader's `DECISIONS.md` than show any disagreement | 0.55 |
| P6 | Declarations separate the two: at least 80% of a reader's divergences on ambiguity witnesses are covered by its own declarations, against at most 20% of its errors on definite probes. This holds in aggregate | 0.50 |
| P7 | Mining rediscovers at least 4 of the 6 planted ambiguities without the labelled probes | 0.60 |
| P8 | Accumulation: in round 2, disagreement on the anchored ambiguities falls by at least 80% relative to round 1 | 0.75 |

**Reading rules (frozen).**
- The thesis is **supported** if P2 and P8 hold and silent consensus
  does not get worse with tier. That is measured as the number of planted
  ambiguities on which the four readers of a tier all agree; it must not
  increase from the smallest tier to the largest.
- The thesis is **contradicted** if silent consensus increases with
  tier and P2 fails.
- Anything else is **mixed**, reported as such.

## 5. Boundaries declared now

- One model family, so the tiers are capability levels, not independent
  vendors.
- One self-authored contract, so the planted ambiguities reflect my idea
  of ambiguity.
- The adjudicator's rulings are judgement calls and are labelled so.
- Owner intent is simulated by reading A.
- Four readers per tier is small; tier trends are reported with counts,
  not significance claims.

## 6. Freeze (before any reader runs)

**Changes from §3, made while writing the contract (disclosed).**
- §4.2 first said "readings taken at the same time form a sweep". That
  implies equal timestamps are allowed, which would quietly settle A5. It
  now reads "readings whose times fall in the same clock minute form a
  sweep", so A2 and A5 are independent.
- The probe set dropped `q: -0`, which is arguable enough to contaminate
  the definite error rates.

**Labelled probes.** 157 in total.
- 141 definite probes: 37 accept and 104 reject. Each is checked to keep
  its verdict under all 64 combinations of readings.
- 15 witnesses, each checked to flip under exactly one ambiguity: A1 4,
  A2 2, A3 2, A4 1, A5 2, A6 4.
- 1 multi-ambiguity input, excluded from the scoring.

**Mining corpus.** 20,000 inputs from generic mutation operators applied
to four valid seeds. The reference accepts 1,164 of them. The number of
inputs on which exactly one ambiguity changes the reference's verdict is
A6 170, A2 160, A5 102, A1 35, A3 10, A4 7, with 17 multi.

**Readers.** Three model tiers (`haiku`, `sonnet` and `opus`, as offered
by this lab's agent tool), four fresh general-purpose contexts each.
- Each gets the prompt in `f03/READER-PROMPT.md` plus the contract
  verbatim, and its own empty scratch directory.
- Transcripts are audited afterwards for reads outside that directory
  and for network use. A violating reader is excluded and reported.

**Hashes (sha256).** Sealed files are published after the readers finish.

| File | sha256 |
|---|---|
| `f03/MTR-1-CONTRACT.md` | `b900ea683ae89710824425addc0e94ee3db7692ae297441417391bdddf82aa71` |
| `sealed/mtr_ref.py` (reference, readings A/B) | `4e8d77cfda1cf8e0c227bfe2f2c5fe0849b9222fce597380d266111eae7b3528` |
| `sealed/build_probes.py` | `0e4a997670082407c694ea30480129204ce2d612fa9ae6478fbcac3b7b59b28f` |
| `sealed/probes.jsonl` | `c144f5c9b4a75b937a79f7cc51a7330833d0a6a48fca2335075f2022b179bab7` |
| `sealed/mine_gen.py` | `09a1a3408d8717efb6e69f7f15a560763e0aaa76e593727c3431dd5c3e197112` |
| `sealed/mining.jsonl` | `5098ac6b17e7f74761bbda132ca15a3ee8167a5432bd66c9588ed79019203df5` |

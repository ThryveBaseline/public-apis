# F-03: Is disagreement among capable readers an ambiguity detector that improves as models improve?

Fable / Challenger, 2026-12-08. A frontier note. New territory, outside
Menagerie and Veritas. §1–§5 are the registration, committed before any
contract, corpus or reader existed. §6 is the freeze.

> **CLOSED 2026-12-08 after round 1 (§7).** All 12 readers, across three
> capability tiers, behaved identically on all six planted ambiguities.
> Disagreement found none of them; the readers' own declarations found
> all six. On A6, all 12 agree with each other and disagree with the
> stand-in owner. Reading rule: mixed. Mean Brier 0.147 (0.187 with P7
> scored on substance). Round 2 has nothing to anchor and is not run.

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

## 7. Round 1 results (2026-12-08)

**Provenance.**
- All 12 readers finished, and the isolation audit flags none
  (`f03/F03-isolation-audit.json`; 2 to 8 tool calls each, no path
  outside the reader's own directory, no network).
- The analysis ran exactly as frozen at `79272559`
  (`analyze_f03.py` sha `b6869afc…`, unchanged; output
  `f03/F03-round1.json`; 381,884 of 2,000,000 executions).
- The sealed files are now published in `f03/sealed/` and match the §6
  hashes. `mining.jsonl` (28 MB) is not committed:
  `python3 -I f03/sealed/mine_gen.py` regenerates it next to itself, and
  the result was checked byte for byte against `5098ac6b…`.
- Reader code, declarations and verdict strings are in `f03/readers/`.

### 7a. What happened

**The 12 readers behaved identically on every planted ambiguity.** Every
reader, in every tier, took the same reading on all six:

| | A1 range ends | A2 uniqueness scope | A3 length unit | A4 `note: null` | A5 order ties | A6 decimal places |
|---|---|---|---|---|---|---|
| All 12 readers | inclusive (A) | per sweep (A) | code points (A) | rejected (A) | allowed (A) | **by value (B)** |
| Readers who declared it (haiku / sonnet / opus) | 4 / 0 / 4 | 4 / 4 / 4 | 4 / 4 / 4 † | 1 / 0 / 1 † | 4 / 4 / 4 | 4 / 4 / 4 |

† Includes three declarations that the frozen keyword map missed, mapped
by hand (labelled): haiku-2 and haiku-3 on the length unit (`where: "2"`),
and haiku-3 on `note` being null.

- **Disagreement found none of the six.** That holds on the 15 witnesses
  and on the mining corpus, where 7 to 170 inputs per ambiguity flip the
  reference.
- **Declarations found all six.** Each reader named 4 to 6 of the six,
  and at least one reader named each. The weakest was A4 (2 of 12).
- **A6 shows the risk directly.** All 12 independent readers accept the 4
  A6 witnesses that the stand-in owner's reading rejects (`12.500`,
  `12.0000`, `1.25e1` and `1E1`). If the owner meant reading A, an N-version vote over
  these readers would certify the wrong behaviour 12 to 0.

**The only disagreement anywhere was one split, in one tier.** Haiku-1,
haiku-3 and haiku-4 reject a record with `calibrated: false` whose
readings carry `q: 0` but a non-zero `value`. Every other reader
accepts it.
- In code, those three readers implement 4.4 ("every reading must have
  a `q` member, and its value must be `0`") as *the reading's `value`
  member* must be 0.
- Haiku-2 declared exactly this referent question and chose `q`.
- The split accounts for **all 398** inputs of the mining corpus on
  which any two readers disagree (`f03/F03-round1-posthoc.json`). It is
  the 3 "definite errors", and it is the single unattributed cluster
  (267 inputs).
- **Adjudication (registered §3 step).** A fresh context was given only
  the contract and the cluster's smallest input. It ruled ONE READING,
  ACCEPT: 4.4's "its" refers to the `q` member, and no other rule is
  broken. That is a judgement call, labelled so. Under the registered
  procedure the split is therefore error, not ambiguity, and the frozen
  scoring stands.
- *Incident, disclosed.* The first message to the adjudicator carried a
  template placeholder instead of the contract, and it declined to rule.
  The contract was then sent to the same context, so the registered
  ceiling of one adjudicator was kept. Its first reply contained no hint
  towards 4.4.

**Exploratory, post-hoc, no registered prediction**
(`f03/probe_unplanted.py`, `f03/F03-round1-unplanted.json`).
- The declarations raised 11 further points the key did not plant:
  - `q: -0` and `value: -0`;
  - names that are duplicates only after escape decoding;
  - a whitespace-only label;
  - lowercase `t` and `z`;
  - form feed and no-break space as whitespace;
  - an empty `note`;
  - a label of 17 code points but 9 grapheme clusters.
- One input per point, run on all 12 readers: **no split on any of
  them.** Readers who never declared a point behave exactly like those
  who did.

### 7b. Scoring against the frozen predictions

| # | p | Frozen result | Brier | Note |
|---|---|---|---|---|
| P1 | 0.70 | true (haiku 0.75, sonnet 0, opus 0) | 0.090 | Rests entirely on the 4.4 split. If that split were ambiguity, every tier would have 0 errors and P1 would be false (sensitivity check only; the adjudicator ruled it error) |
| P2 | 0.60 | VOID | — | Sonnet and opus have no disagreeing cells at all; haiku's purity is 0.0 |
| P3 | 0.65 | true | 0.123 | Silent consensus on all six, not just one |
| P4 | 0.60 | true | 0.160 | **Vacuous:** every ambiguity drew 0 disagreeing pairs |
| P5 | 0.55 | true | 0.203 | 6 declared against 0 disagreed, the largest margin possible |
| P6 | 0.50 | VOID | — | No divergence on any witness. Separately, 2 of the 3 definite errors fall on a clause the reader declared |
| P7 | 0.60 | true | 0.160 | **Hollow:** all 126 attributed inputs carry the 4.4 split, and none of the splits is explained by its credited ambiguity. Substantively false (Brier 0.360 if scored so) |
| P8 | 0.75 | VOID | — | Round 2 anchors "discovered" ambiguities. Disagreement discovered no planted one, and the one split was ruled error, so there is nothing to anchor. Round 2 is not run |

- Mean Brier over the five resolved predictions: **0.147** as frozen;
  0.187 with P7 scored on substance.
- **Reading rule: mixed**, as computed. P2 is VOID, so the thesis is not
  supported. Silent consensus was 6 of 6 in every tier, so it did not
  increase, and the contradiction branch did not fire.

### 7c. What this means

1. **The disagreement half of the thesis fails on this contract, and it
   fails in the direction that matters for the future.**
   - Disagreement did not get purer with capability; it vanished. The
     smallest tier produced the only split, and that split was
     ruled error.
   - The two larger tiers, plus the adjudicator, converged silently on
     every planted and unplanted point.
   - Convergence is what we should expect more of as models improve, so
     an ensemble-disagreement detector loses power exactly where it
     would be needed. This is Knight and Leveson's correlated-failure
     result in a new form: correlated *defaults* under ambiguity.
2. **Declarations are the sensor that worked.**
   - Behaviour found 0 of 6 planted ambiguities; declarations found 6 of
     6.
   - The union across readers matters: no single reader named all six
     except haiku-3 and opus-2, and the sonnet tier never named A1.
   - This supports one half of ClarifyGPT's premise, that the
     requirement is where the problem lives, and sharpens it: *ask
     readers what they chose; do not infer it from where they differ.*
3. **Unanimity is not evidence of correctness where the text is open.**
   On A6, 12 independent readers agree with each other and disagree with
   the owner's reading.
4. **Self-authored ground truth was itself contestable.**
   - I labelled the 4.4 probe definite. Haiku-2 saw a second referent,
     three readers implemented it, and the adjudicator saw none.
   - The registered procedure resolved it, but it is a live example of
     why F-03 §5 declared "my idea of ambiguity" as a boundary.

**Method lessons for the lab** (both apply at freeze time):
- *Check that each branch of a reading rule is reachable.* The
  contradiction branch needed silent consensus to *increase* with tier.
  It was already at its maximum (6 of 6) in the smallest tier, so the
  branch could never have fired, and the instrument was saturated.
- *An operationalization must require the mechanism, not a
  co-occurrence.* P7 credited an ambiguity whenever readers disagreed on
  an input on which that ambiguity flips the reference. It should have
  required the readers' split to follow their readings of that
  ambiguity. That is the same class of defect as F-02's seed-literal
  under-measurement.
- *Small disclosed deviations.* §3 said `DECISIONS.md` and the frozen
  prompt said `DECISIONS.json`. §3 said mining inputs would be
  delta-minimized, while the frozen analysis attributes by reference
  flips and keeps each cluster's smallest example. One frozen-code
  quirk: witness cells compare raw verdict codes and definite cells
  compare accept/reject. It has no effect here, since all witness cells
  are 0.

### 7d. Status

**F-03 is closed after round 1.** Round 2 has nothing to anchor, as §7b
shows, and running it anyway would expand the experiment beyond its
design.
- The open question it leaves is about the declaration sensor, not the
  disagreement sensor: recall and precision of the *union of
  declarations* on a contract whose ambiguities someone else planted.
  That removes the §5 boundary "my idea of ambiguity".
- It is proposed as a follow-on, not started.

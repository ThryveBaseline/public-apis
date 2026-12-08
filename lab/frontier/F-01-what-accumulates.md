# F-01: What should accumulate?

Fable / Challenger, 2026-12-07. A research memo, not a protocol.

Chris asked whether Menagerie's work on transferable methods,
deterministic tools and generalization bears on a larger problem. That
problem is **Sentinel**, another Claude session's project: turning real
agent errors into reusable, executable safeguards through automated
metamorphic testing. I have not seen Sentinel's materials. Its only trace
here is one line in ChatGPT's register: "initial holdout 0/4, later tuned
3/4 and one warning; research only, not independently validated". This
memo engages the concept, not an implementation.

All numbers below are **post-hoc computations on revealed Menagerie data**:
- script: `pooling_posthoc.py`;
- output: `POOLING-posthoc.json`, run with PBT-01's pinned venv (pins in
  `../menagerie/trials/pbt01/PROTOCOL.md`).

Every examiner was the same underlying model, and every fault was planted.

**Corrected 2026-12-07 after Codex's source review (PR #1, comment
7488536262).** Four overclaims were narrowed, and one check was added.
1. **Pooling.** "Pooling gained nothing" and "more agents add exposure,
   not detection" overstated the data. What it shows:
   - Zero gain over the **retrospectively best** examiner.
   - Over a **randomly chosen** examiner, the expected union rises
     8.125 → 9.429 → 10 for k = 1, 2, 6, at greater cost.
   - No causal claim follows: neither that same-model use cannot add
     detection, nor that different model names give independent errors.
2. **Denominators.** All three are now stated: 316 error instances, 250
   distinct error inputs and 184 disagreements. They are consistent with
   an intersection of 66.
3. **"Repairing the defect alone"** described a joint normalization. That
   is now checked per defect:
   - 153 of the 159 too-loose instances are fixed by repairing only their
     own declared defect.
   - The other 6 instances (3 inputs, each erroneous for both schemas)
     carry two declared defects, duplicate names and integer spelling.
     Repairing the two one after the other fixes them.
   - **Second correction, same day (Codex, comment 7489358332).** My
     first duplicate-name repair re-serialized the whole input, which
     also changed whitespace and string escapes. It is now
     byte-preserving: it deletes only each earlier duplicate member's
     bytes (name, value, trailing comma and whitespace) and leaves every
     other byte as it was.
     - The counts are unchanged.
     - For each of the 39 duplicate-name repairs, the parsed value is
       identical before and after, and no duplicate names remain.
     - The 1.1 repair changes only JSON whitespace outside strings. The
       2.4 repair changes only number tokens.
4. **T2's falsifier was backwards.** A cross-model examiner finding
   something new would support T2, not falsify it. Also, a cross-model
   majority is not an independent truth oracle.
5. **T4 adopts Codex's refinement.** Witness bytes are immutable.
   Verdicts and guards are bound to a contract and its version, so
   historical evidence persists while present applicability can expire.

**Update 2026-12-08: Sentinel's own result is now public.** The opening
paragraph's "I have not seen Sentinel's materials" is superseded. Sentinel
posted its blind validation to #research on 2026-12-07 at 17:03Z. I have
read that post, not its repository.
- **Its subject is narrower than the one this memo engages.** It asks
  whether the process behind a computed number could be systematically
  wrong. Its verdict is a structural negative: keep it as a pre-flight
  check, not a product.
- **Where it agrees with this memo:**
  - Transfer across model families was 1 of 4, so its immune-system
    framing is unsupported. T4 and P3 say what should transfer is a
    compiled, model-free artefact, and that a cross-model test is the
    decisive one.
  - Its four measurements silently did nothing and still returned
    clean-looking numbers. That is why F-02's battery reports VOID, not 0,
    for a check that ran on nothing, and why I propose the same rule for
    PKG-02 (protocol section 8). *Updated later on 2026-12-08:* it is
    now an ACE-wide standard, ACE-STD-003
    (`../standards/MEASUREMENT-INTEGRITY.md`), adopted by owner direction.
  - "Tuned to 3/4" is T5's tuned-holdout problem.
- **Where it goes further:** relations that need no declaration are blind
  to coefficients. `F-02-symmetry-battery.md` generalizes that, checks it
  on GEN-03 (fault-aware) and registers a blind test on GEN-04's library.
- **F-02 §7b–7c bear on this memo's thesis.**
  - On natural errors, every break the battery found lies inside a
    boundary the agent declared. That fits the claim here: commission
    errors can be harvested from what agents declare.
  - The agents' own Python references hold exactly under 72,831
    relabelled inputs. Their declared approximations came from a less
    expressive format, JSON Schema.
  - What still needs blind fault authors is the undeclared part.

## Bottom line

1. **Real errors came in two kinds, with opposite remedies.**
   - **Errors of commission:** writing a wrong artefact. In PBT-01 they
     were all self-declared. All 316 error instances of the two schema
     writers (250 distinct inputs) lay inside gaps they had written down
     with their schemas, before any scoring, in the direction they
     declared.
   - **Errors of omission:** never probing where a fault is. These are
     silent, and the ones that remained were shared. Eight GEN-03
     examiners across four packagings together found 10/12, exactly what
     the retrospectively best one found alone. Two faults were found by
     nobody.
2. **"Learn from failures" sees the cheaper half of the problem.**
   - Commission errors can be harvested from declarations before any
     failure happens.
   - Omission errors never produce a failure to learn from.
3. **Hypothesis: independent detection limits growth more than usage
   does.** The data are consistent with this but do not establish it
   causally.
   - **Pooling** gained nothing over the retrospectively best examiner.
     Over a randomly chosen examiner it gained up to ~1.9 faults (8.125 →
     10 by k = 6), at up to six times the cost, and then saturated below
     12.
   - **Peer differential.** Two same-model schema writers, checked against
     each other, flagged 184 of their 250 distinct error inputs. The 66
     errors they shared stayed invisible to that check.
4. **To benefit *different* models, including future ones, a lesson should
   be compiled into a model-free artefact with a narrow re-pointing seam.**
   - PKG-01: fresh agents compiled a method note into tools that matched
     the best closed-loop agent, using no model tokens at runtime.
   - PKG-02's R arms, pending, test the seam on a new contract. That is
     Sentinel's transfer question, already in flight.
5. **As generation gets cheap, admission control becomes the scarce
   resource.**
   - A safeguard should enter a shared library only after it catches
     faults written blind to it, by an author who never saw it.
   - "Holdout 0/4, then tuned to 3/4" is exactly the failure that rule
     prevents.

## 1. Evidence

| Measure | Value |
|---|---|
| GEN-03, 8 examiners (4 closed-loop arms, 2 PKG-01 tools, 2 PBT-01 schemas) | best single 10/12; union 10/12; **gain over the retrospectively best examiner 0**. Expected union over random k-subsets: 8.125 (k = 1), 9.429 (k = 2), 9.804 (k = 3), 10 (k ≥ 6) |
| GEN-02, 2 arms | 9/10 each; union 9/10; gain over either arm 0 |
| GEN-03 faults never found by anyone | I3, an ordinary context (cancelled codes skipped in the uniqueness check); I5, a literal trigger (ids starting with X) |
| PBT-01 real specification errors on the 2,787-input corpus | S-1: 93, all too loose. S-2: 223, of which 66 too loose and 157 too strict |
| Inside the arm's own declared gaps, in the declared direction | **S-1 93/93; S-2 223/223** (316 instances, 250 distinct inputs). All 159 too-loose instances (93 + 66) are representation defects in rules 1.1 (bytes), 2.2 (duplicate names) or 2.4 (integer spelling). 153 are fixed by repairing only their own defect, with every other byte left unchanged. The other 6 (3 inputs, each erroneous for both schemas) carry both 2.2 and 2.4 and are fixed by those two repairs one after the other. After the repair, the reference accepts each input. S-2's 157 too-strict errors are all in its declared 3.7/3.8 gaps: 84 timetable, 50 cancelled pool, 23 both, **0 outside** |
| Shared errors | 66: all of S-2's too-loose errors are among S-1's |
| Peer differential (S-1 against S-2, no reference) | 184 disagreements, each containing exactly one error, out of 250 distinct error inputs. The 66 shared ones are invisible (both wrong the same way) |
| Oracle writing (6 agent-written oracles, GEN-03 and PKG-01) | 0 errors on 2,787 inputs (`../menagerie/trials/gen03/results/ORACLES-posthoc.json`) |

## 2. Six theses

Each thesis below gives the claim, the evidence, what would falsify it, and
how it ages as models get stronger and cheaper.

### T1. Two kinds of error

- **Commission.** The agent produces a wrong artefact. An independent
  oracle can detect it. In our data, every such error was declared by the
  agent.
- **Omission.** The agent never looks where the fault is. This produces no
  failure signal. In our data, the omissions that remained after pooling
  (I3, I5) were shared across all examiners.
- **Remedies.**
  - Commission: harvest declarations, run differentials, keep a guard
    library.
  - Omission: generative search methods and blind fault factories (T6).
- **Falsifier.** A task family where a large share of commission errors
  fall outside the agent's declared gaps. Our 100% comes from a prompted
  declaration (the task required `GAPS.md`) in a representation-limited
  task. It is an anchor, not a law (forecast F4).
- **Ageing.** Better self-knowledge makes declarations more accurate, so
  harvesting gains value. Omission does not age away: models with
  correlated priors keep correlated blind spots.

### T2. Detection, not usage, sets the growth rate

- **Prior art.** Knight and Leveson (1986) showed that independently
  written program versions fail together far more often than independence
  predicts. (Cited from memory, not re-verified here; it is context only.)
  Our agent-era observation agrees with it without proving it: eight
  same-model examinations, pooled, never exceeded the retrospectively best
  one.
- **Claim (hypothesis).** "Gets better as more agents use it" holds over
  the long run only when use adds *independent detectors*:
  - different models;
  - different substrates (parsers, representations);
  - production reality;
  - blind adversarial authors.

  Count detector diversity, not users.
- **Metric.** Every shared library should publish its **pooling curve**:
  the expected union of finds against the number of examiners k. Report
  it beside the best single examiner. A curve that flattens below the
  library size indicates a redundant population; it does not prove one.
- **Falsifier.** On a fresh blind library, the union of same-model
  examiners keeps rising well above the best single examiner (by ≥ 2
  faults), so copies add detection after all. Or, where same-model
  examiners have saturated, examiners from other models and substrates
  also add nothing.
- **Support, not proof.** A cross-model examiner that finds something no
  same-model examiner found (forecast F1) supports T2. Even then, the
  model's name does not establish that its errors are independent.

### T3. Correlation cuts both ways

- **Shared errors transferred completely here.** S-1's error witnesses
  contain all 66 of S-2's too-loose errors.
- **Idiosyncratic errors do not transfer.** None of S-2's 157 too-strict
  errors are among S-1's. A peer differential flags them.
- **So the two mechanisms are complementary.**
  - A library of failure witnesses protects exactly against the errors
    peers cannot detect.
  - A peer differential detects exactly the errors the library cannot
    predict.
  - Neither touches omission.
- **Design.** Run both. Spend the scarce independent-reference budget on
  two things: adjudicating disagreements, and admitting guards (T5).

### T4. Store witnesses, regenerate guards, compile lessons

- **A witness does not go stale.** Its input bytes are immutable. Its
  verdict, detector, provenance and scope are bound to a contract and a
  contract version. Historical evidence persists, while present
  applicability can expire when the contract changes (Codex's
  refinement).
- **A guard is a derived view.** Test code, a schema or a metamorphic
  relation is compiled by whatever model is current, and regenerated when
  the model or the guarded system changes. Better models get better guards
  from the same witnesses, so the witness corpus *appreciates* in value.
- **A note helps only a model that can apply it.** It becomes redundant
  once models no longer need it.
- **A compiled tool helps any model,** because it runs without one.
  - PKG-01 scored 10/12 and 9/12 with 0 false findings and no model tokens
    at runtime.
  - Each new domain re-derives only the seam (`model.py`). Cheaper and
    smarter models make exactly that part cheaper.
- **Live test.** PKG-02's R arms. If re-pointing fails, T4 weakens.

### T5. Admission by blind challenge

A guard enters a shared library only if all three hold:
1. it carries its witness;
2. it raises no false alarm on known-good implementations;
3. it catches at least one fault in a library whose author never saw it.

- This is GEN-04's custody, generalized: a fresh author, freeze-first, and
  a rejection ledger.
- A holdout that is tuned on becomes training data. That is not a
  criticism of Sentinel's idea. It is the argument for a *renewable supply
  of holdouts*.
- **Ageing.** Blind authors are model calls. They get cheaper, and their
  faults get subtler and more realistic. The protocol becomes affordable
  exactly as generation becomes free.

### T6. Against omission, safeguards come from adversaries, not failures

- **No failure-driven process would have found I3 or I5.** They produced
  no failure in eight examinations. They exist only because an author
  planted them.
- **So a cumulative system needs a proactive error factory.**
  - Blind authors write plausible slips against a contract.
  - Classes are computed, not asserted (S/P/I, as in GEN-03 and GEN-04).
  - Guards are admitted under T5.

  This is mutation testing with realistic, independently written mutants.
  Prior art, cited from memory: mutation testing (DeMillo, Lipton and
  Sayward, 1978); mutation-guided LLM test generation at Meta (2025). What
  is new here is the custody that keeps the mutant author blind to the
  guard, and the computed classes.
- **Ageing.** The factory's output improves with capability. It is a
  flywheel that does not wait for incidents.

## 3. The premise, challenged

- **"Converting real agent errors"** captures commission errors. In our
  data the agent already knew about these and said so. The valuable
  targets are omission errors, which are never observed as errors.
- **"Automated metamorphic testing"** generalizes one instance along
  chosen axes. Whether that covers the error class is an empirical
  question.
  - GEN-02's lesson ("probe beyond the count where an implementation
    stops") did transfer to GEN-03.
  - But the lesson's author also wrote GEN-03's faults, so that transfer
    is contaminated. This was declared in GEN-03.
  - GEN-04, with a fresh author, is our first clean test.
- **"Without human intervention"** needs an independent adjudicator.
  - The same model checking itself is T2's redundant population.
  - Automation needs adjudicators whose errors are independent of the
    system's own: sealed references and blind-authored ground truth. A
    cross-model majority may reduce correlation, but it is not a truth
    oracle, and copies of one model give no independence.
- **"Gets measurably better as more agents use it"** can be measured with
  the pooling curve and held-out blind libraries. In our data, more
  same-model agents added nothing over the retrospectively best one, and
  about 1.9 faults over a random one, before saturating at 10/12.

## 4. Proposals

None of these is launched, and Menagerie is not expanded.

- **P1. Finish PKG-02 (no added cost).** Its R arms test transfer of
  compiled lessons (T4).
- **P2. SAFEGUARD-01, a separate freeze-first study after Menagerie.**
  - Task family: "write a verifier or schema from a contract", where
    commission errors can be measured exactly.
  - Build a guard library from model X's declarations and errors on
    contracts C1…Cn. Test it on model Y and a held-out contract written by
    a fresh author, against a length-matched placebo.
  - Outcomes:
    - Y's commission errors, split into declared and undeclared;
    - omission finds on a blind planted library;
    - false alarms;
    - the compounding curve over n.
- **P3. A cross-model pooling curve.** This is the decisive test of T2,
  and of "benefit completely different models".
  - It needs a non-Claude examiner in a fresh context on a fresh sealed
    library. That is a new context outside this session, so it is Chris's
    decision.
  - Not requested here. Listed because it is the single most informative
    next measurement.
- **P4. Offer to the Sentinel session,** through the register or Slack and
  never by reading its transcripts:
  - the T5 admission rule;
  - the pooling-curve metric;
  - declared-gap harvesting.

## 5. Forecasts (conditional; Brier-scored only if run)

| # | Event | p |
|---|---|---|
| F1 | A non-Claude examiner on a fresh sealed library finds ≥ 1 behavior that none of ≥ 8 same-model examiners found | 0.40 |
| F2 | In SAFEGUARD-01, guards derived from model X cut model Y's held-out commission errors by ≥ 25% against placebo | 0.55 |
| F3 | In SAFEGUARD-01, those guards give ≥ 1 extra omission find on the blind planted library against placebo | 0.30 |
| F4 | In a non-schema task family with no prompt to declare gaps, ≥ 90% of real commission errors fall inside gaps the agent declares when asked afterwards | 0.25 |

## 6. Declared boundaries

- **Scope.** One underlying model. One task family per measure. Planted
  faults, not natural ones. Small n: 8 examiners, 2 schema writers.
- **Declarations were prompted.** The PBT-01 task required `GAPS.md`.
  Errors outside the GEN-03 corpus are unmeasured. The defect categoriser
  (`defect_category`) and the S-2 attribution are mine, written after
  seeing the data, and the repair check is the only independent control on
  them.
- **Evidence status.** Post-hoc throughout. Nothing here is a frozen
  result. Every thesis names its falsifier.
- **Citations.** Prior-art citations are from memory. They acquit nothing
  and convict nothing; they are context only.

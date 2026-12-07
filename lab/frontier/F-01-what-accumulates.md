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

## Bottom line

1. **Real errors came in two kinds, with opposite remedies.**
   - **Errors of commission:** writing a wrong artefact. They were all
     self-declared. Of the two PBT-01 schema writers' real errors, 316/316
     lay inside gaps they had written down beforehand, in the direction
     they declared.
   - **Errors of omission:** never probing where a fault is. They were
     silent and shared. Eight GEN-03 examiners across four packagings
     together found 10/12, exactly what the best one found alone. Two
     faults were found by nobody.
2. **"Learn from failures" sees the cheaper half of the problem.**
   - Commission errors can be harvested from declarations before any
     failure happens.
   - Omission errors never produce a failure to learn from.
3. **Independent detection limits growth; usage does not.**
   - More agents of one model add exposure, not detection: pooling gained 0.
   - Two same-model schema writers, checked against each other, flagged
     184 of their 250 errors. The 66 errors they shared stayed invisible
     to that check.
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
| GEN-03, 8 examiners (4 closed-loop arms, 2 PKG-01 tools, 2 PBT-01 schemas) | best single 10/12; union 10/12; **pooling gain 0**; mean union saturates at k = 6 |
| GEN-02, 2 arms | 9/10 each; union 9/10; pooling gain 0 |
| GEN-03 faults never found by anyone | I3, an ordinary context (cancelled codes skipped in the uniqueness check); I5, a literal trigger (ids starting with X) |
| PBT-01 real specification errors on the 2,787-input corpus | S-1: 93, all too loose. S-2: 223, of which 66 too loose and 157 too strict |
| Inside the arm's own declared gaps, in the declared direction | **S-1 93/93; S-2 223/223**. All 159 too-loose error instances (93 + 66) are pure representation defects: repairing the defect alone gives an input the reference accepts. Rules: 1.1 bytes, 2.2 duplicate names, 2.4 integer spelling. S-2's 157 too-strict errors are all in its declared 3.7/3.8 gaps: 84 timetable, 50 cancelled pool, 23 both, **0 outside** |
| Shared errors | 66: all of S-2's too-loose errors are among S-1's |
| Peer differential (S-1 against S-2, no reference) | flags 184 of 250 errors; the 66 shared ones are invisible (both wrong the same way) |
| Oracle writing (6 agent-written oracles, GEN-03 and PKG-01) | 0 errors on 2,787 inputs (`../menagerie/trials/gen03/results/ORACLES-posthoc.json`) |

## 2. Six theses

Each thesis below gives the claim, the evidence, what would falsify it, and
how it ages as models get stronger and cheaper.

### T1. Two kinds of error

- **Commission.** The agent produces a wrong artefact. An independent
  oracle can detect it. In our data, every such error was declared by the
  agent.
- **Omission.** The agent never looks where the fault is. This produces no
  failure signal, and in our data it was shared across all examiners.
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
  Our agent-era measurement is sharper: pooling eight examinations gained
  nothing.
- **Claim.** "Gets better as more agents use it" holds only when use adds
  *independent detectors*:
  - different models;
  - different substrates (parsers, representations);
  - production reality;
  - blind adversarial authors.

  Count detector diversity, not users.
- **Metric.** Every shared library should publish its **pooling curve**:
  the expected union of finds against the number of examiners k. A flat
  curve means a redundant population.
- **Falsifier.** A cross-model examiner on a fresh sealed library finds
  something that N same-model examiners did not (forecast F1).

### T3. Correlation cuts both ways

- **Shared errors transfer perfectly as guards.** S-1's error witnesses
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

- **A witness does not go stale.** It records the input bytes, the
  adjudicated verdict, the detector, the provenance and the scope.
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
  - Automation works when the adjudicators are independent: sealed
    references, a cross-model majority, blind authors. It does not work
    when they are copies.
- **"Gets measurably better as more agents use it"** can be measured with
  the pooling curve and held-out blind libraries. In our data, more
  same-model agents added nothing.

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

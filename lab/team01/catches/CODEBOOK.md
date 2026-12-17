# Codebook for the correction record (fixed before any block was coded)

Source: the explicitly labelled correction blocks of one research lab's public
record, in `blocks.txt`. Each block starts with a line like
`=================== B07 | <file> | line N ===================`.

Unit of coding: one DISTINCT DEFECT that the block concedes or repairs. A block
may hold several defects (often numbered). A block that concedes nothing (it
only restates, or rejects an objection) gets no rows. Do not invent defects:
code only what the text says was wrong.

For each defect give these fields.

- `block`: the block id, e.g. "B07".
- `defect`: at most 18 words, what was wrong.
- `finder`: who first noticed it, as the text says:
  - `OTHER_LAB`  a review by the other lab (a different research group)
  - `GATE`       the gate owner / firewall reviewer
  - `OWNER`      the human owner
  - `OUTSIDE`    an outside implementer or outside model
  - `SELF`       the author, without being told by anyone
  - `UNKNOWN`    the text does not say
- `how`: how it was noticed, as far as the text says:
  - `READ`       by reading text, design or code
  - `RECOMPUTE`  by recomputing or reconciling numbers independently
  - `RUN`        by executing something: a counter-example, a witness, a test, a rerun
  - `CONTACT`    it surfaced when a later step tried to use the thing
  - `UNKNOWN`
- `class`: exactly one.
  - `ARITH`      a number is wrong: miscount, wrong denominator, figures that do not reconcile
  - `DEFN`       a definition or term is inconsistent, or the text does not describe what was computed
  - `OVERCLAIM`  the conclusion is stronger than the evidence: scope, generality or a causal claim
  - `CONTROL`    a control, baseline or comparison is missing; a confound is not excluded
  - `VALIDITY`   the instrument or test does not measure what it is used for: validated in the wrong
                 regime, a test that cannot fail, a check that checks the wrong thing
  - `ASSUMPTION` an unstated or false assumption (independence, exchangeability, identity, ordering)
  - `PROCESS`    custody, chronology, provenance or procedure: what was frozen when, what leaked, what order
  - `CODE`       a bug in code or in an instrument's implementation
  - `OTHER`
- `kind`: `ASSERTION` if something that was stated or built is wrong;
          `OMISSION` if something needed is absent (a missing control, a missing check, an unstated limit).
- `consequence`: the largest effect of the repair.
  - `HEADLINE`  a headline result or verdict was withdrawn or reversed
  - `NUMBER`    a reported number changed, the conclusion stands
  - `WORDING`   text was narrowed or clarified only
  - `PROCEDURE` a procedure, rule or instrument was changed

When two classes seem to fit, choose the one that names what a reviewer would
have had to notice. Write the output as a JSON list of objects with exactly
these seven keys.

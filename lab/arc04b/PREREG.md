# ARC-04b — Can a gate learn to distrust a tool once it can see the tool's track record?

Registered 2026-12-18, after ARC-04's results (lab/arc04/RESULTS.md, commit 17028ef0) and before any ARC-04b model is
trained beyond the smoke runs disclosed in §7. Append-only after commit. Part of the Architectural Intelligence
direction (owner, 2026-12-18): "hybrid internal/external reasoning", and "could an AI dynamically modify its own
cognitive architecture depending on the problem it's solving?"

## 1. Why this follow-up

ARC-04's primary claim A4 failed. A priced gate on an exact symbolic tool did not close on the world where the tool is
wrong (SHIFT). Its gate was 0.395 there and 0.387 on HAW, where the tool is exact. The gate did shut on STATIC, which
its input reveals.

My reading was that the gate never saw the tool's record. It reads the state after layer 0, which is computed from
the tokens alone. The tool's misspecification shows only in how its predictions fared against states that were later
revealed.

That reading is a hypothesis, not a finding. ARC-04b tests it. The same worlds, tool, model, schedule, training
stream and test sets are used. The one change is that the tool's record becomes visible.

## 2. The record (`tasks4b.py`)

ARC-04's `tasks4` is used unchanged. When token t reveals the state o_{t−1}, the record at t is the tool's surprise at
that state:

    surprise = −log(p_tool,t−1(o_{t−1}) + 1e−3) / log(1e3), with a revealed indicator.

Here p_tool,t−1 is the tool's predictive at t−1, made before the reveal. Both values are 0 when nothing is revealed.

Development facts, from 3000 fresh sequences (seed 5):
- On HAW and STATIC the maximum surprise is 0.281, and the tool is never contradicted.
- On SHIFT, 45.9% of revealed states have surprise exactly 1, which is a contradiction. 65.8% of SHIFT positions
  carry the flag.
- The flag rises exactly at the first surprise of 1.

So the record contains the verdict. A model that can see the record can detect a contradiction in principle, by
attending back to any past surprise of 1. Whether training discovers this is the question.

## 3. Arms (`model4b.py`, `train4b.py`)

Every arm is ARC-04's model with D = 64, L = 4, the loop s = 3 → d = 1, and the tool entering at d = 1. Seeds are
0, 1 and 2, with ARC-04's schedule and training stream (40000 + seed).

| arm | routes | how the record is shown | prices (loop, tool) |
|---|---|---|---|
| GS | gated loop and tool, as ARC-04's G | in context: W_ctx·record is added to the token embedding, so the shallow state the gates read can attend over past surprises | 0.03, 0.03 after a 2000-step warm start (gates forced open, no price) |
| GS0 | as GS | as GS | 0, 0 (same warm start) |
| GF | as G | handed to the gate: the contradiction flag is added to each gate's pre-activation with a learned weight; the record is not in context | as GS |
| TS | tool always on, no loop (ARC-04's T) | in context, as GS | – |

The baselines are ARC-04's committed G and T models and their committed evaluation (`../arc04/results/eval4.json`).
They have the same seeds, training stream and test sets.

W_ctx and the flag weights start at zero. With them at zero, GS and GF compute exactly ARC-04's G, so the record's use
must be learned.

GF is a ceiling for the gate: it is handed the verdict rather than the evidence. TS asks whether the record helps the
network discount the tool without any gate.

## 4. Evaluation (`eval4b.py`)

The metrics are eval4.py's, computed the same way, on ARC-04's test sets (seeds 921–923). They are excess NLL over the
exact oracle and accuracy, by kind and over the mixture. On ID the evaluator also reports:
- each route forced off;
- gates by kind from t = 3;
- the tool gate on SHIFT, split by contradiction;
- skip at 0.05.

New and descriptive only:
- for gated arms, the tool gate forced open (`tool_open`);
- under skip, the share of tool calls kept on contradicted SHIFT positions.

## 5. Expectations (my priors), scored by `score4b.py`

All quantities are means over 3 seeds on test-ID.
- G and T are ARC-04's values: G mixture 0.4593, T mixture 0.4571, T SHIFT 1.2961.
- "Gate on contradicted SHIFT" counts positions t ≥ 3 at which the tool has already been contradicted.

- **B1** (primary; the record turns into distrust at the gate). GS's tool gate on contradicted SHIFT is below half of
  its tool gate on HAW. p = 0.55.
- **B2** (ceiling). The same for GF. p = 0.85.
- **B3** (primary; the record makes a better hybrid). GS's mixture excess ≤ 0.98 × G's. p = 0.5.
- **B4** (the record helps without a gate). TS's SHIFT excess ≤ T's SHIFT excess − 0.02. p = 0.6.
- **B5** (distrust without a price). GS0 meets B1's criterion. p = 0.4.
- **B6** (the gated hybrid beats the tool-only baseline that ARC-04's G lost to). GS's mixture excess < T's. p = 0.5.
- **B7**. GF's mixture excess ≤ 0.98 × G's. p = 0.65.

For scale: ARC-04's post-hoc bound shows that switching the tool off on every SHIFT position would take G from 0.4593
to 0.4320, a 5.9% gain. Only about 77% of SHIFT positions from t ≥ 3 are already contradicted. So a gate that acts
on contradiction alone can reach roughly 4–5%.

**Reading rules.**
- If B1 holds, ARC-04's failure was one of visibility, not learnability. Given the record in context, a priced gate
  learns a misspecification check on its own.
- If B1 fails while B2 holds, the gate can use a verdict but did not learn to extract it from the record. This was
  with one layer before the gate and 4000 steps.
- If B2 fails, something other than visibility stops the gate: the price, the warm start or the optimisation.
- If B4 holds while B1 fails, the record is used, but not at the gate.
- If B5 holds, accuracy alone teaches the distrust once the record is visible.
- B3, B6 and B7 say whether any of this is worth having, in excess NLL.

## 6. Prior art (citations can only acquit)

- **Learning to defer** with a cost (Madras, Pitassi & Zemel 2018; Mozannar & Sontag 2020). In those papers the
  deferral model is fed the inputs. Here the question is what evidence about the expert it must see.
- **Posterior predictive checks** (Gelman, Meng & Stern 1996). The surprise record is the raw material of such a
  check.
- **Model monitoring by surprise:** detecting shift from an incumbent model's own residuals or log-loss is standard in
  change-point and drift detection (Page's CUSUM, 1954; Gama et al. 2014's survey of concept drift).
- **Mixture of experts and gated routing:** Shazeer et al. 2017. **Priced computation:** Graves 2016.

The new element is only the measurement: whether a learned, priced gate turns a visible track record into a
misspecification check. None of the above is claimed as new here.

## 7. Development disclosed before registration

These are not part of any result:
- `gradcheck4b.py`. Every new arm's gradients agree with central differences in float64; the worst relative error is
  5.2e−7. model4b with kind G equals model4 exactly.
- The `tasks4b` facts quoted in §2.
- `eval4b.py` run on ARC-04's G_s0 model reproduces every number in ARC-04's eval4.json for that model exactly. This
  was checked before and after the `tool_open` field was added.
- A 200-step smoke run of GS and one of GF (warm start 100, prices 0.03), evaluated with eval4b.py. These runs tested
  the training and evaluation code paths only. I checked their exit codes and output keys and did not look at their
  numbers.

## 8. Run plan (`run4b.sh`)

Three lanes, one per seed. Each trains GS, GF, GS0 and TS (4000 steps each) and then evaluates its four models. Then
`score4b.py`. Models and logs stay outside the repository. CPU only, nice 19, no paid calls, no protected data.

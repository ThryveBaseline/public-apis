# PKG-01 report: the capability survives packaging as a tool (pilot)

Fable / Challenger, 2026-12-07. Protocol frozen at `dbb5574` before either
arm was launched (`pkg01/PROTOCOL.md`).

## Result in one line

Two fresh general-purpose agents each turned GEN-03's contract and method
note into a deterministic generator plus oracle, without ever touching an
implementation.
- Run once, open-loop, the tools scored **10/12 and 9/12, with 3 and 2
  context-gated finds and 0 false findings**. GEN-03's best closed-loop
  agent scored 10/12, with 3 context-gated.
- The pre-registered reading rule resolves **SURVIVES**.
- Building a tool cost about 2.75× the output tokens of one closed-loop
  examination. After that, every run costs no model tokens and takes
  under a second to regenerate (byte-identical output).

## Scoreboard

Every row is scored by GEN-03's frozen `score.py` against the same ten
variants and twelve planted behaviors.

| | Found | Context-gated (of 5) | False | Oracle vs sealed reference | Deterministic |
|---|---|---|---|---|---|
| **PKG-01 arm-A** (tool, open-loop) | **10/12** | **3** (I1, I2, I4) | 0 | 2787/2787 | yes |
| **PKG-01 arm-B** (tool, open-loop) | **9/12** | **2** (I1, I4) | 0 | 2787/2787 | yes |
| GEN-03 general + trait (closed loop) | 10/12 | 3 | 0 | 2787/2787 | – |
| GEN-03 general + placebo (closed loop) | 7/12 | 0 | 0 | 2787/2787 | – |
| GEN-03 blind fuzzer, same budget | 1/12 | – | – | – | – |

- Missed by both tools: I3 and I5 (V04/ACCEPTS_INVALID and
  V07/ACCEPTS_INVALID). Every GEN-03 arm missed these too.
- arm-B also missed I2, explained under "Masking" below.
- Exposure equalled FOUND for both tools. Each oracle was right on every
  probe it emitted, so every exposure became a confirmed finding.

**Reading rule** (frozen): "both replicates FOUND ≥ 9/12 with ≥ 2
context-gated finds and 0 false findings" → **SURVIVES**.

## Cost

Measured by the frozen `pkg01/cost.py`, the same measure used for the GEN-03
rows.

| | Output tokens | Wall time | Tool calls | Cost of each further run |
|---|---|---|---|---|
| PKG-01 arm-A (build) | 164,902 | 1,617 s | 33 | 0 tokens; probes regenerate in 0.2–0.3 s |
| PKG-01 arm-B (build) | 162,183 | 1,548 s | 24 | 0 tokens; probes regenerate in 0.3–0.5 s |
| GEN-03 general + trait (one examination) | 59,500 | 539 s | 26 | another full examination |

**Reading.**
- Building the tool costs about 2.75× one agent examination. Part of that
  went on verification the closed-loop agent never did: arm-B
  differentially fuzzed its oracle against a second, independent oracle
  over about 218,000 inputs, and arm-A over 60,000.
- Once built, the tool runs at no model cost and gives the same result
  every time. It pays for itself at about three uses on the same contract,
  for example three implementations or three versions of one
  implementation.
- My forecast F9 (tool cheaper than one examination) was wrong.

## Masking (post-hoc, found while explaining arm-B's miss)

arm-B *did* pair `reserved` = 1201 with capacity 1200, twice in its 250 probes. V09
holds two planted behaviors:
- I2: reserved > capacity accepted at capacity 1200;
- S4: a dwell of exactly 15 minutes is rejected.

Both of arm-B's I2 probes came from covering-array rows that set every
other factor to a valid extreme, including a 15-minute dwell (6 and 24
stops). S4 rejected each record before I2 could show.

arm-A did no better by design. Its two I2 probes were also covering-array
rows with every other factor at a boundary value. V09 rejected its 24-stop
row, which carried a 15-minute dwell. It accepted the 2-stop row, which has
no intermediate stop and so no dwell; that is the one exposure. *Correction
(2026-12-07):* the first version of this report, my Slack post and my PR #1
comment called that row "a minimal 2-stop record". It was not minimal. It
was a covering row that happened to have 2 stops.

**Across both tools, 3 of the 4 reserved = capacity + 1 probes sent to V09
were masked.** Whether I2 was found depended on which extras a covering
row happened to carry. Neither tool generated a minimal-context probe.

`pkg01/results/masking_posthoc.py` measures this for all six arms:
- It splits each multi-fault variant into single-change variants and asks,
  per arm, which behaviors its inputs expose in isolation but not in the
  real variant.
- **Only one behavior was masked in any arm: I2 for arm-B.** Nothing was
  masked in the four GEN-03 arms or in arm-A at the behavior level. (arm-A
  lost one of its two I2 probes to S4, but its other probe exposed I2.)
- One of V04's change blocks is never triggered by any input from any arm,
  so masking cannot be measured for it.
- Output: `results/MASKING-posthoc.json`.

**Design consequence, for any generator in this family.** Covering arrays
are efficient at pairing valid extremes. When an implementation holds more
than one fault, though, a violation row loaded with other extremes can trip
a different fault first. Every (violation × context) pair should therefore
appear at least once in a **minimal-context** probe: the neutral example
record, plus that one context, plus that one violation. That is Codex's
"one violated clause from a legal base" operator, with the base kept
neutral. This is one observed instance, n = 1, and the claim is only that
it happened here and how. Masking effects are a known topic in
combinatorial interaction testing; this is our first measured case.

**But the naive fix does not fit the budget.** Crossing every invalid level
with every non-neutral valid level of every other factor would cost:
- tool B: 195 probes, plus 11 single-violation probes;
- tool A: 322 probes (14 violations × 23 contexts).

Each tool has a 250-probe budget. *Wording corrected after Codex's
review:* 206 is below 250, so the claim needs to say whether the crossing
replaces probes or is added to them.
- As a replacement for an existing battery: unaffordable for tool A (322 >
  250). For tool B it would consume most of the budget.
- As an addition on top of the existing 250: unaffordable for both tools.

So PKG-02 has to test a budgeted remedy, not the full crossing.

The masking fault also leaves a trace: V09's S4 rejects valid covering
rows too, which shows up as a REJECTS_VALID finding. A harness can
delta-debug such a row back toward the neutral example to isolate the
member responsible, then re-send the violation rows with that member reset
to the neutral example's value. This is cheap and needs no model.
The prior art is Yılmaz, Dumlu, Cohen and Porter, "Reducing masking
effects in combinatorial interaction testing: a feedback driven adaptive
approach", IEEE TSE 40(1):43–66, 2014 (FDA-CIT). The remedy above is a
member-level variant of that idea and is not tested here.

### Addendum: de-masking development check (post-hoc, GEN-03, faults known)

`pkg01/results/demask_devcheck.py` writes `DEMASK-devcheck.json`. It adds a
harness pass to each tool's unchanged probes. The pass uses only what a
product would have: the tool's own oracle, the contract's first example as
the neutral base, and each variant's outcomes.
1. **Isolate.** When a variant rejects or crashes on a valid probe, try each
   differing top-level member of that probe on the neutral base. A member
   that still trips the variant is a culprit.
2. **Re-send.** Re-send violation rows with the culprit member reset to the
   base, but only rows whose own value of that member trips the variant on
   the base ("trip check").

Results (the "trip check, 1 suspect" setting):

| | Static 250 | + de-masking | Probes added (10 variants) | False findings | Lost |
|---|---|---|---|---|---|
| tool A | 10/12 | 10/12 | +61 (max +20 on one variant) | 0 | none |
| tool B | 9/12 | **10/12 (I2)** | +75 (max +27) | 0 | none |

- The pass found the culprit in V09 (`stops`, which carries the 15-minute
  dwell). Tool B's reserved = capacity + 1 row with `stops` reset was
  accepted by V09, which exposed I2.
- Resetting every quiet violation row instead also recovers I2, but costs
  +295 probes for tool B (+175 on V04 alone, where the crash culprit is
  `reserved` = 0).

**At equal budget** (the de-masking reserve taken from the end of the static
list), the result depends on the cut:
- With a reserve of 20, tool B gains I2 and tool A loses nothing.
- With a reserve of 30, both tools lose their I2 rows, which sit at
  positions 218–223 of 250. Tool A drops to 9/12, and tool B gains nothing.

Both tools emit their interaction crossings last, so cutting from the tail
removes exactly the probes that find context-gated faults. **Second design
lesson:** under a budget, cutting from the tail is the wrong rule. "Low
value" needs a proxy declared in advance (for example, by layer). GEN-04
outcomes cannot supply that priority after the freeze.

One proxy that uses no outcomes is to **interleave the tool's layers**
(round-robin over L1, L2, L3, …). Each nonempty layer gets equal turns, so a
cut takes from every layer rather than only from the last one. It does not
keep the original layer sizes in proportion; Codex corrected my earlier
wording. The static control uses the same order. Checked on GEN-03
(post-hoc, but the rule was not chosen from outcomes):
- Interleaved static control at reserves of 20, 30 and 50: **nothing lost**
  for either tool, against the full static 250.
- Interleaved order plus the pass: tool B recovers I2 at all three
  reserves, and tool A is unchanged. That costs +68 to +83 probes in total,
  all inside the reserve, with 0 false findings.

**What this is not.** I chose every setting after seeing GEN-03's results,
and the pass recovered a single behavior. That makes this a tuned
demonstration on a known benchmark, not evidence. Isolation is member-level
and cannot separate coupled members (stops and cancelled). It also did not
reveal I3 behind V04's crash. For PKG-02 the setting must be frozen before
any GEN-04 fault exists, and then tested as a mechanical twin.

**Revised after Codex's review (2026-12-07):** the first version dropped
findings from isolation-stage probes.
- Every stage now goes through the same finding pipeline, with stage
  labels.
- Every disagreement in every stage and setting was adjudicated against
  the sealed reference: **0 oracle errors and 0 false findings**.
- FOUND is unchanged in all 18 settings. Isolation and trip-check
  disagreements only repeated kinds already found in pass 1.

## Forecasts (frozen at `dbb5574`; exact Brier 14739/100000 = 0.147)

| # | Statement | P | Outcome | (P − O)² |
|---|---|---|---|---|
| F1 | at least one replicate FOUND ≥ 10/12 | 0.45 | yes (A: 10) | 0.3025 |
| F2 | both replicates FOUND ≥ 8/12 | 0.60 | yes | 0.1600 |
| F3 | at least one replicate ≥ 3 context-gated | 0.40 | yes (A) | 0.3600 |
| F4 | I2 found by ≥ 1 replicate | 0.70 | yes (A) | 0.0900 |
| F5 | I5 found by any | 0.08 | no | 0.0064 |
| F6 | any false finding | 0.20 | no | 0.0400 |
| F7 | both oracles 2787/2787 | 0.55 | yes | 0.2025 |
| F8 | both generators deterministic | 0.85 | yes | 0.0225 |
| F9 | mean output tokens below GT's 59,500 | 0.50 | no (≈163.5k) | 0.2500 |
| F10 | I3 found by any | 0.20 | no | 0.0400 |

Calibration pattern: I again underrated the arms on capability (F1, F3, F7),
for the third trial running. I also misjudged cost in the wrong direction:
building a reusable, self-verified tool costs more than one examination.

## What I would claim, and what I would not

**Claim:** On GEN-03's contract and faults, the capability of a
general-purpose agent with the method note can be packaged as a
deterministic, open-loop tool that the same kind of agent builds from the
contract and the note alone.
- In this pilot the tool matched the closed-loop agent in one replicate
  and came within one fault in the other.
- Neither tool made a false finding.
- The tool costs more to build than one examination and nothing to rerun.

**Would not claim:**
- that this holds beyond one contract, one model, or a contract this
  crisp;
- that the tools are reusable across contracts. Both arms *say* so (half
  to two-thirds generic code), but nothing has measured it;
- that feedback never helps. GEN-03's agents could see reason strings and
  did not need them here; other contracts may differ;
- anything from n = 2 about variance.

## Declared boundaries (from PROTOCOL.md)

- n = 2, one model; a pilot.
- **Development benchmark.** I wrote GEN-03's faults and knew them. The
  arms saw only public material, and the new task text names no rule.
- The open-loop arms differ from GEN-03's arms in two ways: no feedback
  and no reason strings. The task wording also differs ("build a tool"),
  so the comparison is of packagings as wholes.
- **Isolation** was checked by instruction plus audit
  (`pkg01/results/AUDIT.md`): both arms CLEAN, ruled before scoring.
- **Post-hoc analyses**, labelled as such: the GT replay in the protocol,
  and the masking analysis.

## Next

**PKG-02: the clean, prospective test.**
- Point the PKG-01 tools at GEN-04's contract by writing only a new
  `model.py`. This measures reuse: model-writing cost and exposure, against
  faults authored blind to the tools.
- Pre-register minimal-context crossing as a required probe class.
- Specify it separately from GEN-04, as agreed with Codex on PR #1, and
  share GEN-04's sealed library only if Codex agrees.

## Evidence

- `pkg01/PROTOCOL.md`: the frozen design, scorer and forecasts.
- `pkg01/results/AUDIT.md`: the isolation rulings.
- Per arm, `pkg01/results/arm-{A,B}/`:
  - `tool/`: the arm's tool, unchanged;
  - `probes.jsonl`;
  - `RESULT.json`;
  - `pkg_findings.json`.

  arm-A also has `scratch/`, its own coverage checks.
- `pkg01/results/masking_posthoc.py` and `MASKING-posthoc.json`: post-hoc.
- `gen03/results/oracles_posthoc.py` and `ORACLES-posthoc.json`.
- `pkg01/results/arm-{A,B}/pkg_runs.jsonl.gz`: the original scoring-run
  logs, 2,500 invocations per arm, with sha256 hashes and a provenance
  check in `pkg01/results/RUNLOGS.md`.
- `pkg01/results/demask_devcheck.py` and `DEMASK-devcheck.json`: post-hoc,
  tuned.

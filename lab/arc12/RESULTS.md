# ARC-12 results: a frozen network uses a mechanism its tool invented after training

Registered in `PREREG.md` (commit b7b55d88) before any run on the TEST sets. The blind authors' rules were hashed
and committed (6e01e7a6) before the run. Run once with `run12.sh`; all three hash lists verified; 10 of 10 checks
passed. No deviation from the registration: no step crashed, no author was replaced, no rule was edited.

**Fifteen of sixteen expectations held. The one that failed is the one that matters most outside this testbed.**
On worlds written by authors who had not seen the tool's library, the growing tool gained nothing overall,
because its library reached one of their eight rules.

Thresholds for H1 to H12 came from two development groups, so those twelve are a replication on fresh sets.
H13 to H16 had no development data: the blind rules did not exist when the thresholds were written.

## 1. Verdicts

| | Expectation | Result | Verdict |
|---|---|---|---|
| H1 | One term away, where the tool has grown twice: G12 ≥ 0.65, G ≤ 0.25, every seed | FAR 0.767, 0.768, 0.762 against 0.167, 0.161, 0.166; NEAR 0.744, 0.746, 0.747 against 0.143, 0.141, 0.140 | held |
| H2 | Two terms away, grown three times: G12 ≥ 0.60, G ≤ 0.25 | 0.714, 0.713, 0.720 against 0.144, 0.148, 0.147 | held |
| H3 | The frozen network follows the regrown tool within 0.03 | largest gap 0.006 | held |
| H4 | Combined excess: GP_RESET − G12P ≥ 0.04, every seed | 0.069, 0.069, 0.069 | held |
| H5 | New worlds: NEAR ≥ 0.15, TWO ≥ 0.03 | 0.356, 0.356, 0.357; 0.074, 0.074, 0.073 | held |
| H6 | Outside the library: G12 − G ≥ +0.10; G12P − GP_RESET ≤ +0.08 | +0.203; +0.034 on every seed | held |
| H7 | Lazy growth loses no accuracy: G12P − GFP ≥ −0.010; TOOL − FLAT ≥ −0.015 | +0.0051; −0.0058 | held |
| H8 | System against system: GFP − G12P ≥ 0.04; GF − G12P ≥ 0.015 | +0.095; +0.044 | held |
| H9 | Without evidence weighting each has its side | outside +0.456, +0.646, +0.411; inside +0.140, +0.138 | held |
| H10 | Cost, ladder over flat: ≤ 0.03 on the four standard sets, ≤ 0.5 on any designed set | 0.011; 0.333 | held |
| H11 | Running out is announced and is real: ≥ 3% of BEYOND; accuracy there ≤ 0.25 | 5.8%; 0.181, 0.171, 0.180 | held |
| H12 | Premature trust on FAR: G12 ≥ 4.0; G12P between 1.5 and 3.0 | 6.34, 6.38, 6.48; 2.23, 2.23, 2.23 | held |
| H13 | Blind worlds, no harm: G12P − GP_RESET ≤ +0.05 | +0.004 | held |
| H14 | Blind worlds, gain: G12P − GP_RESET ≤ −0.03 | +0.004 | **failed** |
| H15 | Reach is partial: at least one blind rule within and one beyond | 1 within, 7 beyond | held |
| H16 | Reach decides: within ≥ +0.15; beyond ≥ −0.12 | +0.505; −0.071 | held |

Excess is log loss above the exact oracle's. Accuracy is over positions 3 to 23. The full tables are in
`results/score12.txt`; every number below is from it unless marked.

Systems: G is the tool model of ARC-08 fed the tool it was trained with (one growth). G12 is the same frozen
weights fed the ladder (up to three growths). P is the plain model. GP_RESET is ARC-10's system. G12P weighs G12
against P by the evidence in the problem. TOOL is the ladder alone. FLAT, GF and GFP use all rungs from the start.

## 2. The frozen network follows a tool that has grown past anything it was trained with

| Accuracy where the tool has grown past the first growth | G | G12 | TOOL | Exact oracle |
|---|---|---|---|---|
| FAR, one term away (23% of positions) | 0.165 | 0.766 | 0.764 | 0.995 |
| NEAR, one term away, new worlds (28%) | 0.141 | 0.745 | 0.750 | 0.958 |
| TWO, two terms away (7%) | 0.146 | 0.716 | 0.717 | 1.000 |

The weights were trained on three kinds of world on which the tool never grows. They had never seen a grown tool
of any kind. Fed one that has grown twice or three times, they follow it to within 0.006 of its own accuracy.
ARC-11 measured the same state at 16% and said a tool that grows again might recover it. It does.

The gap to the oracle (0.77 against 0.99) is not the network's. It is the tool's: after two growths the tool
holds 7,056 candidate laws and the sequence has not yet told them apart.

## 3. At system level

| Excess log loss | GP_RESET (ARC-10) | G12P | Difference |
|---|---|---|---|
| Combined (ID, NOVEL, OUT, FAR) | 0.309 | 0.240 | −0.069 |
| ID | 0.097 | 0.097 | 0 |
| NOVEL | 0.118 | 0.118 | 0 |
| OUT | 0.247 | 0.247 | 0 |
| FAR | 0.773 | 0.497 | −0.276 |
| NEAR | 0.770 | 0.414 | −0.356 |
| TWO | 0.502 | 0.428 | −0.074 |
| BEYOND | 0.723 | 0.756 | +0.034 |
| BLIND | 1.149 | 1.154 | +0.004 |

Where the tool does not grow a second time the two systems are identical (check 6: largest difference 0). The
ladder costs nothing on the worlds the earlier tool already handled.

Accuracy over whole sets moves less than the table of section 2 suggests: FAR 0.514 to 0.671 (oracle 0.862),
NEAR 0.434 to 0.626 (0.780), TWO 0.652 to 0.698 (0.862). The tool has to be contradicted twice before it reaches
the right rung, and by then much of the sequence is over. On TWO it reaches the right rung on 7% of positions.

**Premature trust (H12).** On FAR there is a stretch where the first growth is still alive in a world it does not
fit. G12 alone has an excess of 6.4 there. Weighed against the plain model, 2.23. Evidence weighting does not
remove the error; it bounds it.

## 4. Growing lazily against holding everything from the start

On the first 500 sequences of each designed set:

| | Flat space | Ladder |
|---|---|---|
| Tool alone, accuracy, mean of seven sets | 0.704 | 0.699 |
| System with the plain model, accuracy | 0.703 | 0.709 |
| System, combined excess | 0.327 | 0.231 |
| Trajectory-steps followed, four standard sets | 1 | 0.011 |
| Seconds per 1,000 sequences, ID | 166 | 0.2 |
| Seconds per 1,000 sequences, TWO | 136 | 27 |

The ladder answers as often as the flat space and costs about a hundredth as much where the world is familiar.
Without evidence weighting neither wins everywhere (H9): the flat network is better outside the grammar by 0.41
to 0.65 in excess, the ladder inside it by 0.14.

The flat space's prior (equal mass on each rung) is one choice. These comparisons hold for that choice only.

## 5. Outside the library

On BEYOND the ladder climbs three times, is contradicted three times, and says so on 5.8% of positions. Accuracy
there is 18%, close to a blind guess. The weight the system puts on the tool model falls to 0.12 there.

The longer ladder costs more than the short one when the world is outside both: G12 alone is worse than G by
0.203. Inside evidence weighting that shrinks to 0.034.

## 6. The blind worlds: where it failed

Three fresh assistant instances each wrote four rules from `BLIND_BRIEF.md`. Each reported using no tools.

**They were not independent.** All three wrote the same first rule (a second difference, "inertia"). Two wrote
the same pursuit rule and two the same wrap rule. Of twelve rules, eight were distinct. The registration
disclosed that the authors share a model family with the library's author; this is the measured size of that.

**The library reached one of the eight.**

| Blind rule | In the library | GP_RESET | G12P | Accuracy GP_RESET to G12P | Oracle |
|---|---|---|---|---|---|
| inertia: 2x − y + u | rung 2 | 1.396 | 0.890 | 0.141 to 0.402 | 0.761 |
| gain_product: a x u + c | no | 1.297 | 1.363 | 0.143 to 0.155 | 0.724 |
| gain_reset: x (u + a) + c | no | 1.262 | 1.328 | 0.152 to 0.161 | 0.714 |
| square_drive: a (x + u)² + c | no | 1.319 | 1.393 | 0.154 to 0.156 | 0.723 |
| chase: step toward u | no | 1.729 | 1.800 | 0.117 to 0.140 | 0.955 |
| collatz_sum: halve or triple x + u | no | 1.701 | 1.781 | 0.137 to 0.149 | 0.933 |
| wrap_kick: carry of x + u | no | 1.374 | 1.438 | 0.179 to 0.172 | 0.797 |
| median_drift: median of x, y, u | no | 1.484 | 1.563 | 0.138 to 0.140 | 0.819 |

On the one rule within reach the gain is 0.505, in line with the designed worlds one term away (0.50 to 0.65).
On each of the seven others
the ladder loses 0.064 to 0.080: it climbs, finds laws that fit for a while, and is contradicted. The two cancel:
+0.004 overall.

*Arithmetic on the table above, not a registered result:* with a gain of 0.505 inside and a loss of 0.071
outside, the ladder breaks even when about one rule in eight is within reach. One in eight is what the authors
wrote.

**What the seven are** (read after the run):

- Two are bilinear laws with no separate input term (`a x u + c`, `x u + a x + c`). The library has the term
  `u x`. The ladder cannot use it alone because it requires a coefficient of 1 to 6 on `u`, a restriction
  inherited from ARC-08's affine family and never examined. One inherited constant excluded a quarter of the
  blind rules.
- One is a square of a sum. Expanded it needs `x²`, `u x` and `u²`: three terms where the ladder stops at two,
  and `u²` is not in the library.
- Four use a comparison, a floor division or a median. Over seven states every rule is some polynomial, so a
  library of monomials can express them in principle. They are long polynomials, and that is the obstacle.

**Why a longer ladder would not fix it** (a count from the design, not a measurement). A sequence reveals about 8
states, which is 22.6 bits. Telling apart the laws and starting states of each rung takes up to 8.6 bits for
the grammar, 10.8 for the affine rung, 18.4 for one term and 21.6 for two. A rung with three terms would take
23.6: more than one sequence holds. Within a single problem the ladder is already near the end of what can be identified.
Anything further has to come from evidence gathered across problems.

**What H14's failure means,** in the words registered before the run: "the library is too narrow to matter on
worlds it was not built around." The designed worlds of sections 2 to 4 show that the mechanism works. They do
not show that this library is general, and the blind worlds show it is not.

## 7. Withholding

Reported without an expectation. With a floor of 0.5 on accuracy and all eight sets pooled, the controller of
ARC-11 lets G12P answer on 95.4% of positions and withholds on 3.2% of the positions at the second growth, 85.7% at the top rung and
94.8% of those announced as spent. Accuracy on what it answers is 0.680, against 0.662 answering always. Withholding by
G12P's own confidence at the same coverage reaches 0.687. The announced state is not better than the model's own
confidence here; it is nearly as good and needs no model output.

## 8. What this says about the owner's questions

- *Could an AI dynamically modify its own cognitive architecture depending on the problem?* Here the tool does,
  by a general rule and only when contradicted, and a network frozen before any of that existed uses the result.
  The modification is cheap where it is not needed and announced when it has run out.
- *Could a smaller model with an enhanced architecture outperform a larger conventional one?* On worlds within
  the library's reach, the small frozen model with the ladder is right 77% of the time where it was right 16%.
  No retraining was involved. On worlds outside the library the enhancement is worth nothing.
- *Recognising that existing ways of thinking are insufficient.* The system recognises it reliably (sections 5
  and 7). Developing a new mechanism is as good as the library it draws on, and this library was narrow in ways
  its author did not see until others wrote the test.

## 9. Limits

- The designed worlds were written by the library's author. Only BLIND tests reach, and BLIND failed.
- The blind authors share a model family with the library's author and converged on each other's rules. Authors
  from other labs would be a harder and fairer test. `BLIND_BRIEF.md` is the whole of what an author needs; rules
  offered by others will be run with this frozen code on a fresh seed and reported as a labelled addition.
- Eight blind rules is a small sample. "One in eight" has a wide interval.
- Section 6's reading of the seven rules and the break-even figure were made after the run.
- H1 to H12 replicate development. They were expected.
- A toy with exact answers. The pattern may carry over; the numbers will not.

## 10. Files

- `PREREG.md`, `FREEZE.sha256`: the registration and the hashes of everything it froze.
- `blind/`: the authors' files as received, their own descriptions, and `BLIND.sha256`.
- `results/score12.txt`: every table and verdict. `results/analysis12.json`: the numbers behind it.
- `results/reach12.json`, `results/reach12_log.txt`: which rules the library holds, computed from the rules alone.
- `results/blind12_log.txt`: the vetting of the twelve rules.
- `results/check12_log.txt`: the ten checks.
- `results/positions12.npz`: right or wrong at every position for each system, with states and masks.
- `results/test12.sha256`: hash of the predictions file (143 MB, not committed).
- `results/build12_log.txt`, `results/analyse12_log.txt`: run logs.

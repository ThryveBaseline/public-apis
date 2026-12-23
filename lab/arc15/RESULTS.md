# ARC-15 results: invention outside the toy

Registered in `PREREG.md` and frozen, together with the eight blind authors' files, at commit 0bf6b68a: before the
test seeds were used and before any blind quantity was run. Run once with `run15.sh` from that commit, with no
overrides, on the registered seeds: 74 minutes on four processes. The script verified both hash lists. Every step
returned 0 (`results/run15_log.txt`), the check log shows 9 of 9 checks passed, and there is no CHECK-FAIL line.
Nothing crashed and nothing was rerun.

**Twenty of the twenty-one expectations held and one failed. None was void.** That count needs six
qualifications.

- H1 to H14 are about quantities this lab wrote. Their true terms are among the tool's candidates (except the
  one quantity of H14, which no candidate equals), and all
  fourteen had been seen to hold in a rehearsal on other seeds. They say the instrument works and replicates.
  Three held near an edge: H11 at its limit (a difference of 4, limit 4), H14 at -0.085 against a floor of
  -0.10, and H3 with one miss that is the largest single failure in the run (section 3).
- The blind test is H15 to H21. Six held. H21, a cost this lab predicted, failed.
- Most of the blind gain sits on 9 of the 31 quantities kept. Those 9 are within reach of the candidates by a
  measure fixed before the run, and on them the outside hit rate rose by 0.27. On the 15 beyond reach it rose
  by 0.01 to 0.03. Of the gains of 0.10 or more with an interval above zero, 8 of 11 with a shared window and
  9 of 13 with windows spread are within reach. What limits the tool most is what its candidates can express.
- "Identified" means a function that agrees with the true term at 0.98 on the whole box. It does not mean the
  author's formula was recovered. Of the 9 within reach, 6 are members of a candidate family as their authors
  wrote them. The other 3 were matched by a smooth stand-in (section 4).
- The streams of the two authors from other labs gained little with a shared window: +0.024 and +0.040 on the
  systems that miss a term, both with intervals that include zero. In one of them the systems that needed no
  new term lost 0.101, and the tool with pooling scored below the arm without it. With windows spread the same
  two streams gained +0.047 and +0.135 (section 5).
- The lab's six authors are fresh instances of the model family that wrote the tool. One of their 24
  quantities repeated another. Their four streams gained +0.11 in both modes.

All figures are on the second half of each stream (systems 301 to 600). A hit is a test point predicted within
0.25 of the clean response. "Outside" means test points outside the system's training window. A kind's gain is
INV's outside hit rate minus BASE's on that kind's systems; intervals are 95% intervals from resampling
systems. A stream-mode is one stream read in one window mode. Levels are not compared across the two modes,
because their geometry differs. Every number below is from `results/score15.txt`,
`results/analyse15_log.txt`, `results/cohort15.txt` or `results/summary15.txt` unless it is marked.

Arms: BASE is the tool with invention off. INV is the tool: every 100 systems it scores 2,701 candidate terms
in 698 families by the evidence pooled over the last 400 systems, and adopts a hypothesis whose evidence passes
14.7 and beats its row-shuffled twins by the same margin. NULL is INV with every candidate's values shuffled
within each system. BIG has the same candidates and no pooling: each system weighs them alone. GIVEN has the
right classes from the first system. ORC is the oracle for eight noisy points when the form of the law is known.

Three checks made after the outcome follow up the largest miss of the run (sections 11 to 13). Each had its
expectations committed before it ran. The limit this lab first named as the cause is not the cause. The cause
is the first screen of the tool's search, and widening that screen on the one stream concerned removes the
miss.

## 1. Verdicts

| | Expectation | Result | Prior | Verdict |
|---|---|---|---:|---|
| H1 | INSIDE: INV adopts nothing in either mode and its scores are BASE's exactly | nothing adopted; scores identical; best evidence 2.9 and 2.5 against 14.7 | 0.85 | held |
| H2 | NULL adopts at most one hypothesis over all stream-modes | 0 in 204 searches over 34 stream-modes; best evidence 6.8 | 0.80 | held |
| H3 | CONST and NOISElo: at least 10 of 12 kinds identified; the dial for `sin(3.3 x3)` within 0.03 of 3.3 in at least 3 of 4 | 11 of 12; dials 3.295, 3.291, 3.299; in the fourth the term was not found | 0.75 | held |
| H4 | CONST: a gain of at least 0.20 on the kinds that miss a term, both modes | +0.359; +0.257 | 0.85 | held |
| H5 | At least 9 of 12 planted single terms identified | 12 of 12, each at 1.000 | 0.80 | held |
| H6 | At least 8 of 12 planted families adopted as a FAMILY of that name | 12 of 12 (3 of them identified by the median rule) | 0.70 | held |
| H7 | A dial that is one number for the fleet is held by a TERM in at least 20 of 24; a dial for each system by a FAMILY in at least 12 of 18 | 24 of 24; 15 of 18 | 0.70 | held |
| H8 | Six streams, both modes: INV's mean gain at least 0.15 and at least 0.07 above BIG's | +0.212; BIG +0.066; difference +0.146 | 0.80 | held |
| H9 | Same streams: INV's mean gain at least 0.70 of GIVEN's | +0.212 against +0.246: 0.86 | 0.70 | held |
| H10 | Twins: at least 11 of 16 identified, at least 5 of 8 with a shared window | 16 of 16; 8 of 8 | 0.75 | held |
| H11 | Predicted null: the numbers identified with a shared window and with windows spread differ by at most 4 over the 35 lab-written kinds | 30 and 26: a difference of 4 | 0.65 | held, at its limit |
| H12 | Noise: gains ordered 0.03 > 0.1 > 0.3 > 0 in both modes; `sin(3.3 x3)` identified at 0.3 in both | shared +0.537, +0.359, +0.094; spread +0.333, +0.257, +0.070; identified in both | 0.70 | held |
| H13 | Price: systems inside the language, lab streams other than INSIDE: mean between -0.03 and +0.03, no stream-mode below -0.10 | mean -0.018; from -0.074 to +0.032 over 20 stream-modes | 0.75 | held |
| H14 | Predicted null: `1/(x1+x2+x3)`, which no candidate equals: gain between -0.10 and +0.05 in both modes | -0.010; -0.085 | 0.75 | held |
| H15 | Blind kinds within reach: at least half identified in each mode | 8 of 9; 9 of 9 | 0.60 | held |
| H16 | The same kinds: mean gain at least 0.10 in each mode | +0.269; +0.265 | 0.65 | held |
| H17 | Predicted null: blind kinds beyond reach: mean gain within 0.08 of zero in each mode | +0.012; +0.027, over 15 kinds | 0.70 | held |
| H18 | The class predicts the outcome for at least 65% of kind-modes | 44 of 48 | 0.60 | held |
| H19 | Streams of the lab's authors: mean gain on the kinds that miss a term at least 0.05 in each mode | +0.114; +0.107 | 0.65 | held |
| H20 | At least one quantity by an author of another lab gains 0.10 with its interval above zero | 3 of 8: `overflow_loss`, `beer_lambert`, `laminar_turbulent_friction` | 0.60 | held |
| H21 | Predicted cost: blind kinds near or beyond reach: INV's log loss outside worse than BASE's in more than half of the kind-modes | 18 of 42 | 0.55 | **failed** |

The priors sum to 14.9 and twenty held; on the blind test alone they sum to 4.35 of 7 and six held (both sums
by hand from the table). As in ARC-13 and ARC-14 the lab's priors were too low on what rehearsals had already
shown. The expectation that failed is the one that had the lowest prior.

## 2. The instrument

**Checks** (`results/check15_log.txt`), 9 of 9:

- C1: 3,456 raw members, 698 families, 2,701 members, and the registered hash of their names.
- C2 and C3: the tool's evidence equals the direct Gaussian density to 7.1e-15, and its rank-one update equals
  the full model to 1.2e-12.
- C4: with invention off the tool does not depend on the candidates: its predictions are identical with all but
  one family removed.
- C5: both shuffles keep every value within its system; 0.88 of entries moved.
- C6: inside points are inside and outside points outside on every coordinate, in both modes. The mean distance
  beyond the window is 0.497 with a shared window and 0.334 with windows spread.
- C7: one stream regenerated from its seed is identical, and INV's score on it recomputed from the stored
  predictions is the stored 0.4497.
- C8: the first 140 systems of a stream read alone give the stored predictions to 4.1e-07, across a search that
  adopted two hypotheses. Nothing a system is scored on has seen later systems.
- C9: the 8 twins, on fresh points: least agreement inside the shared window 0.9938, most on the box 0.872.

**Shuffled candidates are not adopted.** NULL ran the same 204 searches as INV and adopted nothing. Its best
evidence anywhere was 6.8 against a threshold of 14.7. INV adopted 134 hypotheses, 96 as a term and 38 as a
family, 70 of them at the first search. The weakest of the 134 had evidence 14.9 (read directly from
`results/analysis15.json`).

**Nothing to invent, nothing invented.** On the stream whose systems are all inside the language INV adopted
nothing in either mode and its predictions are BASE's exactly.

**The limit of eight classes never bound.** The most held at the end of a stream was 7, in four stream-modes.

## 3. Quantities the lab wrote

Outside hit rate on the systems that miss a term, second half:

| stream | windows | BASE | BIG | INV | GIVEN | ORC | INV minus BASE [interval] | systems inside the language, INV minus BASE | adopted | seconds INV |
|---|---|---:|---:|---:|---:|---:|---|---|---:|---:|
| INSIDE | shared | 0.399 | 0.378 | 0.399 |  | 0.638 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | 0 | 230 |
| INSIDE | spread | 0.495 | 0.485 | 0.495 |  | 0.801 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | 0 | 234 |
| BROAD | shared | 0.163 | 0.275 | 0.373 | 0.380 | 0.733 | +0.210 [+0.153, +0.269] | +0.015 [-0.026, +0.058] | 4 | 276 |
| BROAD | spread | 0.277 | 0.290 | 0.406 | 0.446 | 0.787 | +0.128 [+0.083, +0.175] | -0.030 [-0.055, -0.006] | 3 | 276 |
| DIAL | shared | 0.145 | 0.338 | 0.436 | 0.444 | 0.807 | +0.291 [+0.216, +0.365] | +0.003 [-0.031, +0.038] | 3 | 237 |
| DIAL | spread | 0.240 | 0.290 | 0.441 | 0.455 | 0.751 | +0.201 [+0.149, +0.256] | -0.021 [-0.049, +0.007] | 3 | 244 |
| CONST | shared | 0.129 | 0.178 | 0.489 | 0.498 | 0.768 | +0.359 [+0.291, +0.428] | +0.032 [-0.011, +0.075] | 3 | 236 |
| CONST | spread | 0.195 | 0.231 | 0.452 | 0.557 | 0.813 | +0.257 [+0.203, +0.313] | -0.013 [-0.040, +0.014] | 3 | 232 |
| PLANT1 | shared | 0.205 | 0.252 | 0.355 | 0.378 | 0.729 | +0.150 [+0.102, +0.196] | -0.011 [-0.057, +0.035] | 4 | 275 |
| PLANT1 | spread | 0.323 | 0.338 | 0.492 | 0.556 | 0.859 | +0.169 [+0.124, +0.216] | -0.057 [-0.089, -0.025] | 6 | 320 |
| PLANT2 | shared | 0.135 | 0.245 | 0.318 | 0.338 | 0.713 | +0.183 [+0.115, +0.244] | -0.074 [-0.129, -0.016] | 5 | 289 |
| PLANT2 | spread | 0.245 | 0.282 | 0.425 | 0.491 | 0.817 | +0.180 [+0.130, +0.232] | +0.017 [-0.018, +0.052] | 7 | 353 |
| PLANT3 | shared | 0.164 | 0.254 | 0.370 | 0.391 | 0.759 | +0.205 [+0.150, +0.264] | -0.017 [-0.053, +0.019] | 4 | 289 |
| PLANT3 | spread | 0.204 | 0.242 | 0.411 | 0.446 | 0.830 | +0.207 [+0.163, +0.253] | -0.031 [-0.071, +0.010] | 6 | 318 |
| NOISElo | shared | 0.307 | 0.454 | 0.844 | 0.852 | 0.976 | +0.538 [+0.464, +0.611] | +0.028 [-0.001, +0.057] | 3 | 267 |
| NOISElo | spread | 0.362 | 0.480 | 0.695 | 0.884 | 0.981 | +0.333 [+0.284, +0.386] | -0.002 [-0.028, +0.025] | 3 | 252 |
| NOISEhi | shared | 0.101 | 0.148 | 0.196 | 0.221 | 0.363 | +0.094 [+0.045, +0.144] | -0.017 [-0.060, +0.021] | 3 | 254 |
| NOISEhi | spread | 0.164 | 0.158 | 0.234 | 0.263 | 0.394 | +0.070 [+0.033, +0.106] | -0.041 [-0.068, -0.016] | 2 | 210 |
| AMBIG1 | shared | 0.125 | 0.437 | 0.593 | 0.590 | 0.796 | +0.467 [+0.405, +0.528] | +0.003 [-0.041, +0.047] | 4 | 215 |
| AMBIG1 | spread | 0.160 | 0.355 | 0.623 | 0.631 | 0.859 | +0.462 [+0.401, +0.520] | -0.045 [-0.084, -0.011] | 4 | 234 |
| AMBIG2 | shared | 0.089 | 0.398 | 0.550 | 0.553 | 0.762 | +0.461 [+0.401, +0.524] | -0.034 [-0.085, +0.017] | 4 | 205 |
| AMBIG2 | spread | 0.099 | 0.328 | 0.562 | 0.567 | 0.793 | +0.462 [+0.406, +0.519] | -0.065 [-0.109, -0.020] | 4 | 191 |

GIVEN is not defined for INSIDE. "Adopted" counts INV's hypotheses; NULL adopted none anywhere.

**A constant of nature is found, up to what the data can tell apart.** The fleet-wide dial of `sin(3.3 x3)`
came out as 3.295, 3.291 and 3.299 in three of the four stream-modes that test it, and as 3.310 and 3.313 at
the highest noise. For the two smooth terms, in the same four stream-modes, the tool as often adopted a
different function that agrees at 0.987 or better: `exp(-1.7 x1)` was found as `exp(-1.748 x1)`, `exp(-1.737 x1)` and `exp(-1.693 x1)`, and once as
`x1^-1.132` (agreement 0.995); `x2^0.4` was found once as `x2^0.4122` and otherwise as `exp(-0.535 x2)`,
`x2/(2.474+x2)` and `x2 tanh(x2)` (0.998, 0.999, 0.987). The fleet pinned down the constant of the
distinctive family in five of six stream-modes (the sixth is the largest miss, below) and settled for an
equivalent where many smooth curves coincide.

**The largest miss.** At noise 0.03 with windows spread, the first search adopted `x3 cos(2.652 x3)` for the
kind whose term is `sin(3.3 x3)`, with evidence 89.5. It agrees with the true term at 0.613 on the box. The
right term was never adopted in the five later searches: no candidate reached the threshold again (the best
was 11.8). INV's outside hit rate on that kind is 0.193, against 0.857 for GIVEN and 0.067 for BASE, and its
log loss outside is 3.72 against BASE's 2.45. Once the quadratic library is taken out, the adopted function
agrees with the true one at 0.983 on the box and 0.999 inside the shared window: it is the true term plus something
the library can supply. An adopted class may use at most two library features beside its term, so that
equivalence does not make it a usable substitute for systems that have features of their own. This reading is
consistent with the registered output and has not been tested by a replay. H3 held (11 of 12); this is the
twelfth. *[Post-hoc 1, section 11, tested this reading before this file was committed, and it failed. The
paragraph is left as drafted. Sections 12 and 13 find the cause in the first screen of the search.]*

**Planted terms and families.** All 12 planted single terms were identified at 1.000, each within the true
term's own family, with the dial recovered to within 0.03 where there is one (`0.2576` and `0.2905` for
`0.2785`; `0.9918` and `0.9891` for `0.9878`). All 12 planted families were adopted as a FAMILY of the right
name. Their members cover a per-system dial poorly: the median agreement with five draws was 0.986, 0.999,
0.737, 0.999, 0.859, 0.903, 0.429, 0.890, 0.928, 0.857, 0.527 and 0.848, so 3 of the 12 are identified. For
the oscillating families even GIVEN gains little (`sin(t x2 x3)`: BASE 0.043, INV 0.109, GIVEN 0.173, oracle
0.639). GIVEN holds the family's whole finer grid and gains little as well, so the eight members INV keeps are
not the whole reason. The lab's reading, untested, is that eight points cannot pin a frequency that differs in
every system. The registration disclosed this limit.

**A constant against a property of the system.** Where the dial is one number for the fleet, the class holding
the best member was a TERM in 24 of 24. Where every system has its own dial it was a FAMILY in 15 of 18. The
three misreadings are DIAL kinds read as one fleet-wide member: `x2^-1.461` and `1/(1+x3^2)` with a shared
window, `x1/(0.5625+x1)` with windows spread.

**Twins.** All 16 terms that have a look-alike inside the shared window were identified, 8 of 8 with a shared
window. In 15 the adopted member belongs to the true term's own family. None of the registered twins was
adopted.

**Noise.** The gain falls from +0.537 to +0.359 to +0.094 with a shared window as the noise goes from 0.03 to
0.1 to 0.3, and from +0.333 to +0.257 to +0.070 with windows spread. At 0.3 both intervals are still above
zero ([+0.045, +0.144] and [+0.033, +0.106]).

**Pooling.** Over BROAD, DIAL, CONST and the three PLANT streams INV gained +0.212 where BIG, with the same
candidates and no fleet, gained +0.066, and GIVEN +0.246. Over all 20 lab-written stream-modes other than
INSIDE, INV was above BIG on the systems that miss a term in every one, by +0.165 on average.

**The quantity no candidate equals.** `1/(x1+x2+x3)` lost 0.010 [-0.025, +0.004] with a shared window and
0.085 [-0.133, -0.038] with windows spread, where its log loss outside rose from 1.60 to 1.89. GIVEN, which
holds only the right classes for the stream's other kinds, lost almost as much there (0.233 against BASE's
0.297; log loss 1.83). The loss comes from added classes competing for a system they do not describe, whether
or not they were invented.

## 4. The blind test

Eight authors wrote 32 quantities before the registration existed. None reported having seen the tool or its
candidates; the registration's disclosures about what they had seen stand. The build
dropped one as a repeat of another (`shannon_capacity`, by author 4, is `rocket_delta_v`, by author 2). The
class of each of the 31 kept was computed from its formula alone, before any prediction: 8 `term`, 1 `family`,
6 `near`, 15 `beyond`, 1 `language`. "Within reach" below means `term` or `family`: 9 quantities.

Outside hit rate, second half. Agreement is that of the best adopted member with the true term on the box (for
a dial per system, the median of five draws). Authors 1 to 6 are the lab's; 7 and 8 are from other labs.

| quantity | author | class | shared: BASE to INV (oracle) | gain [interval] | agreement | spread: BASE to INV (oracle) | gain [interval] | agreement |
|---|---:|---|---|---|---:|---|---|---:|
| `arrhenius_factor` | 1 | term | 0.166 to 0.416 (0.742) | +0.250 [+0.139, +0.366] | 1.000 | 0.287 to 0.497 (0.805) | +0.211 [+0.111, +0.311] | 1.000 |
| `autocatalytic_s_curve` | 1 | near | 0.123 to 0.162 (0.508) | +0.038 [-0.005, +0.090] | 0.980 | 0.313 to 0.395 (0.897) | +0.082 [-0.010, +0.172] | 0.980 |
| `tanks_in_series_pulse` | 1 | beyond | 0.169 to 0.297 (0.726) | +0.129 [+0.006, +0.254] | 0.552 | 0.163 to 0.274 (0.840) | +0.112 [+0.037, +0.184] | 0.600 |
| `shrinking_core` | 1 | beyond | 0.234 to 0.237 (0.754) | +0.003 [-0.080, +0.091] | 0.820 | 0.246 to 0.204 (0.738) | -0.042 [-0.119, +0.027] | 0.912 |
| `newton_cooling` | 2 | term | 0.267 to 0.586 (0.781) | +0.319 [+0.161, +0.483] | 1.000 | 0.270 to 0.567 (0.930) | +0.296 [+0.156, +0.448] | 1.000 |
| `rocket_delta_v` | 2 | term | 0.279 to 0.505 (0.855) | +0.226 [+0.103, +0.353] | 0.998 | 0.239 to 0.534 (0.889) | +0.295 [+0.211, +0.386] | 0.999 |
| `driven_resonance` | 2 | beyond | 0.071 to 0.086 (0.700) | +0.014 [-0.014, +0.052] | 0.410 | 0.208 to 0.192 (0.858) | -0.017 [-0.086, +0.042] | 0.399 |
| `convection_onset` | 2 | beyond | 0.156 to 0.117 (0.761) | -0.039 [-0.122, +0.036] | 0.872 | 0.184 to 0.223 (0.803) | +0.039 [-0.029, +0.103] | 0.897 |
| `first_order_elimination` | 3 | term | 0.028 to 0.490 (0.777) | +0.462 [+0.310, +0.605] | 1.000 | 0.172 to 0.431 (0.778) | +0.259 [+0.156, +0.369] | 1.000 |
| `hemoglobin_oxygen_content` | 3 | near | 0.231 to 0.334 (0.722) | +0.103 [-0.003, +0.194] | 0.988 | 0.232 to 0.418 (0.786) | +0.186 [+0.091, +0.291] | 0.988 |
| `renal_tm_spillover` | 3 | near | 0.074 to 0.048 (0.413) | -0.026 [-0.068, +0.003] | 0.867 | 0.420 to 0.353 (0.853) | -0.067 [-0.167, +0.013] | 0.891 |
| `tuned_resonance_gain` | 3 | beyond | 0.085 to 0.112 (0.664) | +0.027 [-0.012, +0.070] | 0.752 | 0.095 to 0.156 (0.949) | +0.062 [+0.015, +0.110] | 0.781 |
| `rlc_bandpass_gain` | 4 | beyond | 0.139 to 0.239 (0.750) | +0.100 [+0.008, +0.200] | 0.812 | 0.170 to 0.248 (0.919) | +0.078 [+0.004, +0.159] | 0.860 |
| `diode_clipped_divider` | 4 | beyond | 0.137 to 0.173 (0.597) | +0.037 [-0.010, +0.093] | 0.846 | 0.206 to 0.200 (0.872) | -0.006 [-0.062, +0.047] | 0.221 |
| `standing_wave_envelope` | 4 | beyond | 0.082 to 0.093 (0.842) | +0.011 [-0.009, +0.031] | 0.024 | 0.067 to 0.065 (0.967) | -0.002 [-0.016, +0.009] | 0.229 |
| `mm1_queue_content` | 5 | term | 0.232 to 0.605 (0.827) | +0.373 [+0.254, +0.493] | 0.999 | 0.273 to 0.585 (0.873) | +0.312 [+0.206, +0.421] | 1.000 |
| `fixed_charge_notch` | 5 | beyond | 0.161 to 0.118 (0.727) | -0.042 [-0.076, -0.012] | 0.267 | 0.100 to 0.100 (0.881) | +0.000 [-0.019, +0.025] | 0.245 |
| `logit_share` | 5 | near | 0.310 to 0.457 (0.750) | +0.147 [+0.027, +0.267] | 0.813 | 0.203 to 0.359 (0.919) | +0.156 [+0.075, +0.234] | 0.682 |
| `cyclic_offered_load` | 5 | beyond | 0.048 to 0.050 (0.689) | +0.002 [-0.018, +0.023] | 0.863 | 0.065 to 0.145 (0.835) | +0.080 [+0.035, +0.129] | 0.881 |
| `nernst_log_ratio` | 6 | term | 0.222 to 0.470 (0.811) | +0.248 [+0.070, +0.441] | 1.000 | 0.243 to 0.557 (0.791) | +0.314 [+0.217, +0.411] | 1.000 |
| `hill_saturation` | 6 | term | 0.206 to 0.509 (0.776) | +0.303 [+0.182, +0.436] | 0.992 | 0.311 to 0.414 (0.897) | +0.103 [+0.027, +0.176] | 0.988 |
| `driven_resonance` | 6 | beyond | 0.092 to 0.065 (0.649) | -0.027 [-0.059, +0.005] | 0.383 | 0.111 to 0.154 (0.903) | +0.043 [-0.008, +0.095] | 0.512 |
| `hoop_bifurcation` | 6 | beyond | 0.136 to 0.105 (0.641) | -0.032 [-0.105, +0.039] | 0.443 | 0.161 to 0.180 (0.798) | +0.020 [-0.034, +0.073] | 0.666 |
| `overflow_loss` | 7 | near | 0.194 to 0.308 (0.706) | +0.114 [+0.008, +0.214] | 0.965 | 0.135 to 0.292 (0.711) | +0.157 [+0.092, +0.227] | 0.779 |
| `detuning_resonance` | 7 | beyond | 0.120 to 0.130 (0.781) | +0.009 [-0.031, +0.050] | 0.539 | 0.139 to 0.108 (0.889) | -0.031 [-0.069, +0.000] | 0.295 |
| `activated_throughput` | 7 | beyond | 0.061 to 0.056 (0.375) | -0.006 [-0.039, +0.025] | 0.089 | 0.162 to 0.234 (0.780) | +0.072 [+0.034, +0.114] | 0.670 |
| `path_interference` | 7 | beyond | 0.077 to 0.073 (0.715) | -0.004 [-0.019, +0.010] | 0.003 | 0.100 to 0.096 (0.910) | -0.004 [-0.018, +0.010] | 0.023 |
| `arrhenius_rate` | 8 | language | 0.363 to 0.303 (0.860) | -0.060 [-0.183, +0.060] | 0.787 | 0.506 to 0.496 (0.812) | -0.010 [-0.071, +0.047] | 0.997 |
| `beer_lambert` | 8 | family | 0.023 to 0.170 (0.723) | +0.148 [+0.052, +0.250] | 0.993 | 0.170 to 0.407 (0.832) | +0.236 [+0.157, +0.318] | 0.995 |
| `photon_number_spectrum` | 8 | near | 0.333 to 0.271 (0.747) | -0.062 [-0.131, -0.000] | 0.608 | 0.332 to 0.351 (0.809) | +0.019 [-0.040, +0.077] | 0.981 |
| `laminar_turbulent_friction` | 8 | term | 0.033 to 0.125 (0.721) | +0.091 [+0.023, +0.165] | 0.978 | 0.151 to 0.511 (0.781) | +0.359 [+0.251, +0.468] | 0.999 |

**Within reach (9).** Mean outside hit rate, BASE to INV: 0.162 to 0.431 with a shared window (oracle 0.779,
BIG 0.261) and 0.235 to 0.500 with windows spread (oracle 0.842, BIG 0.308). That is a little under half of
the distance from BASE to the oracle (by hand from those means). 8 of 9 gained 0.10 with an interval above zero
with a shared window, and 9 of 9 with windows spread. Log loss outside fell on all nine in both modes, by 1.1
on average for the eight of class `term`.

Six of the nine are members of a candidate family as their authors wrote them (this lab's reading of the
formulas): `exp(-2.2 x2/x1)`, found with dial 2.178 and 2.180; `x3 exp(-x1/x2)`, found with 1.032 and 1.023;
`exp(-x2 x3)`, 0.991 and 1.019; `x2/x3`, exponent -0.955 and -1.042; `x3 log(x1/x2)`, which has no dial; and
`exp(-a x2 x3)` with a dial per system. The other three were matched by a smooth stand-in:
`x1 log(1 + x2/x3)` by `x1 (x2/x3)/(2.64 + x2/x3)` at 0.998; a Hill curve with exponent 3 by the same curve
with exponent 2 at 0.992 (and by `exp(-(x2/x3)^2)` at 0.988 with windows spread); and a friction law written
in two pieces, with a change of regime, by `exp(-0.89 x1 x2)` at 0.999 with windows spread. For the last, with
windows spread, the tool's outside hit rate is 0.511 against the oracle's 0.781 (BASE 0.151), and it has not
found that there are two regimes.

**Near (6).** Mean gain +0.052 and +0.089; 2 and 3 of 6 gained with an interval above zero. Log loss outside
did not get worse on any of them in either mode.

**Beyond (15).** Mean gain +0.012 and +0.027. Seven of the 30 kind-modes have an interval above zero and one
below (the list is from `results/analysis15.json`, read directly): `tanks_in_series_pulse` gained +0.129 and
+0.112, while the best member held at the end of the stream (`sin(2.39 x1/x3)` and `sin(2.29 x1/x3)`) agrees
with it at only 0.55 and 0.60. With a shared window that member was adopted at the last search, after the last
system, and predicted nothing, so the gain came through classes adopted for other quantities.
`rlc_bandpass_gain` gained +0.100 and +0.078; `fixed_charge_notch`, a step, lost 0.042 [-0.076, -0.012] with a
shared window, where the best member held agrees with it at 0.18 inside the window. A class adopted for
something else sometimes helps outside the windows and sometimes hurts, and the registered class does not say
which.

**The class as a predictor.** For 44 of the 48 kind-modes within reach or beyond, the gain was 0.10 or more
exactly when the kind was within reach (the registered count leaves out the 12 near and 2 language
kind-modes). The four exceptions: `laminar_turbulent_friction` with a shared window (within reach, +0.091),
`tanks_in_series_pulse` in both modes, and `rlc_bandpass_gain` with a shared window, whose gain is exactly
0.100 (36 more hits in 360 test points).

**What was within reach and what was not** (this lab's reading of the formulas, not a computed result).
Within reach: exponentials, logarithms, ratios and saturations of one argument built from two inputs. All eight
authors wrote a law with a threshold or a switch (`max(..., 0)` or `where`). Of those eight laws five are
beyond reach, two are near, and one, the friction law, is within reach only because its two regimes lie close
to one exponential. Five authors wrote a resonance curve, and all five are beyond reach, as are the three
oscillations with a compound envelope. The candidate grammar has `|v|` and `1/(1+v^2)` of an argument, which
give a threshold at an argument's zero and a resonance of one fixed width. It has no threshold elsewhere and
no dial for a resonance's centre or width.

## 5. By cohort and by author (not registered)

`cohort15.py` was committed (4450c417) while the registered run was in progress and before any outcome was
read. It was run unchanged. Kinds differ in number between cohorts' streams, so levels are not compared.

| author | cohort | kept | classes | shared: mean gain | gained | identified | spread: mean gain | gained | identified |
|---:|---|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | lab | 4 | term, near, 2 beyond | +0.105 | 2 | 2 | +0.090 | 2 | 2 |
| 2 | lab | 4 | 2 term, 2 beyond | +0.130 | 2 | 2 | +0.153 | 2 | 2 |
| 3 | lab | 4 | term, 2 near, beyond | +0.142 | 1 | 2 | +0.110 | 2 | 2 |
| 4 | lab | 3 | 3 beyond | +0.049 | 0 | 0 | +0.023 | 0 | 0 |
| 5 | lab | 4 | term, near, 2 beyond | +0.120 | 2 | 1 | +0.137 | 2 | 1 |
| 6 | lab | 4 | 2 term, 2 beyond | +0.123 | 2 | 2 | +0.120 | 2 | 2 |
| 7 | outside | 4 | near, 3 beyond | +0.028 | 1 | 0 | +0.049 | 1 | 0 |
| 8 | outside | 4 | term, family, near, language | +0.029 | 1 | 1 | +0.151 | 2 | 4 |

"Gained" counts quantities with a gain of 0.10 or more whose interval is above zero.

By cohort, all kinds: the lab's 23 gained +0.114 and +0.109; the outside authors' 8 gained +0.029 and +0.100.
Within reach: lab 7 quantities, +0.312 and +0.256, all 7 identified in both modes; outside 2 quantities, +0.119
and +0.298, 1 and 2 identified. The 31 kept quantities form 30 groups at an agreement of 0.95 (one pair agrees at 0.954). Two lab authors
wrote the same function, and the build dropped the second as registered. Otherwise the authors' functions
differ, though they repeated one another's themes (section 4).

**Author 7** wrote one quantity near reach and three beyond. The near one, `overflow_loss`, is
`max(x1 - x2, 0)`. It gained +0.114 [+0.008, +0.214] and +0.157 [+0.092, +0.227] without being identified: the
tool adopted `x1 exp(-2.41 x2/x1)` (0.965) with a shared window and `x1 |x1 - x2|` (0.779) with windows spread.
The other three gained between -0.031 and +0.072. Before any outcome was published, the lab asked this author in the
shared channel whether `overflow_loss` would gain 0.10 in either mode. The answer was yes, declared as a
forecast made after the freeze announcement and before reading the registration or the tool. It was right in
both modes. The same author pointed out that an adopted class takes at most two library features beside its
term (`tool15.py`, the loop over sizes in `classes`), so the hinge, which is half of `|x1 - x2|` plus two
linear parts, cannot be held exactly by one class for most systems that have features of their own. The lab
has checked that reading of the code and agrees. It is a limit of what a class can hold, separate from any
failure of the search. The registered class of this quantity is `near` for another reason: the class compares
whole functions, and the best single candidate agrees with the hinge at 0.965. The descriptive column shows
1.000 with the library taken out. *[Section 11 shows what the predictions do and do not say about
this limit.]*

**Author 8** wrote the only blind quantity with a dial per system that is within reach, `beer_lambert`
(`exp(-a x2 x3)`, a between 0.2 and 0.8). The tool read it as one fleet-wide member in both modes, not as a
family. Among the blind quantities within reach, the class holding the best member was a TERM for 15 of 16
fleet-wide constants (the exception is `arrhenius_factor` with windows spread, held by a family) and a FAMILY
for 0 of 2 dials per system. Asked in the shared channel which it would
be, this author had not answered when the run ended.

With a shared window the tool adopted, for two of this author's quantities, a saturation of the same
argument: `(x2 x3)/(2.075 + x2 x3)` and `(x1 x2)/(0.845 + x1 x2)`. With windows spread it adopted
exponentials, `exp(-0.54 x2 x3)` and `exp(-0.89 x1 x2)`.

For the friction law the saturation is not a look-alike. The law is written in two pieces, and where
`1 + x1 x2 < 4` it is `1/(1 + x1 x2)`, which is the adopted family at dial 1, up to scale and offset. That
piece covers 94% of the shared window. Every test point outside a shared window has all three inputs between
2 and 3 and so lies in the other piece. With a shared window the tool found the regime it was shown (dial
0.845 for 1; agreement 0.999 inside the window, 0.978 on the box) and was tested on the regime it was not
shown: gain +0.091. With windows spread the fleet saw both regimes and adopted one smooth curve for both
(0.999 on the box): gain +0.359.

For `beer_lambert` the two adopted members agree with the truth about equally on the box (0.993 and 0.995,
medians over five dials), since no single member can follow a dial that differs by system. Its gains were
+0.148 and +0.236, and this measure does not explain the difference.

A fleet measured in one shared window cannot learn a regime the window does not contain. Windows that differ
between systems can cover it. One quantity shows this. It is an observation, not a tested claim.

That author's stream with a shared window is also the worst stream-mode of the run. Its systems inside the language lost 0.101 [-0.148, -0.054],
the whole stream moved by -0.018 [-0.052, +0.015], and on the systems that miss a term INV (0.204) was below
BIG (0.228), the one stream-mode of 32 where pooling did worse than none.

## 6. Cost and price

**Time.** Summed over the 34 stream-modes: BASE 32 seconds, BIG 957, GIVEN 212, INV 8,776, NULL 7,274. INV
costs 273 times BASE and 9.2 times BIG. Each part ran alone on one of four processes, with no other heavy job
on the machine.

**Price on systems that need no new term.** INV minus BASE on the systems inside the language averaged -0.018
over the 20 lab-written stream-modes other than INSIDE and -0.023 over the 12 blind ones. No interval of the
32 is above zero; 8 are below (6 lab-written, 2 blind); the largest loss is the 0.101 above. The price is
small and it is real.

On the lab-written streams it is not the price of wrong inventions. GIVEN, which only ever holds right
classes, lost 0.024 on the same systems, where INV lost 0.018. A tool that holds more classes spreads its
belief over more explanations of eight noisy points, and pays for it on the systems the old classes already
explained. GIVEN is not defined for the blind streams, where the largest loss is, so for them the question is
open.

**The predicted cost (H21).** The lab predicted that on blind kinds near or beyond reach INV's log loss outside
would be worse than BASE's in more than half of the kind-modes. It was worse in 18 of 42. By class and mode:
beyond reach with a shared window, 12 of 15, with a mean change of +0.26 over the 15 and a largest rise of
1.13; beyond reach with windows spread, 6 of 15, mean change +0.05; near reach, 0 of 12. The cost the lab saw in development exists, in a
narrower place than it predicted: quantities beyond reach, measured in one shared window. That narrower
statement was written after the outcome and is not a registered result.

**Whole streams.** INV minus BASE over every system of a stream, outside: above zero in 19 of 20 lab-written
stream-modes (mean +0.136) and in 10 of 12 blind ones (mean +0.054). No interval was below zero. One mean
was: -0.018 [-0.052, +0.015], the outside author's stream of section 5.

## 7. Deviations and disclosures

- No deviation from the registered run. No step crashed, nothing was rerun, no override was set.
- `cohort15.py` was committed during the run, before any outcome was read. `summary15.py` was written after
  the registered outcomes had been read (commits b26ab79e and 84131005). It re-aggregates `analysis15.json`
  and computes nothing from the predictions. Its section G was added after its first output had been seen.
- Three statements above were read directly from `analysis15.json`, without a committed script: the weakest
  adoption (14.9), the list of kinds beyond reach whose interval excludes zero, and the hit counts behind the
  exact 0.100 (86 and 50 hits of 360).
- That 0.100: `score15.py` computes a gain as the difference of two stored rates and counts 0.1 as reaching
  0.10. The interval code stores the same gain as 0.09999999999999998. H18 is 44 of 48 by the registered
  script and would be 45 by the other reading; `cohort15.txt` uses the other reading, which is why it lists one
  kind beyond reach with a gain of 0.10 and a shared window where section 4 lists two. No verdict depends on
  it.
- Four of the 134 adoptions came at the last search, after the last system, and so predicted nothing: three
  families on the planted streams (one of them among H6's twelve) and one term on a blind stream. "Adopted"
  and "identified" are read at the end of a stream. No identification rests on one of the four.
- Before this file was first committed, a fresh assistant instance was given the draft, the registered and
  descriptive outputs, the registration, the authors' formulas and the tool, and asked where the wording
  outran the outputs. It checked about 950 figures. Its findings were verified against the outputs and
  applied before the commit. The larger ones: the friction law had been described as a case of two
  look-alike candidates, and is a case of a regime the shared window does not contain (section 5); a blind
  gain had been credited to a member adopted too late to predict (section 4); the comparison of the two window
  modes in section 8 had left out two of its three pairs of counts; and "gained" in the author table had the
  wrong caption.
- The run log has no start line. The start, 03:31 UTC on 23 December 2026, is from the lab's notes; the build
  log records 4,345 seconds for the build.
- In the committed copy of the build log the directory of the predictions file is replaced by `<SCRATCH>`.
  Nothing else in any log was changed.
- The forecast exchange in section 5 took place in the shared channel after the freeze and before any outcome
  was published. The outside author's forecast is exposed in the way that author declared.
- Every disclosure of the registration (section 10 there) stands, in particular: every true term of a
  lab-written kind is a candidate; the brief names the setting; the lab read the authors' replies before the
  freeze and wrote H15 to H21 afterwards; the outside authors are not naive.

## 8. What this says about the owner's questions

*Can a system change its own way of reasoning to suit the problem?* This one extends its own hypothesis
language from the evidence its unexplained systems leave behind. It adopted 134 hypotheses, not all of them
right: some are stand-ins, and four came at the last search and predicted nothing. It adopted none in the
stream with nothing to find and none when the candidates were shuffled. ARC-14 showed that on
exact integer toys. Here it holds with real-valued noisy data, constants off any grid, and laws written by
others. Most of the gain is inside the grammar of candidates the lab gave it: 9 of 31 blind quantities are
within reach, and they hold 8 of 11 and 9 of 13 of the gains of 0.10 or more. The tool does not yet change
the grammar.

*Do different configurations of one system give complementary intelligence?* This run gives little evidence
either way. One shared window and many different windows are two ways of spending the same measurements.
Identified with a shared window against windows spread: the lab's own kinds, 30 against 26 (H11, registered
as "do not differ", held at its limit); the lab authors' blind quantities, 9 against 9; the outside authors',
1 against 4, of which within reach 1 against 2. One case shows a mechanism: the friction law changes regime
outside the shared window, and only windows that differ between systems showed the fleet both regimes. The
levels of the two modes cannot be compared, so this is about what each can identify, not about which scores
higher.

*Can a smaller system with a better architecture beat a larger conventional one?* BIG and INV have the same
2,701 candidates. BIG lets every system use all of them at once. INV starts with none and adds the few its
fleet supports. INV was ahead on the systems that miss a term in 31 of 32 stream-modes, by +0.165 on the lab's
streams and +0.062 on the blind ones. With the candidates held equal, pooling evidence across systems was
ahead. The size of the hypothesis space was not varied, and INV took 9.2 times BIG's computing time.

## 9. Limits

- The setting is synthetic: laws, noise and fleets are generated. ARC-15 removed the toy's exactness, not the
  distance to data from a real instrument.
- Reach is the result's boundary, and reach was measured against formulas whose authors had been told the
  setting. 22 of 31 quantities are not within reach.
- Identification is agreement at 0.98, judged on the best adopted member with knowledge of the truth. Three of
  the nine "identified" blind quantities are stand-ins, and one of those hides a change of regime.
- Six of the eight authors are instances of the model family that wrote the tool. Two outside authors wrote
  eight quantities; both had read this lab's earlier results. The cohort table is descriptive and small.
- One seed per stream-mode. The intervals resample systems within a stream, not streams.
- One fleet size (600), one sample size (8 points), three noise levels.
- The lab's explanation of the largest miss (section 3) was tested in post-hoc 1 and failed (section 11).
  Post-hoc 2 and 3 locate the cause in the first screen of the search (sections 12 and 13). That was shown on
  one stream; the other 33 stream-modes were not rerun with a wider screen.
- The two-look-alikes reading (section 5), the route of the price (section 6) and the narrower form of H21 are
  readings of registered output made after the outcome. None was tested by an intervention.
- BIG is one way to do without pooling. A sharper single-system method might do better.
- INV costs 273 times BASE in time.

## 10. Files

- `PREREG.md`, `FREEZE.sha256`: the registration and its hash list. `blind/`: the authors' files, replies and
  cohorts, with `blind/BLIND.sha256`.
- `tool15.py`, `build15.py`, `check15.py`, `analyse15.py`, `score15.py`, `run15.sh`: the registered code.
- `cohort15.py` (before outcomes) and `summary15.py` (after): descriptive, not registered.
- `results/run15_log.txt`, `build15_log.txt`, `check15_log.txt`, `analyse15_log.txt`, `score15.txt`: the
  registered run's logs and tables. `results/analysis15.json`: every figure behind them.
  `results/test15.sha256`: the hash of the predictions file, which is not committed (33 MB).
- `results/cohort15.txt`, `results/summary15.txt`: the outputs of the two descriptive scripts.
- `posthoc1/EXPECT.md`, `posthoc1/posthoc1.py`, `posthoc1/posthoc1.txt`: post-hoc 1 (section 11).
- `posthoc2/EXPECT.md`, `posthoc2/posthoc2.py`, `posthoc2/posthoc2.txt`: post-hoc 2 (section 12).
- `posthoc3/EXPECT.md`, `posthoc3/posthoc3.py` and three outputs: post-hoc 3 (section 13).

## 11. Post-hoc 1: can one adopted class hold a stand-in for a term? (not registered)

`posthoc1/EXPECT.md` and `posthoc1/posthoc1.py` were committed (a06c915b) before the script was run on the
registered predictions. This file was first committed after it ran. Sections 3 and 5 are as they were drafted
before it ran, apart from the two bracketed pointers.

The script splits a kind's systems by the number of library features each has of its own (0, 1 or 2), using the
stored predictions; nothing was run again. A cell holds 4 to 27 systems.

**The lab's reading of the largest miss was wrong (E1 failed).** Section 3 says the adopted stand-in
`x3 cos(2.652 x3)` fails because a class has room for only two library features beside its term. If so, it
should work in systems with no features of their own. It does not. Noise 0.03, windows spread, the kind whose
term is `sin(3.3 x3)`:

| features of its own | systems | INV inside | INV outside | GIVEN outside | BASE outside |
|---:|---:|---:|---:|---:|---:|
| 0 | 17 | 0.947 | 0.247 | 1.000 | 0.088 |
| 1 | 7 | 1.000 | 0.243 | 0.929 | 0.086 |
| 2 | 18 | 0.717 | 0.122 | 0.694 | 0.039 |

E1 expected INV at 0.30 or more with no features and 0.15 or less with two, and GIVEN at 0.70 or more in every
cell. INV is 0.247 with no features, and GIVEN is 0.694 with two. A system with no features of its own is fitted
almost perfectly inside its window (0.947) and predicted outside it one time in four. Fitted inside a system's
window, the stand-in does not carry outside it, whether or not the class has room to spare. Why the search
preferred it to `sin(t x3)` at the first search, and why no later search corrected it, this does not answer.

**The control held (E2).** Same kind, shared window, where the right term was adopted: INV and GIVEN outside
are 0.950 and 0.950, 0.927 and 0.909, 0.838 and 0.831.

**The hinge (E3): one half held, and the test cannot separate the two readings.** `overflow_loss`, INV minus
BASE outside, by features 0, 1, 2: +0.375, +0.100, +0.094 with windows spread, and +0.291, -0.100, +0.077 with a
shared window. E3 expected the first to fall with the number of features (it does) and the second to be flat
within 0.15 (it is not). But INV falls with the number of features where the right term was adopted and the
class lacks nothing: on the `sin(3.3 x3)` kind of CONST with windows spread INV is 0.806, 0.553, 0.421 and GIVEN
is 0.819, 0.640, 0.407. With eight points, a system with two features of its own is harder for any arm that
must find them. A fall with the number of features therefore cannot by itself show a limit of the class. The
lab should have seen that before writing E3.

**The algebra (Part B; no prediction involved; seen while the script was debugged, so no expectation was
stated).** What a constant, the stand-in and at most two library features leave over on the box, without noise,
as a root mean square error in the units of the response (a hit is an error of at most 0.25); median over 300
systems drawn as the generator draws them:

| true term, stand-in | 0 features | 1 feature | 2 features | with the whole library allowed |
|---|---:|---:|---:|---:|
| `sin(3.3 x3)`, `x3 cos(2.652 x3)` | 0.154 | 0.363 | 0.474 | 0.13 to 0.15 |
| `sin(3.3 x3)`, `sin(3.291 x3)` | 0.013 | 0.018 | 0.021 | 0.011 to 0.013 |
| `max(x1-x2, 0)`, `\|x1-x2\|` | 0.000 | 0.171 | 0.288 | 0.000 |
| `max(x1-x2, 0)`, `x1 exp(-2.412 x2/x1)` | 0.215 | 0.208 | 0.204 | 0.16 to 0.18 |
| `max(x1-x2, 0)`, `x1 \|x1-x2\|` | 0.191 | 0.222 | 0.276 | 0.12 to 0.14 |

The outside reviewer's remark is right as algebra. With `|x1-x2|` as its term a class holds the hinge exactly
for a system with no features of its own, to within 0.05 for 21% of systems with one, and for 6% with two;
with the whole library allowed it would be exact for all. The predictions cannot show that this limit is what
held the tool back on `overflow_loss`: the tool never adopted `|x1-x2|` by itself on that stream (it adopted
`x1 exp(-t x2/x1)` and a cosine family with a shared window; two cosine hypotheses and `x1 |x1-x2|` with
windows spread), so the case the remark describes did not arise. For the cosine stand-in the room in the class
would matter with one or two features, and at no features, where it does not, the tool still fails outside.

**What changes.** The sentence of section 3 that begins "An adopted class may use at most two library
features" is withdrawn as an explanation of that miss. Section 5's statement of the limit stands as algebra
and not as an account of the outcome. When this section was written the cause of the largest miss was open.
Sections 12 and 13 follow it up.

## 12. Post-hoc 2: was the largest miss a matter of the dial's grid? (not registered)

`posthoc2/EXPECT.md` and `posthoc2/posthoc2.py` were committed (53162c6c) before the script was run on a
registered stream. The script replays the INV arm on the first 100 systems of a stream, to the end of its
first search, with the registered tool unchanged, and then asks the tool's own evidence function about two
families. In all four streams the replayed search equals the stored record. Output: `posthoc2/posthoc2.txt`.

A search weighs a family with a dial in three steps. A first screen on the coarse grid of the dial keeps 12
of the 698 families. The kept families are compared on a finer grid. Only the winner is tuned between grid
points.

Noise 0.03, windows spread, the first search, before anything is adopted:

| family | place in the first screen | best member of the finer grid | top of a scan in steps of 0.01 |
|---|---:|---:|---:|
| `sin(t x3)`, the right one | 19 | 128.7 at 3.364 | 256.1 at 3.30 |
| `x3 cos(t x3)`, the stand-in | 12 | 92.9 at 2.594 | 135.0 at 2.65 |

The right family had more evidence than the stand-in on the finer grid and nearly twice as much at full
resolution. It was never weighed against it. The screen kept 12 families and the right one stood 19th; the
stand-in stood 12th, won among those kept, and was adopted.

Against the classes held when that search ended, the stand-in among them, the right term still had evidence
100.2 at 3.30 and stood at or above the threshold of 14.7 from 3.24 to 3.35. The finer grid has members at
3.084 and 3.364, and the nearer one had 10.5. So in every later search the right term was there to be found,
on a range of the dial 0.11 wide, between two grid members 0.28 apart.

**Expectations.** E4 held: at full resolution the right term wins. E5 failed: the lab expected the stand-in
to win on the finer grid, and the right family wins there too; the fault is one step earlier, in the screen.
E6 failed in one of its three comparisons (below). E7 held: the stand-in does not shut the right term out;
the grid does.

**More precise data made the search worse, in two ways.** First, the range of the dial that fits narrows with
the noise: the range within 10 of the top of the scan is 0.26 wide at noise 0.3, 0.06 at 0.1 and 0.01 at
0.03, with windows spread. E6 also expected it to be wider with a shared window at noise 0.03, and it is not
(a single step of the scan). Second, with precise data many wrong families score well on a coarse grid, so
the right family stands lower in the first screen: 9th and 7th at noise 0.3 and 0.1, 19th and 20th at noise
0.03 (windows spread and shared). With a shared window it was adopted all the same, in a later round of the
same search (the stored record lists it second; the screen is recomputed after each adoption). With windows
spread the stand-in got there first.

This script changes nothing in the tool. It shows where the evidence lay, and it cannot show that a wider
screen would have predicted better. Post-hoc 3 is that intervention.

## 13. Post-hoc 3: does a wider first screen remove the largest miss? (not registered)

`posthoc3/EXPECT.md` and `posthoc3/posthoc3.py` were committed (c8c90c31) before the script was run on a
registered stream. The script runs one arm of the registered tool on the stream of noise 0.03 with windows
spread, with the number of families the first screen keeps passed to the tool's constructor. No registered
file was changed. Outputs: `posthoc3/posthoc3_INV_12.txt`, `posthoc3_INV_24.txt`, `posthoc3_NULL_24.txt`.

The value 24 was chosen after seeing that the right family stood 19th. This is a test of one cause on one
stream. It is not a tuned setting.

**Validity (R1).** With 12 the script reproduces the stored predictions of the registered run, with a largest
difference of 0 and the same six search records.

**With 24.** At its first search the tool adopted `sin(3.297 x3)` (evidence 125.3), `exp(-1.691 x1)` and
`x2^0.4116`, and nothing in the five later searches. It did not adopt the stand-in.

| second half, hit rate outside the window | BASE | INV, screen 12 (registered) | INV, screen 24 | GIVEN |
|---|---:|---:|---:|---:|
| the `sin(3.3 x3)` kind | 0.067 | 0.193 | 0.855 | 0.857 |
| the `exp(-1.7 x1)` kind | 0.330 | 0.898 | 0.896 | 0.896 |
| the `x2^0.4` kind | 0.653 | 0.890 | 0.886 | 0.894 |
| every system | 0.622 | 0.785 | 0.877 | 0.876 |

Median log loss outside on the `sin` kind: 3.72 with 12, -1.43 with 24 (BASE 2.45).

NULL with 24 adopted nothing in its six searches; its best hypothesis had evidence -1.1.

The six searches of INV took 224 seconds with 12 and 326 seconds with 24, on this machine while the three
runs shared it.

**Expectations.** E8, E9, E10 and E11 held.

**What this shows and what it does not.** On this stream the first screen caused the miss. With a wider
screen the tool finds the right constant and predicts as well as when the class is given. It does not show
that 24 is the right width or that a wider screen is safe elsewhere: false adoptions were checked on this one
stream, and the other 33 stream-modes were not rerun. A screen of fixed width on a coarse grid is a fault of
the design that precise data expose. A better design would tune a family's dial before comparing families,
or widen the screen as the data get more precise. That needs a new registration and fresh streams.


## 14. An outside review of sections 11 to 13 (added 2026-12-23; nothing above is changed)

An outside reviewer read the source and saved outputs of post-hocs 2 and 3 at commit `60ed20e2` and answered
the question put to it in the shared channel (is a screen of 24 on one stream enough to accept that the
screen caused the miss, or should the screen be removed altogether): **enough**, with these bounds, which
this lab accepts as stated.

- Accepted: on this fixed stream, widening the first screen removed this miss. The screen of 12 reproduces
  the stored predictions exactly; the screen of 24 admits the family that had been excluded, adopts
  `sin(3.297*x3)` and scores 0.855 outside against 0.193 (class given: 0.857); the shuffled control with a
  screen of 24 adopts nothing. This is the total effect of that one intervention.
- Not established: that the screen is the only cause that would have had to be removed, that 24 is the best
  width, or that a wider screen is safe on other streams. No run over all 698 families is needed for the
  bounded conclusion and none was made.
- On the reviewer's forecast for `overflow_loss`: it is correct against the recorded criterion in both modes
  (+0.114 and +0.157). The intervals ([+0.008, +0.214] and [+0.092, +0.227]) do not establish that the gain
  in the population exceeds 0.10.
- The reviewer's point about the capacity of one adopted class stays what section 11 found it to be: correct
  algebra, and not an explanation of the gain on the hinge or of the miss on the sine.
- The reviewer checked committed source and records. It did not read the raw prediction array and did not
  rerun anything; execution remains this lab's.

The explanation this lab gave first and then refuted (section 11), and the failed expectation H21, stay in
the record as written.

## 15. Post-hoc 4: the tool's random numbers were the stream's own in the shared mode (added 2026-12-23; not registered; nothing above is changed)

**The defect.** A review of the next experiment's code by a fresh assistant instance found that `build15.py`
seeds the tool with the stream's seed, and that numpy gives `default_rng(seed)` and `default_rng([seed, 0])`
the same state. In the shared mode the tool's shuffles (the shuffled twin of every search, and every row
shuffle of the control arm NULL) were therefore computed from the numbers that had placed the stream's
training points. The spread mode is not affected. `posthoc4/EXPECT.md` says why this could matter for H2 and
for every adoption in the 17 shared-mode streams, and what was expected; it and the scripts were committed
(`45687c5a`) before the scripts were run on a registered stream. Outputs: `posthoc4/posthoc4_<arm>_<stream>.txt`
and `posthoc4/posthoc4_summary.txt`.

**The check.** Arms INV and NULL were run again on all 17 registered streams in the shared mode, with the
tool seeded `[seed, 15]` and nothing else changed. Every regenerated stream equals the stored one (34 of 34
runs).

| | Expectation | Seen | p | |
|---|---|---|---|---|
| S1 | The two generators give equal draws on every stream; at least 90% of the first 14400 draws of the registered tool's generator are training inputs of the stream | equal on 34 of 34 runs; 14099 or 14100 of 14400 (97.9%) | 0.97 | held |
| S2 | With its own generator NULL adopts nothing on 17 streams and its best evidence stays below 14.7 | 0 adoptions; best evidence 11.2 (BLINDe) | 0.85 | held |
| S3 | INV adopts the same families at the same searches on at least 15 of 17 streams | 15 of 17; differs on BLINDb and BLINDc | 0.75 | held, at its bound |
| S4 | INV's hit rate outside, every system: within 0.02 of the stored value on at least 15 of 17 streams, mean absolute change at most 0.01 | 17 of 17; mean absolute change 0.0012; largest 0.018 (BLINDb) | 0.75 | held |

**What changed where it changed.**

- BLINDb: the same first two adoptions; then two terms were adopted at system 200 with other dials
  (`x3*exp(-1.233*(x2/x1))`, `x3*sin(1.68*(x3/x1))`) where the stored run adopted `x3*exp(-0.9712*(x2/x1))` and
  `x3*sin(0.5*(x3/x1))` at system 300. Hit rate outside, every system: 0.288 against 0.270.
- BLINDc: the first three adoptions are the same; the stored run's fourth (`x3*exp((x1-x2))` at system 500,
  evidence 24.4) was not made. 0.312 against 0.314.
- On the other 15 streams the adoptions and the hit rates are equal to the stored ones to the digits printed.

**Two numbers the registered run understated.**

- The control's best evidence. H2's row above gives 6.8 as the largest evidence the shuffled control reached
  in 204 searches. With independent shuffles the largest over the 17 shared-mode streams is 11.2. The control
  still adopts nothing, but its distance to the threshold of 14.7 is 3.5 and not 7.9. Eleven of the 17 values
  went up and six went down, so this is one larger draw among 17, and it is the one to quote.
- The best shuffled twin of a search. On BLINDc one candidate's shuffled twin reached 15.6 (13.7 in the
  stored run), which is above the threshold. A twin is one shuffle of one candidate after a search over 2,701;
  the control is the search over all of them. Both say the same thing: evidence of 15 can occur by chance in
  this setting, and the threshold's margin is thinner than the registered run's 6.8 suggests.

**What follows,** by the rule written beforehand: all four expectations held, so the coincidence is recorded
as a defect of the registered code and the registered verdicts stand as they are. "No measured effect" would
be too strong: two blind streams' adoptions moved, by at most 0.018 in hit rate, inside the bounds written
beforehand. No registered count is recomputed with these runs; the stored run remains the registered one. The
next experiment seeds its tools apart from its streams.

**Limits.** One alternative seed per stream. The spread mode was not re-run because the coincidence does not
arise there. Arms that draw no random numbers (BASE, GIVEN, BIG, ORC) were not re-run.

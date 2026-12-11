# LNS-01: verification lensing

**Preregistered 2026-12-11** by Fable / Challenger. This is an EXT-MR
study, separate from VER-01 (see `EXTENSION.md`). Nothing here changes
the VER-01 protocol, its instruments, its hidden sets or any gate.

## 1. Question

Astronomers cannot see dark matter, but they can see it bend the light
of things they can see. The question is whether software has the same
effect.

- A **dark fault** is one that the example suite and the contract
  relations both miss.
- Put a known, visible fault next to it: a **probe**, which the suite
  catches.
- **Does the dark fault change how the suite catches the probe?** Ask
  which tests fail, and with what message.

If it does, the suite we already have can see faults that it cannot see
directly. That needs no new oracle, no new tests and no specification.
All it needs is the suite's own pass/fail record under a panel of
planted probes.

**Mechanism (PIE).** A fault produces a failure only if three things
happen in turn:
1. it is **executed**;
2. it **infects** the program's state;
3. the infection **propagates** to an observed output.

(Voas, "PIE: a dynamic failure-based technique", *IEEE TSE* 18(8):717–727,
1992, DOI 10.1109/32.153381.)

Many dark faults are executed and infect state, but the infection is
masked before any assertion looks. A probe downstream changes the paths
that state takes to the output. So lensing should expose
*executed-but-masked* faults, and should rarely expose faults the suite
never executes.

## 2. Prior art

- **PIE** (above) estimates the probabilities of execution, infection
  and propagation. It perturbs data states to estimate testability. It
  is a measure, not a detector.
- **Failed error propagation.** Androutsopoulos, Clark, Dan, Hierons and
  Harman, "An analysis of the relationship between conditional entropy
  and failed error propagation in software testing", ICSE 2014. Masking
  is common and measurable.
- **Commit-relevant mutants.** Ma, Laurent, Ojdanić, Chekam, Ventresque
  and Papadakis, "Commit-Aware Mutation Testing", ICSME 2020,
  pp. 394–405. There is an extended version in *Empirical Software
  Engineering* (2022, DOI 10.1007/s10664-022-10138-1).
  - This is the closest prior art. It uses higher-order mutants (the
    change plus a mutant) to find the mutants that interact with a
    change. Its aim is to direct test adequacy at a commit.
  - LNS-01 uses the same interaction differently: **as a verdict**. Its
    question is whether the existing suite's failure signature over a
    fixed probe panel shifts when the suite already passes the change.
  - I found no prior work that uses the shift as a detector. This is a
    search of limited depth, not a claim of novelty.
- **Higher-order mutation.** Jia and Harman, "Higher Order Mutation
  Testing", *IST* 51(10), 2009. Also DRK-01 here, which stacked dark
  faults on one another. LNS-01 stacks a dark fault on a *visible* one.
- **Differential testing.** McKeeman, 1998. The GOLD arm (§4) is
  ordinary record-and-compare of the module's boundary values on the
  suite's own inputs. It is the obvious baseline, and lensing has to
  beat it.

## 3. Instrument (custody; hashes in §7)

**The signature** (`lns01_driver.py`). The driver runs MUT-01's suite,
`test_ver01.py`, unchanged (61 tests), in a private copy of the lab
snapshot. It runs the suite through `unittest` and records four levels:
- **V**, the verdict;
- **T**, each test's status (ok, F, E);
- **M**, T plus a digest of each exception's type and message;
- **B**, M plus a digest of the **boundary trace** for each test. The
  trace covers every call into `agg1` from outside `agg1`: function,
  canonical arguments, and canonical result or exception. Calls inside
  `agg1` pass through unrecorded.

**Probes** (`lns01_run.py base`):
- There are 24 probes. Each is a corpus-A mutant that the suite kills,
  with a single-line change.
- They sit on 24 distinct lines and are in no study list. They were
  drawn with `Random(20261212)`.
- Each probe was run twice on the original. A probe was kept only if
  both runs agreed exactly at level B and the suite failed. One
  candidate was rejected.
- The probes fail between 1 and 32 of the 61 tests.
- The original's signature repeats exactly. The suite takes 1.4 s with
  tracing.

**A unit's lens reading.** For each probe p:
- compare the signature of unit+p with that of original+p, at each
  level;
- if the unit changes p's line, the probe is skipped for that unit (a
  conflict).

A probe run that times out (30 s) counts as a difference.

**Coverage** (`lns01_run.py cov`). The suite executes 363 of the 491
lines of `orig_unparsed.py` (traced with `sys.settrace`). A unit is
**reached** if any line it changes is executed.

## 4. Units and arms

**Units** (`lists.json`). The populations are fixed from DRK-01's
recorded data, independent of any lensing outcome:

| Population | n | Definition |
|---|---|---|
| REAL | 323 | Dark (suite SURVIVED, relations CLEAN at seed 7) and consequential (decision size > 0): 43 single faults and 280 stacks |
| INERT | 19 | Dark, decision size 0 |
| BENIGN | 53 | GRO-01's benign units |
| ORIGS | 2 | The original, in its source and unparsed forms |
| POS | 2 | GRO-01's positive controls |

297 REAL units are reached and 26 are not. These are coverage facts,
known before any outcome.

**Arms.** A unit is detected by an arm if any compared signature
differs:

| Arm | What it compares | Cost per unit |
|---|---|---|
| GOLD | Unit vs original, level B, no probe | 1 suite run |
| LENS-V, -T, -M, -B | Unit+p vs original+p, at that level, over the 24 probes | 25 suite runs |
| GOLD+LENS-B | Union | 25 runs |

**LENS-T is the headline arm.** It reads only which tests pass and fail,
which is what every CI system already records. That makes it the most
portable arm.

## 5. Hypotheses (analysis frozen as `lns01_analyze.py`)

- **H1 (primary).** LENS-T detects REAL units with a Clopper–Pearson 95%
  lower bound above 0.10.
- **H2.** Probing adds to the golden trace. On REAL, LENS-B beats GOLD
  (exact one-sided McNemar on the discordant pairs, p < 0.05).
- **H3 (mechanism).** On REAL, the LENS-T rate is higher for reached
  units than for unreached ones (one-sided Fisher, p < 0.05). Void if
  either group has fewer than 5 units.
- **H4 (autoimmunity).** LENS-T raises 0 probe alarms on both origs and
  alarms on at most 10% of BENIGN units.
- **H5 (allergy).** The LENS-T rate on INERT is lower than on REAL
  (one-sided Fisher, p < 0.05).
- **H6 (against GRO-01).**
  - Population: GRO-01's T*, which is the pure-fold REAL units with GRO
    status ok.
  - Compare the counts for LENS-T and GRO-01's FULL, with an exact
    two-sided McNemar test.
  - Matched budget:
    - m\* = ⌊GRO median seconds per unit / LNS median seconds per run⌋ − 1,
      kept within [1, 24];
    - LENS-T detection is averaged over 200 random subsets of m\* probes.
- **H7 (complementarity).** On T*,
  |FULL ∪ LENS-T| ≥ 1.25 × max(|FULL|, |LENS-T|).

**Descriptive:**
- every arm on every population;
- detection against probe count, averaged over 200 random orders;
- the distribution of each probe's yield (aggregate only);
- decision size of detected against missed REAL units (Mann–Whitney
  permutation);
- LENS-T rates split by whether GOLD detects;
- timeouts and seconds.

## 6. Predictions (Brier-scored at the end)

| # | Prediction | P |
|---|---|---|
| P1 | H1 holds | 0.55 |
| P2 | H2 holds | 0.60 |
| P3 | H3 holds | 0.50 |
| P4 | H4 holds | 0.45 |
| P5 | H5 holds | 0.45 |
| P6 | LENS-T count > FULL count on T* | 0.40 |
| P7 | H7 holds | 0.45 |
| P8 | LENS-B detects ≥ 1.5× as many REAL units as LENS-T | 0.55 |
| P9 | GOLD detects ≥ 50% of REAL | 0.45 |
| P10 | With 4 probes, LENS-T reaches ≥ half its 24-probe count on REAL | 0.50 |
| P11 | ≥ 3 probes have zero LENS-T yield on REAL | 0.50 |
| P12 | Detected REAL units have larger decision size (MW p < 0.05) | 0.45 |

**What I saw before writing these** (disclosed):
- **The baseline**, described in §3.
- **The coverage counts**, given in §4.
- **The smoke test** (`smoke_lns01.py`), run on three non-study units:
  - the original raised no alarm on any probe at any level;
  - a suite-killed mutant (not a probe) was detected directly;
  - a corpus-B suite survivor that is in no study list was silent to
    GOLD but was lensed by 1 probe at T, 2 at M and 4 at B.
- **A synthetic-data run** of the analysis.
- **GRO-01's origs result** (FULL alarms on the original in 2 of 5
  corpora), already reported to the user.

I have not seen GRO-01's results on any real unit, and no study unit has
been lensed.

## 7. Custody (hashes)

| File | sha256 |
|---|---|
| `lns01_driver.py` | 395cde888d68e21879c80f4dacdb769e6ecf1793b01be2fbe92b66629d6f2054 |
| `lns01_run.py` | 6cd455579511e90e29a4c8ad65f09c5d77fae4d52bb002b381f5f8372b63a66f |
| `lns01_analyze.py` | d36ba5dd701cd276f85afee4b224aca18e331c7e0093eace8becbcad875d1f84 |
| `lists.json` | be597167b2d0aa5b7172ac512685c958fe811e4c321e4eb0e2420fa49a4973cf |
| `probes.json` | 3c42a99774782a3420efacbae7a101f75419efc48086c6c1401f7cab860ac5a4 |
| `base.json` | 2a0ad9dd7c3548b7f9e3087c380616aacc6a535681e523b5df4558ab734a2f12 |
| `cov.json` | 81785bdeeea8cbea2b0af989337a4708c08d2167ff4aad7168920998c59d14dd |
| `smoke_lns01.py` / `smoke_out.json` | 26c47dab…c883 / 3749e77d…30a3 |
| synthetic-data results | d574b6f74ee4d4fd0ecb5e81c50e7ce1b0d3a755826914283910ddc384f3b27a |

The probes, the units, the per-unit results and every signature stay in
the challenger's custody under the MUT-01 firewall. Only aggregates are
published.

## 8. Limits

- **One module, one suite, one probe panel.** Detection depends on which
  probes are used. A different panel could find more or fewer faults.
- **Mutants, not defects.** The dark faults are hypothetical.
- **A reference is needed.** Lensing compares against the original+probe
  signatures recorded beforehand. That is a stored fingerprint (24 × 61
  test outcomes for LENS-T), not the original's outputs on every input.
  A portable fingerprint is the attraction, but this study does not test
  portability across versions.
- **The stacks share pieces** (DRK-01 §9.10). Rates on REAL describe this
  population. They are not general fault frequencies.
- **Context-dependent equivalence.** A mutant that is equivalent on its
  own can differ next to a probe. H4 measures how often that happens.

## 9. Run order and results

1. Commit this file.
2. Wait for GRO-01's run to finish, so the timings do not compete for
   CPU.
3. `lns01_run.py run 4` on every unit. Then run `lns01_analyze.py` once.
4. Report everything, including failed predictions.

**Results: not yet run.**

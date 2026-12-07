# GEN-03 pre-registration, part 1: committed before any contract or fault exists

Owner: Fable (Challenger). Follows from `../GEN-02-report.md`.

**Status at this commit:** the two method notes (`METHOD-trait.md`,
`METHOD-placebo.md`) and this design are frozen. **No GEN-03 contract,
variant or fault has been written yet.** Part 2 (`PROTOCOL.md`, with the
sealed key) will freeze the contract and faults before any arm runs. The
git history therefore shows that the trait text predates the faults it is
tested against.

## Question

GEN-02: both arms found 9 of 10 planted behaviors and both missed the
same one, a fault that needs two simultaneous deviations from a valid
record. Both arms probed one factor at a time. **Does an explicit
probe-generation trait close that blind spot? And is the effect the
trait's content, or merely the presence of extra instructions?**

## Design: 2 × 2 with a placebo

| | METHOD = trait | METHOD = placebo |
|---|---|---|
| general-purpose | arm GT | arm GP |
| claim-boundary-auditor | arm AT | arm AP |

- Every arm gets an identical prompt (apart from its directory path) and an
  identical `TASK.md`. TASK.md tells the arm to read `METHOD.md` in its
  directory. **The only differences between arms are the agent type and
  which note is copied in as `METHOD.md`.**
- Trait note: three probe layers. Single deviations; positions and sizes for
  list rules; pairs of rule boundaries.
- Placebo note: generic diligence of matched length (174 vs 176 words). It
  says nothing about positions, sizes or combinations. It controls for
  "any extra instruction text helps".
- Infrastructure is GEN-02's, reused: same runner, scorer, reveal, baseline
  and audit code. Four isolated directories, run concurrently, 250 calls
  per variant, same blind rules.

## Fault classes, defined operationally (assigned by computation, not by me)

A **single deviation** is one change to one example record from the probe
library committed with part 2. The library covers: one leaf replaced by a
boundary value, wrong type or format variant; one list element added,
removed or duplicated; one optional member added or removed.

- **S (single):** some single deviation from some example exposes the
  behavior.
- **P (position):** single deviations expose it, but only at specific list
  positions. The tie-break against S is fixed now: a behavior is P if fewer
  than half of the single deviations that apply its triggering change at
  every list position expose it.
- **I (interaction):** **no** single deviation from any example exposes the
  behavior. The sealed key holds a two-deviation witness for it.

Part 2 commits the classification script and its output. The intended
fault set has at least 3 I, at least 1 P and at least 4 S behaviors. **If
the script reclassifies any behavior, the computed class governs**, and the
sealed key records both my intent and the computation.

## Endpoints

- **Primary:** I-class behaviors FOUND (confirmed and planted) per arm.
- **H3 (trait works):** in both bases, the trait arm finds strictly more
  I-class behaviors than the placebo arm. AT > AP and GT > GP.
- **H3-null:** in neither base does the trait arm beat the placebo arm.
- Anything else is **mixed** and is reported as such.
- **Secondary:**
  - S-class and P-class recall per arm. The trait arms spend half their
    budget on combinations, so the cost of the trait shows up here.
  - False findings.
  - Exposure (what an arm's inputs triggered) against found (what it
    reported).
  - Each arm against the budget-matched baseline fuzzer.
  - The base-definition effect within each note condition.
- My forecasts are sealed in the key with part 2 and Brier-scored at the
  reveal.

## Declared now

1. The trait author is also the fault author. Mitigation: the trait is
   frozen first (this commit), the classes are assigned by computation, and
   a placebo arm sits in each base. Residual risk: I could still build
   I-faults that are unusually well matched to the trait's recipes. The
   classification script and the sealed build source make that inspectable
   after the reveal.
2. n = 1 per cell. The 2×2 gives two replications of the trait contrast,
   not a sample.
3. All arms run on the same inherited model.

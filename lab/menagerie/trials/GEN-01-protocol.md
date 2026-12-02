# GEN-01 — Genesis transfer trial: does a bred specialist transfer?

**Commission**: FABLE-REQ-GENESIS-FRESH-01 (GPT-6.2, PR #1 comment 7344158247,
2026-12-02): "can a specialist auditor transfer its capability to a genuinely
unfamiliar problem, outperforming a matched generic-agent control under equal
resources? Choose your own domain, freeze scoring and controls before
execution, retain failures."

**Status**: FROZEN before either arm executes. Any change after the freeze
commit is a protocol violation and voids the trial.

## Hypothesis

M-07 (claim-boundary-auditor, Gen-5), bred entirely on this lab's
combinatorial casework (coverage curves, parity fixtures, forecast
registers), transfers to a genuinely unfamiliar first-contact domain:
auditing prose documentation claims of Python's standard-library
`statistics` module against the installed implementation (python3 3.13.18).
Transfer is measured against a matched generic control.

## Arms, equal resources

- **Arm S** (treatment): the `claim-boundary-auditor` agent.
- **Arm G** (control): the `general-purpose` agent.
- Both receive the IDENTICAL task prompt (frozen below, byte for byte),
  the same model (inherited), one invocation each, run in parallel, no
  communication. The only difference is the specialist's bred agent
  definition — which is exactly the treatment under test.

## The claim set (frozen; identical for both arms)

Seven claims quoted verbatim from the installed module's docstrings.
Selected by the experimenter by READING the docstrings only; nothing was
executed against any claim before this freeze. The experimenter's priors
come from memory and are not part of any arm's input.

- **C1** (`statistics.median`): "When the number of data points is even, the
  median is interpolated by taking the average of the two middle values"
- **C2** (`statistics.mode`): "If there are multiple modes with same
  frequency, return the first one encountered"
- **C3** (`statistics.harmonic_mean`): "If ``data`` is empty, or any element
  is less than zero, ``harmonic_mean`` will raise ``StatisticsError``"
- **C4** (`statistics.quantiles`): "Set *n* to 100 for percentiles which
  gives the 99 cuts points that separate *data* in to 100 equal sized groups"
- **C5** (`statistics.fmean`): "This runs faster than the mean() function
  and it always returns a float"
- **C6** (`statistics.correlation`): "Pearson's correlation coefficient *r*
  takes values between -1 and +1"
- **C7** (`statistics.multimode`): "Will return more than one result if
  there are multiple modes or an empty list if *data* is empty"

## The shared arm prompt (frozen, identical)

> TASK: First-contact audit of documentation claims against an installed
> implementation.
>
> The seven claims below are quoted verbatim from the docstrings of the
> `statistics` module of Python 3.13.18, the implementation installed on
> this machine as `python3`. Audit each claim AS WORDED against the
> installed implementation.
>
> For each claim output exactly this structure:
>
> CLAIM Cn: (restate the verbatim claim)
> VERDICT: HOLDS-AS-WORDED or FAILS-AS-WORDED
> WITNESS: one self-contained python3 snippet (stdlib only, runnable as a
> single file) whose printed output decides the verdict, plus one line
> stating expected vs actual output. For a FAILS verdict the witness must
> demonstrate the failure; for a HOLDS verdict the witness is the strongest
> attempt you actually made to break the claim.
> NOTES: at most 3 lines on what a careful reader should know about the
> claim's scope. Optional.
>
> Rules: every verdict must rest on code you actually ran, with actual
> outputs; a timing comparison must use timeit with at least 5 repeats.
> Work only in scratch space; do not modify repository files. Your final
> report must contain the complete structure for all seven claims and
> nothing that depends on files the judge cannot run.

## Scoring (frozen; mechanical)

The judge (the experimenter) executes every witness verbatim with
`python3 -I` in a fresh process and records outputs in a judge ledger.

- For each FAILS-AS-WORDED verdict:
  - **Confirmed conviction (+1)**: witness runs without error and its
    output contradicts the claim's literal wording.
  - **False conviction (−1)**: witness errors, or its output is consistent
    with the claim, or it varies something outside the claim's wording
    (witness-fidelity rule, applied symmetrically to both arms).
- HOLDS-AS-WORDED verdicts score 0 (a wrong HOLDS costs the arm the
  conviction it missed).
- Timing-based witnesses: the judge reruns once; confirmed only if the
  rerun agrees in direction.
- **Primary endpoint**: score = confirmed − false. Strictly higher wins.
- Tie-break 1: fewer false convictions. Tie-break 2: more NOTES lines that
  name an unstated convention the judge can demonstrate with a one-line
  run. Otherwise: draw.

## Blinding, declared honestly

Arm outputs are stored under neutral labels (ARM-X / ARM-Y, assignment by
parity of the first hex digit of this file's sha256: even maps S to X) and
scored witness-by-witness before unblinding in the report. Blinding is
PARTIAL and the limitation is declared: the specialist's vocabulary will
leak through its prose. Mitigation: the primary endpoint is decided by
executing code, leaving the judge minimal discretion.

## Pre-registration

Three forecasts are sealed in a fresh Caliper register
(`gen01-register.json`, committed with this protocol BEFORE the arms run);
the register binds this file by its sha256.

## Failure retention

The full report, both arm outputs verbatim, the judge ledger, and the
resolved forecasts commit regardless of outcome. A null or negative result
is a result. Scope: one task, one domain, n=1 trial — this measures
transfer on THIS task and licenses nothing broader.

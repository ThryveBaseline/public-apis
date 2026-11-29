# Superforecast: public-apis upstream commit activity, 90 days from 2026-11-29

## Headline

**Will the upstream `public-apis/public-apis` repository record at least one new commit on its default branch (`master`) between 2026-11-29 and 2027-02-27?** — **about 40%** (band 30–50%).

## 1. Resolvable restatement

Resolves YES if, judged against the upstream repository `public-apis/public-apis` on GitHub, at least one commit with a committer date (or, more robustly, a push to the default branch recorded by GitHub) lands on `master` in the window 2026-11-29T00:00Z to 2027-02-27T23:59Z. A single merge commit, README tweak, or bot commit counts. Resolves NO if the branch tip is unchanged, or if the repository is archived/deleted with no new commit first (archival without a commit = NO).

**Judging caveat / data limitation:** I have no internet access. All data below comes from a local clone of the fork `ThryveBaseline/public-apis` (fetched today, 2026-11-29; history deepened to the full 5,108 commits back to 2016-03-20). The fork's `master` mirrors upstream *as of whenever the fork was last synced*, which I cannot verify. If the fork is stale, upstream may already have commits after 2026-08-14 that I cannot see — an asymmetric unknown that can only push the true probability **up**, never down. Resolution must be checked against upstream itself.

## 2. Observed data (outside view)

- Last visible commit on `master`: **2026-08-13 21:07 UTC** (merge of PR #6772 by maintainer "Astro_mike") — **107 days before window start**, 0 commits in the trailing 90 days.
- Full history: 5,108 commits, 2016-03-20 → 2026-08-14.

Commits per consecutive 90-day window, counting back from 2026-11-29 (full table; `git log origin/master --format=%cI`):

| Window end | Commits | | Window end | Commits |
|---|---|---|---|---|
| 2026-11-29 | 0 | | 2021-06-28 | 413 |
| 2026-08-31 | 329 | | 2021-03-30 | 134 |
| 2026-06-02 | 241 | | 2020-12-30 | 125 |
| 2026-03-04 | 1 | | 2020-10-01 | 43 |
| 2025-12-04 | 1 | | 2020-07-03 | 69 |
| 2025-09-05 | 0 | | 2020-04-04 | 25 |
| 2025-06-07 | 1 | | 2020-01-05 | 46 |
| 2025-03-09 | 0 | | 2019-10-07 | 79 |
| 2024-12-09 | 2 | | 2019-07-09 | 37 |
| 2024-09-10 | 2 | | 2019-04-10 | 43 |
| 2024-06-12 | 2 | | 2019-01-10 | 59 |
| 2024-03-14 | 0 | | 2018-10-12 | 70 (…) |
| 2023-12-15 | 2 | | 2018-01-15 | 259 |
| 2023-09-16 | 0 | | 2017-10-17 | 451 |
| 2023-06-18 | 0 | | 2017-07-19 | 175 |
| 2023-03-20 | 0 | | 2017-04-20 | 195 |
| 2022-12-20 | 0 | | 2017-01-20 | 75 |
| 2022-09-21 | 1 | | 2016-10-22 | 52 |
| 2022-06-23 | 1 | | 2016-07-24 | 171 (…) |
| 2022-03-25 | 334 | | 2016-04-25 | 252 |

Regime structure:

1. **Active era 2016 → Mar 2022**: continuous, 25–956 commits per 90-day window.
2. **Dormant era Mar 2022 → Feb 2026**: ~4 years with 0–2 commits per window; stray single commits at long intervals. Inter-commit gaps ≥60 days: 63, 61, **427**, **210**, 71, **200**, **168**, **106** days.
3. **Revival Feb/Mar → Aug 2026**: ~575 commits, near-daily batch merging of community PRs by maintainers "Arindam" (242 commits) and "Astro_mike" (26 merge batches), PR numbers up to #6856.
4. **Cliff stop 2026-08-14 → present**: sustained daily activity halts abruptly; 107 days of silence as of window start. This mirrors the March–May 2022 cliff, which was followed by a **427-day** gap.

## 3. Reference classes and base rates

- **(a) All 90-day windows in repo history with ≥1 commit:** 36/44 ≈ **82%**. Wrong class — dominated by the active era; the repo is visibly not in that regime.
- **(b) Dormant-era windows (Mar 2022–Mar 2026) with ≥1 commit:** 9/16 ≈ **56%**. Closer, but ignores that we are already 107 days into a gap.
- **(c) Conditional survival — gaps that reached 107 days, resolving within the next 90 (total gap ≤197d):** of gaps {427, 210, 200, 168}, only 168 qualifies → **1/4 = 25%**. Loosening to gaps ≥90d adds 106 → **2/5 = 40%**. Tiny n; treat as 25–40% with wide error.
- **(d) Closest single analog** — the 2022 post-burst cliff: silence lasted ~14 months → would resolve NO.

Starting point: blend of (b) and (c), anchored nearer (c) because the 107-day hazard condition is binding: **~35%**.

## 4. Adjustment table (inside view, applied after outside view)

| Factor | Direction | Magnitude |
|---|---|---|
| Cliff-stop pattern-matches 2022 (daily activity → abrupt, long abandonment) | ↓ | −5 pts |
| Maintainers demonstrably active only ~3.5 months ago, with large ongoing PR inflow (#6xxx range); one batch-merge session resolves YES | ↑ | +5 pts |
| Very low bar: any single commit (typo fix, security patch, bot, config change) counts, on one of GitHub's most-starred repos | ↑ | +3 pts |
| Fork-staleness: upstream may already have unseen post-Aug commits (asymmetric, YES-only) | ↑ | +3 pts |
| Dormant-era strays spaced ~3.5–14 months apart; being 107d in puts next-90d hazard below the per-window average | ↓ | −3 pts |

Net: 35% + 3 ≈ **38%**.

## 5. Decomposition check

P(YES) = P(revival maintainers return within window) + P(no return) × P(stray/one-off commit)
≈ 0.25 + 0.75 × 0.20 ≈ **0.40**. Consistent with the adjusted anchor; no conjunction error (the two paths are complementary, not conjunctive).

## 6. Pre-mortem

Assume this forecast failed badly.

- *Resolved YES, I said 40%:* most plausible miss — the fork snapshot was stale and upstream already had post-August commits; or the Aug-14 stop was a vacation/exam-season pause, not abandonment, and the maintainers resumed batch-merging in December. The Feb→Aug 2026 revival itself shows this repo can wake without warning.
- *Resolved NO, I said 40%:* I over-weighted the dormant-era stray-commit rate; post-cliff gaps (427d) behave differently from mid-dormancy gaps.
- One-time adjustment: these roughly offset; nudge up slightly for the YES-only fork-staleness asymmetry → **40%**.

## 7. Final estimate

- **Probability: ~40% (band 30–50%).** Evidence supports one-decade granularity, not single points.
- **Resolution criteria:** as in §1; must be checked against upstream `public-apis/public-apis` on GitHub after 2027-02-27. All data here is from a local fork clone with unverifiable sync recency; no internet or GitHub API access was available.
- **Update triggers:**
  1. Any upstream commit or merged PR observed before 2027-02-27 → resolves YES (to ~100%).
  2. Maintainer activity signals without a commit (PR review comments, issue triage by Arindam/Astro_mike, fork syncs showing post-Aug commits) → up to 65–75%.
  3. Reaching 2027-01-15 (gap ~155d) with continued total silence → down to ~20–25%; repository archived → ~5%.

## 8. Most-likely-error note

The weakest link is reference class (c): n = 4–5 gaps, and I cannot verify the fork reflects upstream today. Directionally, the fork-staleness problem and the "any commit counts" bar both bias toward under-forecasting YES, while the vivid 2022-cliff analog risks over-anchoring toward NO on a single case. Net, if this number is wrong, it is most likely **too low** by 10–15 points rather than too high.

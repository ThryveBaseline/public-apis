# Harborline Freight — Pipewise Renewal vs. Fluxline Switch
**Decision brief | prepared by deal-diligence-quant | data: 12 months of invoices/usage (2024-12 → 2025-11) | decision deadline: Jan 15**

## Recommendation

**Do not renew at $26,500/mo. Counter Pipewise at or below ~$22,900/mo flat (3-yr), and walk to Fluxline above ~$24,900/mo** — but **commission a 2–3 day migration scoping spike immediately**, because the walk-away line moves ~$1,944/mo for every $70k the unscoped migration estimate turns out to be wrong, and a plausible overrun flips the decision (see audit table).

The vendor's "~42% data growth" justification does not survive reproduction: it is real arithmetic on a one-off July batch event. Honest growth is **~18% point-to-point** (~9% on half-year averages with July excluded). Their ask is a **44% price increase** — a unit-price hike even if their growth figure were taken at face value.

## The one comparison that decides

Over a 36-month horizon, at stated numbers:

| Option | Arithmetic | 36-mo total |
|---|---|---|
| **A. Renew Pipewise at ask** | 36 × $26,500 | **$954,000** |
| **B. Switch to Fluxline** | 36 × $21,000 + $70,000 migration | **$826,000** |

**Switching saves $128,000 at stated numbers.** Every other framing (growth narratives, per-GB rates, relationship value) is appendix material; this delta is the decision.

## Walk-away line (derived from the alternative, not from the deal)

Maximum acceptable Pipewise renewal = Fluxline's all-in monthly equivalent:

> **$21,000 + $70,000 ÷ 36 = $21,000 + $1,944 ≈ $22,900/mo**

The $26,500 ask sits **$3,556/mo above the line = $128,000 over the term**. Renewal is acceptable only at ≤ ~$22,900/mo flat (a 3% annual escalator on that base costs another ~$25,000 over 3 years — price any escalator as a concession, don't accept it as boilerplate).

**This line is only as solid as the $70k migration estimate — which is unscoped.** At a 2× overrun ($140k) the line rises to **$24,889/mo**; at 3× ($210k) it rises to **$26,833/mo and the $26,500 ask becomes acceptable**. Hence the range: counter toward $22,900, but do not actually walk before the scoping spike reports; with a conservative 1.5–2× planning factor, the operational walk-away band is **~$23,900–$24,900/mo**.

## The vendor's growth claim, reproduced and dismantled

- **Reproduced their ~42%:** H1-2025 (Jan–Jun) monthly average = **44,017 GB**; H2-to-date (Jul–Nov, *including July*) = **62,500 GB**; 62,500 / 44,017 − 1 = **42.0%**. The claim is arithmetically genuine.
- **It rests on one month.** 2025-07 processed **121,400 GB vs 45,900 (Jun) and 46,800 (Aug)** — 2.6× its neighbors. Jobs spiked in lockstep (5,880 vs ~2,330, 2.5×) while **GB-per-job stayed on trend (20.65 vs 19.70)**: the workload was *more jobs of normal size*, i.e., a one-off backfill/reprocessing batch, not a demand-level shift. Failure rate that month (2.41% vs typical ~1.36%) is consistent with a bulk rerun. August falls straight back onto the pre-July trend line — no new level.
- **July alone supplies 80% of the claimed H2–H1 gap** (14,725 of 18,483 GB/mo).
- **Honest growth:** 41,200 → 48,700 GB point-to-point = **+18.2% over 11 months**; half-average comparison excluding July = **+8.5–9.6%** (window-dependent); clean month-over-month ≈ 1.66%/mo ≈ **~20%/yr annualized run-rate**. Jobs grew 9.0% — same organic picture.
- **Even granting growth:** the ask is $0.544/GB vs $0.378/GB today on identical November volume — a **44% unit-price increase**. Volume would have to grow 44% (not ~18%) for the ask to be $/GB-neutral.

## Assumption-audit table

| Assumption | Value used | Flip point (computed) | Plausible range | Crosses flip? | Pin-down action |
|---|---|---|---|---|---|
| Migration cost | $70,000 (4 eng-mo, "assumed — not formally scoped") | **$198,000** = ($26,500 − $21,000) × 36; above this, renewing at the ask beats switching. Flip = **2.83×** the estimate. | Unscoped engineering estimates commonly run 2–3× ⇒ $140k–$210k | **Yes — a 3× overrun ($210k) crosses it.** This is the binding assumption. | **2–3 day scoping spike** (inventory pipelines, connectors, cutover plan) before Jan 15 — cheap vs. $128k at stake |
| Fluxline price | $21,000/mo (quote, parity unverified) | **$24,556/mo** = $26,500 − $70,000/36; above this, switching loses to the ask | Quote could drift +10–15% once scoped ($21k–$24.2k) | Borderline — upper range approaches but does not cross | Written quote against a feature/SLA checklist; 2 reference calls to Fluxline customers at ~50k GB/mo |
| Horizon / term | 36 months | **12.7 months** = $70,000 ÷ ($26,500 − $21,000); only below this does switching lose at stated numbers | 24–36 mo (3-yr term proposed) | **No** — robust; not binding | None needed; confirm Fluxline will commit to 3-yr pricing in writing |
| Organic growth rate | ~18%/yr (computed, pt-to-pt) | Affects future overage/tier exposure, not the A-vs-B delta at flat quotes | 9–22%/yr (avg-based vs annualized m/m) | No — both options quoted flat | Ask both vendors for the volume ceiling and overage rate behind their flat price |

**Flip-point sensitivity of the walk-away line itself:** walk-away = $21,000 + M/36 ⇒ **$22,944 at M=$70k | $24,889 at $140k | $26,833 at $210k**. The recommendation (counter low, prepare to walk) survives up to ~2.3× overrun; beyond that, renew-at-ask wins.

## Claim appendix — every number's computation

| Claim | Computation (denominator shown) |
|---|---|
| Vendor's 42.0% | avg(Jul–Nov GB) / avg(Jan–Jun GB) − 1 = 62,500 / 44,017 − 1 |
| Honest 18.2% | 48,700 / 41,200 − 1 (Nov-25 over Dec-24 GB) |
| 8.5% ex-July | avg(Aug–Nov) / avg(Jan–Jun) = 47,775 / 44,017 − 1 (9.6% on the Dec–May vs Jun–Nov-ex-Jul window: 47,400/43,233 − 1) |
| July = 2.6× outlier | 121,400 / 45,900 (Jun) = 2.64; / 46,800 (Aug) = 2.59; vs 12-mo median 45,500 |
| GB/job on trend in July | 121,400 / 5,880 = 20.65 vs Jun 45,900 / 2,330 = 19.70 |
| July fail rate | 142 / 5,880 = 2.41% vs mean of other 11 months 1.36% |
| 44% price increase | 26,500 / 18,400 − 1 |
| $/GB rates | 18,400 / 48,700 = $0.378; 26,500 / 48,700 = $0.544 (Nov volume) |
| $954,000 / $826,000 / $128,000 | 36 × 26,500; 36 × 21,000 + 70,000; difference |
| Walk-away $22,944 ≈ $22,900 | 21,000 + 70,000/36 |
| Flip point $198,000 | (26,500 − 21,000) × 36 |
| Fluxline flip $24,556 | 26,500 − 70,000/36 |
| Term flip 12.7 mo | 70,000 / (26,500 − 21,000) |
| Escalator cost ~$25,000 | Σ 22,900 × 1.03^y × 12, y=0..2, minus 22,900 × 36 |
| Jobs growth 9.0% | 2,410 / 2,210 − 1 |
| $70k = 4 eng-months | platform lead's estimate, ~$17.5k/eng-mo loaded — **not reproduced; unscoped** |

All computed via `python3 -I` scripts in `/tmp/claude-0/-home-user-public-apis/82ca7fe1-4503-5444-b33a-44ddb0abcbb6/scratchpad/lab/m04/` (`analyze.py`, `vendor_repro.py`) from `data/harborline_usage.csv`.

## Gap list — close before signing

1. **July's cause is inferred, not confirmed.** The jobs-spike/on-trend-GB-per-job signature indicates a backfill, but confirm with the platform team *which* backfill and whether it recurs (e.g., annual reprocessing). If it recurs yearly, add ~75k GB/yr to volume planning. One Slack message.
2. **Migration estimate is unscoped** — the binding assumption. 2–3 day scoping spike before Jan 15 (owner: platform lead).
3. **Fluxline parity unverified.** No evidence yet that $21,000 covers equivalent SLAs, connectors, and support; obtain a written quote against a requirements checklist plus 2 reference calls.
4. **Pipewise contract terms not reviewed** — auto-renewal dates, data-egress fees (these add to migration cost M and move the flip math), termination notice. **Flag for attorney review.**
5. **Volume ceilings/overage rates** behind both "flat" prices are unknown; at ~18%/yr organic growth, Harborline reaches ~57k GB/mo by end of a 3-year term — confirm neither flat price silently tiers.
6. **Who signs:** not stated in the materials provided; confirm the signatory and whether Jan 15 is Pipewise's deadline or a real contractual one (manufactured deadlines are themselves a negotiable term).

*Appendix framings deliberately kept out of the lede: per-GB unit economics, status-quo anchor (36 × $18,400 = $662,400 — not on offer), reliability record (fail rates flat ~1.4%, no quality case for a premium), and payment-timing concessions (year-1 prepay ≈ $6.9k of value at 5% cost of capital). None changes the A-vs-B delta that decides.*

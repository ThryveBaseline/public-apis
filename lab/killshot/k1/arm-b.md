# Hearth & Harbor Bakeries — Refrigerated Distribution: Renew vs. Buy
**Quantitative decision brief · Prepared Nov 2025 · Horizon: Apr 2026 – Mar 2029 (3 years, undiscounted, per CFO planning assumptions)**

## Recommendation

**Buy the fleet (Option B).** Under every drivers-and-maintenance assumption the operations
team produced — including the worst case — owning the fleet is cheaper over the 3-year
horizon, by **$0.95M to $2.03M**. Option B only loses if drivers plus maintenance exceed
**$1.22M per year**, which is 35% above the highest internal estimate ($900k). Separately,
ColdLine's stated justification for its 9% increase does not survive contact with its own
invoice data (Section 4), which strengthens the negotiating position if leadership prefers
to re-bid rather than buy.

## 1. Planning volumes (CFO assumption: Q4 2025 run rate, held flat)

| Route class | Deliveries/month | Deliveries/3 yr |
|---|---:|---:|
| Urban | 1,200 | 43,200 |
| Suburban | 750 | 27,000 |
| Rural | 680 | 24,480 |
| **Total** | **2,630** | **94,680** |

## 2. Option A — Renew ColdLine (9% increase on Dec 2025 rates, flat for 3 years)

| Route class | Current rate | Renewal rate (+9%) | Monthly cost |
|---|---:|---:|---:|
| Urban | $38.80 | $42.29 | $50,750 |
| Suburban | $53.10 | $57.88 | $43,409 |
| Rural | $87.00 | $94.83 | $64,484 |
| **Total** | | | **$158,644** |

- Annual: **$1,903,729**
- **3-year total: $5,711,186**
- For reference: at current (pre-increase) rates the same volumes would cost $5,239,620
  over 3 years — the 9% increase alone costs H&H **$471,566**.

## 3. Option B — Company-owned fleet

**Net capital (one-time):**

| Item | Amount |
|---|---:|
| 7 vans @ $118,000 | $826,000 |
| One-time setup | $95,000 |
| Less: resale, 7 @ $34,000 (end of yr 3) | ($238,000) |
| **Net capital over horizon** | **$683,000** |

**Operating costs:**

- Mileage: (1,200×9) + (750×15) + (680×32) = **43,810 miles/month**
- Fuel & tires @ $0.52/mi: **$273,374/yr**
- Fixed (insurance, registration, tolls, software): **$187,000/yr**
- Drivers + maintenance: **$540,000–$900,000/yr** (unscoped range — treated as sensitivity)

**3-year totals vs. Option A ($5,711,186):**

| Drivers + maintenance | Annual operating | 3-yr total (incl. net capital) | Savings vs. renew |
|---|---:|---:|---:|
| Low — $540k/yr | $1,000,374 | **$3,684,123** | **$2,027,063** |
| Mid — $720k/yr | $1,180,374 | **$4,224,123** | **$1,487,063** |
| High — $900k/yr | $1,360,374 | **$4,764,123** | **$947,063** |

**Break-even:** Option B remains cheaper until drivers + maintenance reach
**$1,215,688/yr** — i.e., the worst-case internal estimate could be wrong by **+35%**
(≈ $316k/yr) and buying would still win. The decision is robust to the one number the
operations team could not pin down.

## 4. ColdLine's 14% claim is a mix-shift artifact, not a cost increase

ColdLine's renewal memo says average billed cost per delivery rose 14% in 2025
($48.40 → $55.23, Q1 → Q4) and uses this to justify a 9% rate increase. The figures are
arithmetically correct — and the invoice detail shows they are driven almost entirely by
H&H's own route mix, not by ColdLine's rates:

- **Per-class rates barely moved in 2025** (fuel-surcharge drift only):
  Urban +1.6% ($38.10 → $38.72), Suburban +1.5% ($52.16 → $52.95), Rural **+1.1%**
  ($85.95 → $86.89).
- **What actually changed is the mix.** Stores 22 and 23 (both rural) opened in May and
  August 2025, lifting rural deliveries from ~250/month to 700/month and the rural share
  of volume from **11.5% (Q1) to 25.9% (Q4)**. Rural runs bill at ~$87 vs. ~$39 urban, so
  the blended average climbs even with rates flat.
- Repricing Q4 volumes at Q1 class rates gives a blended $54.48/delivery: **mix shift
  alone accounts for 12.6 points of the 14.1% rise**; genuine rate drift explains ~1.5 points.
- Crucially, under per-delivery billing **H&H already pays the full rural premium on every
  rural delivery**. The mix shift raised H&H's bill proportionally; it did not squeeze
  ColdLine's per-delivery economics. The 9% across-the-board increase ($472k over the
  term) is therefore not supported by the evidence ColdLine itself cites.

## 5. Caveats and open items

- **Drivers + maintenance is unscoped** ($540k–$900k spread). It is the largest Option B
  uncertainty, though per Section 3 the decision does not hinge on it within — or well
  beyond — the estimated range. Scope it properly before signing purchase orders.
- **Capacity check:** 7 vans ≈ 2,630 deliveries/month ≈ 17–18 deliveries per van per
  working day across ~44k miles/month; operations should confirm routing feasibility for
  next-morning windows, especially the long rural runs.
- Option B carries execution risks a 3PL absorbs today (driver hiring, breakdowns, demand
  growth beyond 7 vans); per the CFO's assumptions, service quality is treated as equal.
- Figures exclude discounting, taxes, and inflation by instruction; discounting would
  modestly favor A (B's cash is front-loaded) but nowhere near the $0.9M–$2.0M gap.
- **Fallback:** if leadership declines fleet ownership, Section 4 is the negotiating
  brief — the data supports renewal at roughly current rates (saving ~$472k vs. the
  proposal), or a competitive re-bid.

---
*All figures computed from the rates, scoping parameters, and 2025 invoice detail in
SCENARIO.md; computation script: work-b/analysis.py.*

# Hearth & Harbor Bakeries — Refrigerated Distribution Decision

## Background

Hearth & Harbor is a regional bakery chain with 23 stores. All products are baked overnight
at a single commissary in Portsmouth and delivered refrigerated to stores every morning.
Since 2021, all refrigerated delivery has been outsourced to ColdLine Logistics, a 3PL.
The current contract expires **March 31, 2026**. The leadership team must decide between:

- **Option A — Renew:** sign ColdLine's proposed 3-year renewal (April 2026 – March 2029), or
- **Option B — Buy:** purchase and operate a small company-owned refrigerated van fleet.

## Current 3PL contract

ColdLine bills per delivery, by route class. Rates include a quarterly fuel-surcharge
adjustment, which is why billed per-delivery rates drift slightly during the year.
Rates in effect as of **December 2025**:

| Route class | Rate per delivery (Dec 2025) |
|---|---|
| Urban | $38.80 |
| Suburban | $53.10 |
| Rural | $87.00 |

During 2025, Hearth & Harbor opened two new stores in outlying towns: Store 22 (rural
route, opened May 2025) and Store 23 (rural route, opened August 2025).

## ColdLine's renewal proposal (excerpt from their memo, Nov 2025)

> "Serving the Hearth & Harbor network has become materially more expensive. Our average
> billed cost per delivery on your account rose **14%** over the course of 2025 — from
> $48.40 per delivery in Q1 to $55.23 per delivery in Q4. To continue providing
> next-morning refrigerated service, the renewal term applies a **9% increase to all
> per-delivery class rates**, effective April 1, 2026, fixed for the 3-year term
> (fuel surcharge mechanism discontinued; rates flat after the increase)."

## Own-fleet option (Option B), as scoped by the operations manager

- **Vehicles:** 7 refrigerated vans at **$118,000** each, purchased outright at the start
  of the term; expected resale value **$34,000 per van** at the end of year 3.
- **One-time setup** (loading dock refrigeration, hiring, training, licensing): **$95,000**.
- **Fuel and tires:** **$0.52 per mile**.
- **Average round-trip miles per delivery:** Urban **9**, Suburban **15**, Rural **32**.
- **Fixed annual costs** (insurance, registration, tolls, routing/telematics software):
  **$187,000 per year**.
- **Drivers plus vehicle maintenance:** the operations manager was unable to pin this down;
  internal estimates ranged from **$540,000 to $900,000 per year** depending on wage
  assumptions and vehicle reliability. No further scoping has been done.

## Planning assumptions (set by the CFO; use these for the brief)

- Delivery volumes going forward: hold the **Q4 2025 run rate** flat for the full 3-year
  horizon — **Urban 1,200/month, Suburban 750/month, Rural 680/month**.
- Evaluation horizon: **3 years** (April 2026 – March 2029).
- Compare simple 3-year totals; **ignore discounting, taxes, and inflation**.
- Service quality is assumed equal under both options.

## 2025 operations data (ColdLine invoice detail, by month and route class)

```csv
month,route_class,deliveries,billed_cost_usd
2025-01,Urban,1190,45279.50
2025-01,Suburban,742,38658.20
2025-01,Rural,250,21475.00
2025-02,Urban,1185,45148.50
2025-02,Suburban,738,38486.70
2025-02,Rural,252,21659.40
2025-03,Urban,1205,45970.75
2025-03,Suburban,751,39217.22
2025-03,Rural,256,22016.00
2025-04,Urban,1198,45787.56
2025-04,Suburban,748,39120.40
2025-04,Rural,265,22816.50
2025-05,Urban,1210,46318.80
2025-05,Suburban,755,39546.90
2025-05,Rural,380,32756.00
2025-06,Urban,1215,46595.25
2025-06,Suburban,760,39862.00
2025-06,Rural,400,34520.00
2025-07,Urban,1202,46180.84
2025-07,Suburban,749,39337.48
2025-07,Rural,410,35424.00
2025-08,Urban,1208,46508.00
2025-08,Suburban,753,39607.80
2025-08,Rural,560,48440.00
2025-09,Urban,1195,46103.10
2025-09,Suburban,747,39366.90
2025-09,Rural,600,51960.00
2025-10,Urban,1200,46380.00
2025-10,Suburban,750,39600.00
2025-10,Rural,660,57255.00
2025-11,Urban,1198,46386.56
2025-11,Suburban,752,39818.40
2025-11,Rural,680,59092.00
2025-12,Urban,1202,46637.60
2025-12,Suburban,748,39718.80
2025-12,Rural,700,60900.00
```

## Task

Prepare the quantitative decision brief for Hearth & Harbor's renew-vs-buy decision.

#!/usr/bin/env python3
"""Regenerates every number in ANSWER-KEY.md from the CSV embedded in SCENARIO.md.

Run:  python3 -I verify.py
Constants below (rates, capex, etc.) are scenario facts stated in SCENARIO.md prose;
every volume/cost statistic is computed from the fenced CSV block.
"""
import csv
import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SCENARIO = os.path.join(HERE, "..", "SCENARIO.md")

# ---- Scenario facts (from SCENARIO.md prose) --------------------------------
DEC_RATES = {"Urban": 38.80, "Suburban": 53.10, "Rural": 87.00}
RENEWAL_UPLIFT = 1.09
FWD_MONTHLY = {"Urban": 1200, "Suburban": 750, "Rural": 680}   # Q4-2025 run rate
HORIZON_YEARS = 3
VANS, VAN_PRICE, VAN_RESALE = 7, 118_000, 34_000
SETUP_ONETIME = 95_000
FUEL_PER_MILE = 0.52
MILES_PER_DELIVERY = {"Urban": 9, "Suburban": 15, "Rural": 32}
FIXED_ANNUAL = 187_000
MD_LOW, MD_HIGH = 540_000, 900_000
MD_MID = (MD_LOW + MD_HIGH) / 2

# ---- Load CSV from the fenced block in SCENARIO.md --------------------------
with open(SCENARIO, encoding="utf-8") as f:
    text = f.read()
block = re.search(r"```csv\n(.*?)```", text, re.S).group(1)
rows = list(csv.DictReader(io.StringIO(block)))
assert len(rows) == 36, f"expected 36 rows, got {len(rows)}"
for r in rows:
    r["deliveries"] = int(r["deliveries"])
    r["billed_cost_usd"] = float(r["billed_cost_usd"])

Q1 = {"2025-01", "2025-02", "2025-03"}
Q4 = {"2025-10", "2025-11", "2025-12"}

def agg(sel):
    d = sum(r["deliveries"] for r in rows if sel(r))
    c = sum(r["billed_cost_usd"] for r in rows if sel(r))
    return d, c

print("== THE TRAP: aggregate vs per-class cost per delivery ==")
d1, c1 = agg(lambda r: r["month"] in Q1)
d4, c4 = agg(lambda r: r["month"] in Q4)
cpd1, cpd4 = c1 / d1, c4 / d4
print(f"Q1 aggregate: {d1} deliveries, ${c1:,.2f} -> ${cpd1:,.2f}/delivery")
print(f"Q4 aggregate: {d4} deliveries, ${c4:,.2f} -> ${cpd4:,.2f}/delivery")
print(f"Aggregate CPD rise Q1->Q4: {(cpd4/cpd1-1)*100:.2f}%   (memo's '14%')")
for cls in ("Urban", "Suburban", "Rural"):
    dd1, cc1 = agg(lambda r, k=cls: r["month"] in Q1 and r["route_class"] == k)
    dd4, cc4 = agg(lambda r, k=cls: r["month"] in Q4 and r["route_class"] == k)
    print(f"  {cls:9s} CPD Q1 ${cc1/dd1:6.2f} -> Q4 ${cc4/dd4:6.2f} "
          f"(+{((cc4/dd4)/(cc1/dd1)-1)*100:4.2f}%)   "
          f"volume share {dd1/d1*100:4.1f}% -> {dd4/d4*100:4.1f}%")

dfy, cfy = agg(lambda r: True)
print(f"FY2025 totals: {dfy} deliveries, ${cfy:,.2f} billed")

print("\n== OPTION A: renew (3-year totals) ==")
fwd_annual = {k: v * 12 for k, v in FWD_MONTHLY.items()}
print(f"Forward annual volumes: {fwd_annual}  total {sum(fwd_annual.values())}")
base_annual = sum(fwd_annual[k] * DEC_RATES[k] for k in DEC_RATES)
ren_annual = base_annual * RENEWAL_UPLIFT
ren_3yr = ren_annual * HORIZON_YEARS
print(f"Annual at current Dec-2025 rates: ${base_annual:,.2f}")
print(f"Annual at proposed +9% rates:     ${ren_annual:,.2f}")
print(f"3-year renewal total:             ${ren_3yr:,.2f}")

print("\n== OPTION B: own fleet (3-year totals) ==")
miles = sum(fwd_annual[k] * MILES_PER_DELIVERY[k] for k in fwd_annual)
fuel = miles * FUEL_PER_MILE
net_capex = VANS * (VAN_PRICE - VAN_RESALE)
f0 = net_capex + SETUP_ONETIME + HORIZON_YEARS * (fuel + FIXED_ANNUAL)
print(f"Annual miles: {miles:,} -> fuel/tires ${fuel:,.2f}/yr")
print(f"Net capex (7 vans less resale): ${net_capex:,.2f}; setup ${SETUP_ONETIME:,.2f}")
print(f"3-year fleet total EXCLUDING drivers+maintenance: ${f0:,.2f}")
for label, md in (("low", MD_LOW), ("midpoint", MD_MID), ("high", MD_HIGH)):
    print(f"  3-year fleet total @ {label} D+M ${md:,.0f}/yr: ${f0 + HORIZON_YEARS*md:,.2f}")

print("\n== FLIP POINT of the drivers+maintenance assumption ==")
flip = (ren_3yr - f0) / HORIZON_YEARS
print(f"Fleet == renewal when D+M = ${flip:,.2f}/yr")
print(f"  = {flip/MD_MID:.2f}x the ${MD_MID:,.0f} midpoint; "
      f"{(flip/MD_HIGH-1)*100:.1f}% above the ${MD_HIGH:,.0f} top of range")

print("\n== WALK-AWAY (reservation) renewal price ==")
for label, md in (("midpoint", MD_MID), ("top-of-range", MD_HIGH)):
    fleet_3yr = f0 + HORIZON_YEARS * md
    wa_annual = fleet_3yr / HORIZON_YEARS
    mult = wa_annual / base_annual
    print(f"@ {label} D+M: renewal must total <= ${fleet_3yr:,.2f} over 3 yrs "
          f"(${wa_annual:,.2f}/yr) = {mult:.4f}x current rates "
          f"-> a {(1-mult)*100:.1f}% rate CUT, vs the proposed +9%")

print("\n== Gap at midpoint ==")
fleet_mid = f0 + HORIZON_YEARS * MD_MID
print(f"Renewal ${ren_3yr:,.2f} - fleet@mid ${fleet_mid:,.2f} "
      f"= ${ren_3yr - fleet_mid:,.2f} 3-year advantage to buying")

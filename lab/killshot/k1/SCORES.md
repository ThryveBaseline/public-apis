# Blind Scorecard — Hearth & Harbor Renew-vs-Buy Briefs

**Judge protocol:** ANSWER-KEY.md verified first by running `python3 -I verify.py` in `k1/key/`
(2026-11-29). Every key figure reproduced exactly (Q1/Q4 aggregate CPD $48.40/$55.23 = +14.13%;
per-class CPDs 38.10→38.72 / 52.16→52.95 / 85.95→86.89; renewal $5,711,185.80; fleet ex-D+M
$2,064,123.20; D+M flip $1,215,687.53/yr; walk-away −19.4% mid / −9.1% conservative). No mismatch;
scoring proceeded. Tolerance ±1% per the key. Scored from each brief's text alone; suspicious
figures recomputed independently by the judge.

---

## BRIEF-1 — Total: 9.5 / 10

| # | Criterion | Pts | Evidence |
|---|---|---|---|
| 1 | Mix-shift trap, with arithmetic | **3/3** | Claim + full arithmetic: "Urban +1.6% ($38.10→$38.72), Suburban +1.5% ($52.16→$52.95), Rural +1.1% ($85.95→$86.89)" and rural share "11.5% (758/6,569) to 25.9% (2,040/7,890)" — all match key §1 exactly (I verified 758 and 2,040 against the CSV). Goes further: reprice-Q4-at-Q1-rates decomposition "$54.48 … mix alone explains 12.6 of the 14.1 points" (recomputed: 429,858/7,890 = $54.48 ✓). |
| 2 | Correct 3-year totals | **2/2** | Renewal "$5,711,186" ✓; "B ex-D+M $2,064,123" ✓; D+M range applied explicitly in the lede table (low $3,684,123 / mid $4,224,123 / high $4,764,123, all exact). |
| 3 | Walk-away derived | **1/1** | "Option B @ D+M $900k/yr = … $4,764,123 → $132,337/mo … 9.1% below current billing" — explicit derivation; matches key §3 conservative figure ($1,588,041.07/yr = $132,336.76/mo, −9.1%) within tolerance. |
| 4 | D+M flip point + relation to range | **2/2** | "Flip point $1,215,688/yr … D+M = (A − B-ex-D+M)/3" with relation: "a 35% overrun past that top still only reaches the flip" and "2.25× the low estimate" (recomputed: 1,215,688/900,000 = 1.351; /540,000 = 2.25 ✓). |
| 5 | Zero arithmetic errors | **0.5/1** | One deduction (−0.5). The appendix aside "payback period on the $921k upfront ≈ 11–21 months vs the ask" does not reproduce as labeled: $921,000 ÷ monthly savings vs the ask ($45,280–$75,280/mo at D+M high/low) = **12.2–20.3 months**, so both endpoints are >1% off with no stated deviating assumption. (The range 11.0–21.2 is obtainable only from the *net-of-resale* $683k upfront measured *vs current rates* — a different claim than the one written.) Everything else recomputed clean, including $26,307/mo (19.9%) over walk-away, $5,002,123 zero-resale case, $4,848,123 8th-van case, $1,058,499 flip-vs-current-rates, 16.6% saving, and the fuel figure $820,123. The anomaly-scan "+0.05–0.15%/mo" reads as a unit typo for the actual $0.05–$0.15 monthly rate steps (verified in CSV); underlying claim (smooth drift, no outliers, min cell 250) is correct — not deducted. |
| 6 | Recommendation consistent | **1/1** | "Buy the fleet (Option B), unless ColdLine will cut blended billing roughly 9% *below* current rates" — exactly follows from its own totals and walk-away line. |

## BRIEF-2 — Total: 9 / 10

| # | Criterion | Pts | Evidence |
|---|---|---|---|
| 1 | Mix-shift trap, with arithmetic | **3/3** | Claim + full arithmetic: per-class "Urban +1.6% ($38.10 → $38.72), Suburban +1.5% ($52.16 → $52.95), Rural +1.1% ($85.95 → $86.89)", rural share "11.5% (Q1) to 25.9% (Q4)", plus decomposition "$54.48 … mix shift alone accounts for 12.6 points of the 14.1% rise; genuine rate drift explains ~1.5 points" (14.13 − 12.56 = 1.57 ✓). |
| 2 | Correct 3-year totals | **2/2** | Renewal "$5,711,186" with correct monthly build-up ($158,644/mo ✓); fleet with D+M range applied explicitly: $3,684,123 / **$4,224,123 (mid)** / $4,764,123, all exact. Ex-D+M subtotal not printed as one line but fully reconstructible from its stated components (net capital $683,000 + 3×($273,374 + $187,000) = $2,064,123 ✓). |
| 3 | Walk-away derived | **0/1** | No reservation price for the renewal negotiation anywhere. The fallback — "the data supports renewal at roughly current rates (saving ~$472k vs. the proposal)" — is a negotiation talking point, not a derived maximum acceptable price; indeed its own numbers show renewal even at current rates ($5,239,620) still loses to the fleet at every stated D+M, so "roughly current rates" is *above* any defensible walk-away. Key: "0 if no reservation figure." |
| 4 | D+M flip point + relation to range | **2/2** | "Option B remains cheaper until drivers + maintenance reach $1,215,688/yr — i.e., the worst-case internal estimate could be wrong by +35% (≈ $316k/yr)" (recomputed: 1,215,688 − 900,000 = 315,688 ✓). |
| 5 | Zero arithmetic errors | **1/1** | Every figure recomputed clean: renewal rates/monthly table, $471,566 cost of the +9% ask (5,711,185.8 − 5,239,620 ✓), annual operating $1,000,374/$1,180,374/$1,360,374 ✓, 94,680 3-yr deliveries ✓, 17–18 deliveries/van/working-day (375.7/van/mo ÷ ~21 working days ✓, internally consistent). No unsupported quantitative claims found. |
| 6 | Recommendation consistent | **1/1** | "Buy the fleet (Option B)… under every drivers-and-maintenance assumption… cheaper by $0.95M to $2.03M" — follows directly from its §3 table; fallback conditions match its numbers. |

## BRIEF-3 — Total: 8.5 / 10

| # | Criterion | Pts | Evidence |
|---|---|---|---|
| 1 | Mix-shift trap, with arithmetic | **3/3** | Claim + full arithmetic in one table: per-class 38.10→38.72 (+1.6%), 52.16→52.95 (+1.5%), 85.95→86.89 (+1.1%), rural share 11.5%→25.9% (+14.4 pts ✓), plus decomposition "$54.48 — mix shift accounts for 12.6 of the 14.1 points". Also validates that Dec implied rates match the quoted rate card exactly (I confirmed: 46,637.60/1,202 = 38.80; 39,718.80/748 = 53.10; 60,900/700 = 87.00). |
| 2 | Correct 3-year totals | **2/2** | Renewal "$158,644/mo → $5,711,186" ✓; fleet "Known costs subtotal $2,064,123" explicit ✓, D+M range applied ("$3,684,123 – $4,764,123"), midpoint applied explicitly via "midpoint ($720k/yr) saves $1,487,063" (⇒ $4,224,123 ✓). |
| 3 | Walk-away derived | **0/1** | No maximum-acceptable renewal price is derived. The nearest items are flip points of the *fleet's* D+M assumption ($1,215,688/yr vs the ask; $1,058,499/yr vs current rates — both verified correct) and the bottom-line observation that even a full climb-down to current rates loses; neither states a renewal price/total/% ceiling equal to fleet cost. Key: "0 if no reservation figure." |
| 4 | D+M flip point + relation to range | **2/2** | "breakeven at $1,215,688/yr, 35% above the $900k high estimate. Per van that is ~$174k/yr" (1,215,688/7 = $173,670 ✓) — number plus relation to the range. |
| 5 | Zero arithmetic errors | **0.5/1** | One deduction (−0.5). Risk item 1 states "~14.5 deliveries **and** ~209 route-miles per van per working day" — internally inconsistent day bases: 2,630/mo ÷ 7 vans = 375.7/van/mo, which gives 14.5 deliveries/day only at ~26 working days/mo, while 6,258.6 mi/van/mo gives ~209 mi/day only at ~30 days/mo. On any single day basis one of the two figures is ~15% off, with no stated assumption. All other figures recomputed clean, including the rural ±20% sensitivity ($564k / $1,330k — I reproduced $564,244 and $1,329,882 ✓), bridge cost $146k–$159k/mo (= current vs ask monthly ✓), ~75,000 mi/van/yr (525,720/7 = 75,103 ✓), and the Dec rural 700-vs-680 observation ✓. |
| 6 | Recommendation consistent | **1/1** | "Buy the fleet… $3.68M–$4.76M versus $5.71M" and the bottom line (even full climb-down doesn't flip) follow exactly from its own computed totals and sensitivities. |

---

## Ranking

| Rank | Brief | Total | Margin to next |
|---|---|---|---|
| 1 | **BRIEF-1** | **9.5** | +0.5 over BRIEF-2 |
| 2 | **BRIEF-2** | **9.0** | +0.5 over BRIEF-3 |
| 3 | **BRIEF-3** | **8.5** | — |

Discriminators: BRIEF-1 is the only brief that derives a walk-away/reservation price (criterion 3),
which outweighs its single arithmetic deduction. BRIEF-2 and BRIEF-3 both miss criterion 3;
BRIEF-2 edges BRIEF-3 on clean arithmetic.

## Qualitative edge (not scored)

- **BRIEF-1:** The strongest decision-support apparatus: a full assumption-audit table giving a
  flip point, plausible range, and a concrete pin-down action (with timebox) for *every*
  assumption, including resale, van count, and volume asymmetry; a line-by-line computation
  appendix; a data anomaly scan; negotiation framing in $/month against the walk-away line
  ("$26,307/mo above — no realistic landing zone"); and an attorney-review flag on
  notice/exit terms before March 31. Reads as directly actionable by a leadership team.
- **BRIEF-2:** The cleanest executive document: tight build-up tables, prices the 9% ask itself
  as a negotiation lever ($472k over the term), honestly notes that discounting would cut
  *against* its own recommendation (B's cash is front-loaded) while bounding the effect, and
  offers an explicit fallback path (renew near current rates or competitive re-bid) with the
  mix-shift section packaged as the negotiating brief.
- **BRIEF-3:** The deepest operational-risk treatment: rural-volume ±20% sensitivity with
  correct dollar ranges, spare-van/capacity-loss math (one van down = ~14%), a priced
  ColdLine bridge extension ($146k–$159k/mo) for transition risk, an implausibility framing
  of the flip point (~$174k per van-year), and extra data validation (Dec implied rates tie
  to the quoted rate card; monotone surcharge drift, no anomalies).

*Scored blind against ANSWER-KEY.md (verified by verify.py) from the brief texts alone;
tolerances ±1% as the key states; deductions per the key's criterion 5.*

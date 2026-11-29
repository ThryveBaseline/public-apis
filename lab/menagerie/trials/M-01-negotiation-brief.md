# Negotiation Brief — MedCore Analytics × Datavault Data-Warehouse Renewal

Prepared for: MedCore Analytics (40-person health-data startup; data team of 4 engineers; board headcount freeze in effect)
Counterparty: Datavault (incumbent data-warehouse vendor)
Deadline structure: MedCore's contract expires in 10 weeks. Datavault's fiscal year ends in 6 weeks; the account rep earns accelerators on multi-year deals closed before then.

Honest headline before the numbers: MedCore's structural position is weaker than it looks, and this brief plans from that fact. The tactical window of the next 6 weeks is the strongest card MedCore will ever hold in this relationship. The plan below uses it without bluffing.

---

## 1. The arithmetic: proposal, baseline, BATNA, reservation price

### 1.1 Datavault's proposal, totaled

3-year renewal at $520k/yr with an 8% annual escalator:

| Year | Rate |
|---|---|
| Y1 | $520,000 |
| Y2 | $520,000 × 1.08 = $561,600 |
| Y3 | $561,600 × 1.08 = $606,528 |
| **3-yr total** | **$1,688,128 (~$1.69M)** |

Effective average: ~$563k/yr — a **48% increase** over the current $380k/yr. At the current rate, 3 years would cost 3 × $380k = **$1.14M**. The proposal therefore asks MedCore to pay a **renewal delta of ~$548k over 3 years** above the status-quo rate.

### 1.2 BATNA: migrate to Google BigQuery — fully loaded cost

Given one-time costs:
- Migration labor: 5 engineer-months ≈ **$110k** (loaded cost of internal engineers' time)
- Dual-running: ≈ **$95k** (note: $95k ≈ 3 months at the current $380k/yr rate — consistent with a ~3-month overlap; a sanity check, not a new fact)
- One-time subtotal: **$205k**

Loading for the constraints the scenario imposes:

**(a) Headcount freeze makes the $110k an opportunity cost, not just a cash cost.** The board has frozen headcount, so the 5 engineer-months cannot be hired in; they come out of a 4-engineer team. That is ~1.25 engineers for 4 months, or ~30–40% of data-team capacity for a quarter-plus, in roadmap work not done. Elapsed migration time on a constrained team realistically stretches to **5–7 months**, not 5 calendar months. I load an execution-risk contingency of **25–50% of the migration labor figure: +$30k–$55k** (overrun plus delayed-roadmap drag). *Assumption, stated as such: the freeze also blocks contractor backfill. If contractors are permitted, the contingency shrinks — intelligence gap #5.*

**(b) BigQuery run-rate is not given — assumption with range.** For a 40-person health-data startup currently at $380k/yr, a comparable BigQuery workload typically lands at parity to ~25% cheaper, with variance driven by query patterns and optimization effort. **Assumed range: $280k–$380k/yr; planning midpoint $330k/yr.** This is the largest unknown in the whole brief — intelligence gap #1, closable with a 2-week sizing/PoC exercise.

**(c) The BATNA cannot execute inside the 10-week window.** A 5–7-month migration does not fit in 10 weeks. Walking away therefore *requires* a bridge: a short extension at or near the current rate (or month-to-month). The BATNA is only credible if the bridge is secured — see §4 and the tripwire. Bridge cost at the current rate is already inside the run-rate math; a punitive bridge premium would add to it (gap #3).

**Fully loaded 3-year BATNA cost:**

| Component | Low | Mid | High |
|---|---|---|---|
| Migration labor | $110k | $110k | $110k |
| Dual-running | $95k | $95k | $95k |
| Execution-risk contingency (headcount freeze) | $30k | $45k | $55k |
| BigQuery run-rate × 3 yrs | $840k ($280k/yr) | $990k ($330k/yr) | $1,140k ($380k/yr) |
| **3-yr BATNA total** | **$1.075M** | **$1.24M** | **$1.40M** |

### 1.3 Reservation price — derived from the BATNA, not from hope

Rule: accept a Datavault deal only if its 3-year total is at or below the fully loaded BATNA. Set the reservation at the **conservative (high) end** until the BigQuery sizing closes gap #1 — a reservation price must survive the worst honest reading of the alternative:

> **Reservation price: $1.40M over 3 years ≈ $465k/yr flat-equivalent (or lower-base + capped-escalator combinations totaling ≤ $1.40M).**

Cross-check against the delta framing: the proposal's ~$548k premium over the current rate exceeds the ~$205k+contingency (~$250k) switching cost by roughly $300k even if BigQuery merely matches today's $380k price. Datavault's offer as written is **~$290k above the reservation price** ($1.688M vs $1.40M). It is a losing deal, and the brief treats it as one.

If the sizing exercise lands BigQuery at the midpoint, the reservation drops to **~$1.24M (~$413k/yr)**. Re-derive the number from the PoC data before the final round; never move it to "get the deal done."

### 1.4 Target and anchor

- **Target:** 3-year total ≈ **$1.20M–$1.26M** — e.g., $400k–$420k/yr flat, 0% escalator; comfortably below reservation, a genuine win over the BATNA midpoint.
- **Opening anchor:** **$380k/yr flat, 1-year term** (i.e., renew at current rate, short term). Rationale: it is defensible from the arithmetic (Datavault must beat a ~$1.1–1.4M alternative), it reprices the conversation off Datavault's $520k anchor, and it withholds the one thing the rep most needs — the multi-year term — as currency to sell back.

---

## 2. Interest map

| Party | Stated position | Underlying interest | Tradeability |
|---|---|---|---|
| Datavault (rep) | "3 years at $520k + 8%, standard terms" | **Personal accelerator compensation requiring a multi-year close within 6 weeks** — the rep's real deadline is 4 weeks tighter than MedCore's | Highly tradeable: term length and *signature timing* are worth real price concessions to this individual |
| Datavault (company) | List-price discipline, escalators "standard" | Net revenue retention and renewal-rate metrics; keeping a health-data logo (regulated-industry proof point); avoiding a public churn story a competitor (Google) can cite | Tradeable: case-study/logo rights, reference calls, and renewal-at-all have value beyond this contract's dollars |
| Datavault (deal desk / whoever signs) | Unknown | Discount-approval thresholds, quarter/FYE revenue recognition | Unknown — intelligence gap #2 |
| MedCore (company) | "Renew at a fair price or migrate" | Predictable cost under a frozen budget; data-team capacity protected for product roadmap; HIPAA/BAA continuity; no service gap at week 10 | Price and escalator are the conflict; continuity is shared |
| MedCore (data team, 4 engs) | — | Avoid a forced-march migration on top of roadmap; but also avoid lock-in resentment | Partially aligned with Datavault (both prefer renewal) — the rep knows this; don't let it leak as eagerness |
| Shared | — | Both sides genuinely prefer a renewal over churn; both prefer resolution inside ~6 weeks | Foundation for a fast, structured close — on MedCore's numbers |

Positions vs interests, in one line: Datavault's *position* is a 48% uplift; its *interests* are a multi-year signature in 6 weeks and a retained logo — both of which MedCore can grant at a far lower price than $520k.

---

## 3. Leverage audit — MedCore's weaknesses first

**MedCore's weaknesses (do not kid ourselves):**
1. **The BATNA does not fit the clock.** 10 weeks to expiry vs a 5–7-month migration: MedCore cannot actually be on BigQuery before the contract lapses. Without a secured bridge, "we'll migrate" is a bluff, and this brief does not run bluffs.
2. **Frozen headcount.** The 5 engineer-months must come from 4 people; Datavault can reasonably doubt MedCore's appetite to burn a third of its data team for a quarter.
3. **Real switching costs (~$205k+)** and migration execution risk in a regulated health-data environment.
4. **Information disadvantage:** Datavault sees MedCore's usage telemetry and likely knows the team is small and frozen.

**MedCore's strengths:**
1. **The 4-week time asymmetry.** The rep's accelerator deadline (6 weeks) comes before MedCore's expiry (10 weeks). MedCore can let the rep's clock run; the rep cannot let MedCore's run. Every week of silence costs the rep money and costs MedCore nothing until week ~8.
2. **A quantified, credible alternative** — made credible by *actually starting it*: run the BigQuery sizing/PoC now (≈2 weeks, small time-box), truthfully mentionable as in progress.
3. **The multi-year term itself is the prize.** MedCore can always sign a 1-year or bridge deal; only MedCore can give the rep the 3-year close that pays the accelerator.
4. **Logo value:** a health-data startup churning to Google is a story Datavault's marketing and the rep's manager both want to avoid.

**Net assessment, stated plainly:** On structural fundamentals — switching cost, frozen team, timeline — **Datavault holds more leverage**, and would win a patient war of attrition. But **inside the next 6 weeks the tactical leverage runs to MedCore**, because the counterparty's effective decision-maker (the rep) faces a harder, more personal deadline than MedCore does. The strategy is therefore to negotiate hard *now*, conclude within the rep's window if the price clears the reservation, and hold the 1-year bridge as a real, priced fallback — not to drift past week 6, where MedCore's structural weakness starts to dominate.

---

## 4. Concession ladder — every give purchases a get

Open at the anchor; retreat only in exchange for the named get. No unilateral moves.

| Step | MedCore gives | MedCore gets | 3-yr-equivalent total |
|---|---|---|---|
| **Anchor** | Willingness to renew at all | **$380k/yr flat, 1-year term**; migration prep continues openly | $1.14M (if extended at same rate) |
| **Retreat 1** | **2-year term** (partial accelerator value) | $390k/yr, **0% escalator**, terms otherwise flat | ~$1.17M |
| **Retreat 2** | **3-year term + signature before Datavault's FYE** (full accelerator — the big give; it is sold once, at full price) | **$400–420k/yr base, escalator capped ≤3% starting Y2**, termination-for-convenience or benchmarking clause at month 18 | ~$1.23–1.30M |
| **Retreat 3 (final)** | Up to **$440k/yr (≤3% cap)** *plus* non-price sweeteners: annual-prepay payment timing, public case study / logo rights, 2 reference calls per year | FYE-signed 3-year deal only if **total ≤ $1.40M**, data-export assistance clause, SLA credits | ≤ $1.40M — at the line |
| **Walk-away tripwire** | — | **Any structure totaling > $1.40M over 3 years, or any uncapped escalator > 4%, or refusal of a bridge if talks pass week 8 → stop negotiating the 3-year.** Execute: sign 1-year/6-month bridge at nearest-to-current rate, green-light migration, inform the board the same week. | — |

The tripwire is operational, not decorative: at week 8 without a signable ≤$1.40M structure, the bridge conversation *replaces* the renewal conversation. A no-deal-plus-migration outcome at ~$1.24M (mid BATNA) beats signing at $1.69M by ~$450k. That is a win, and the team should be told in advance that it will be called one.

**Non-price currency inventory** (give these before giving dollars): term length, signature timing (before FYE), payment timing (annual prepay), case-study/logo rights, reference calls, expansion right-of-first-refusal. **Never give:** uncapped escalators, auto-renewal without notice windows, weakened data-export rights.

---

## 5. Opening script and if/then playbook

**Opening (to the rep, ~week 1–2, after the PoC is underway):**
"We've modeled the renewal against a full migration — one-time costs around $205k, and run-rate quotes we're validating in a sizing exercise that's already running. On those numbers, the $520k-plus-8% structure costs us roughly $550k more over three years than staying at our current rate, and several hundred thousand more than switching. We'd prefer to stay — continuity matters to us — and we can move quickly on a multi-year signature if the economics work. Our starting point is our current rate. What can you do on base and escalator if we're able to sign within your fiscal year?"

Everything in that script is true. No tactic in this brief relies on misrepresenting facts; the migration threat is credible only because the PoC is real.

**If/then responses to the three most likely Datavault moves:**

1. **"This pricing expires at our fiscal year end — after that it gets worse."**
   → "Understood — and our contract runs 4 weeks past your year end, so your deadline is tighter than ours. If closing this quarter matters to you, the path is a number that beats our migration math. Otherwise we're comfortable discussing a short extension and continuing in your new fiscal year." (True; calmly exposes the asymmetry.)

2. **"The 8% escalator is standard / non-negotiable."**
   → "Then let's trade structure for it: we'll discuss a higher flat base in exchange for 0%, or keep a lower base with a hard 3% cap. An uncapped 8% compounds to a 17% uplift by Year 3 on top of a 37% Year-1 increase — that combination doesn't clear our walk-away line under any base we could accept." (Shift from arguing the term to pricing it.)

3. **"A 1-year deal will be priced much higher / we can't offer short terms."**
   → "That's your call to make — but note that a punitive 1-year price just raises our certainty about migrating, and the one-time switching cost is only ~$205k against your proposed three-year premium of ~$550k. The multi-year is available this month, on the numbers we've shown you." (Reprices their threat using their own proposal.)

**Likely fourth move — going over the rep's head stalls / deal desk says no:** ask directly who approves non-standard discounts and request a call with that person before week 4 (see gap #2); do not spend concessions on someone who cannot bank them.

---

## 6. Intelligence gaps — close before the first pricing call

1. **Actual BigQuery run-rate for MedCore's workload.** Close: 2-week time-boxed sizing/PoC (one engineer, part-time) using current query logs; get Google's startup/commit pricing in writing. This single number moves the reservation price by up to ~$160k.
2. **Datavault's discount authority and decision process.** Who signs: rep, manager, deal desk? What discount threshold needs which approval? Close: ask the rep directly; check for published renewal/discount norms for Datavault-class vendors.
3. **Current contract's expiry mechanics.** Auto-renew? Month-to-month holdover? Notice deadlines (a 60-day notice clause would be due *now*)? Extension pricing? Close: counsel reads the contract this week — this gates the entire bridge strategy.
4. **Data-export/egress terms and costs** in the current contract (migration feasibility and cost rider). Close: same contract review plus a Datavault support query on export tooling.
5. **Does the headcount freeze block contractors?** Close: one question to the CFO/board sponsor; a contractor exception materially strengthens the BATNA.
6. **BAA/HIPAA posture on BigQuery** for MedCore's specific data flows (Google signs BAAs, but MedCore's compliance officer must confirm scope). Close: 1-week compliance review in parallel with the PoC.
7. **Datavault's churn pressure:** any public layoffs, lost logos, or competitive losses this year that raise the value of retaining MedCore. Close: public-source scan (news, review sites, job boards).

---

## 7. For attorney review (strategy here is not legal advice)

Flag before signature: termination-for-convenience and benchmarking clauses; escalator definition and cap language; auto-renewal and notice-period mechanics; data-export rights, formats, assistance obligations, and egress fees; BAA terms and breach-notification obligations on both the renewal and any BigQuery agreement; SLA remedies; payment-timing terms if annual prepay is traded; and the current contract's holdover/extension provisions (gap #3).

---

### Decision discipline (read last, remember first)

- Reservation price **$1.40M / 3 yrs** is a documented hard limit derived from the costed BATNA. It moves only when gap #1's data moves it — in either direction — never because a deal is "close."
- Signing Datavault's proposal as offered ($1.69M) would be a **~$290k+ loss versus the alternative**. Walking away above the line is the success case, not the failure case.
- The 6-week window is MedCore's moment of maximum leverage. Use it; do not let the rep's urgency become MedCore's.

# AUDIT — "ANNO 2031: Dispatches from the API Commons" (Project Cassandra, stage 3)

**Auditor:** calibration-auditor (Gen-3) · **Date:** 2026-11-29
**Law of the case:** `lab/cassandra/FORECASTS-2031.md` (F1–F7 with probabilities and the correlation section the register itself marks *mandatory for joint use*); `lab/cassandra/ANNO-2031-DOSSIER.md` (licensed world-state; Forecast Register; Appendix B furniture; load-bearing-numbers table). Present-day ground truth: `lab/prototypes/apis.json` (recomputed with python3 -I), `lab/menagerie/trials/M-02-api-ecosystem-brief.md`.
**Contract audited:** every claim sourced [2026], tagged [F#, p%], or declared furniture; counterfactuals fenced with probability; conjunctions use the register's own joint numbers; modal-world frame declared up front.

---

## 1. Ground-truth recomputation — all [2026] figures verified

Recomputed from `apis.json` (1,672 entries):

| Dispatch claim | Recomputed | Verdict |
|---|---|---|
| 1,672 entries; 51 categories | 1,672; 51 | ✓ |
| 784 keyless = 46.9% | 784/1,672 = 46.89% | ✓ |
| Register's auth split 784 / 731 / 150 / 6 X-Mashape-Key / 1 User-Agent; 92 non-HTTPS; 977 CORS-unknown | identical | ✓ |
| 298/1,672 = 17.8% grab-and-go (no auth ∧ HTTPS ∧ CORS "Yes") | 298 = 17.82% | ✓ |
| 65/784 no-auth lack HTTPS (8.3%) vs 27/888 keyed (3.0%) | 65 (8.29%) vs 27 (3.04%) | ✓ |
| 12 smallest categories, Events (3) and Patent (4) up to Blockchain (14), hold 97 APIs | exactly those 12, sum 97 | ✓ |
| 22 categories ≤20 entries hold 280 APIs | 22 categories, sum 280 | ✓ |
| Development 148, Government 101, Games & Comics 98 | 148 / 101 / 98 | ✓ |

**Zero discrepancies.** The footer's claim "all figures recomputed from raw data before printing" is borne out.

## 2. Derived-2031 arithmetic rechecked

| Claim | Recomputation | Verdict |
|---|---|---|
| "Roughly 500 ... dead (1,672 × 0.30 ≈ 502)" | 501.6 | ✓, derivation shown inline |
| "one-in-three chance of being gone [F2, ~70% survival]" | 1 − 0.70 = 0.30 | ✓ |
| Keyless survive ~66%, keyed ~73%; ~519 + ~648 = 1,167 alive; keyless share 44.5% | Dossier row 2: 0.469(x+2)+0.531x = 8.5 → keyless 9.6%/yr, keyed 7.6%/yr; 0.904^4.1 = 0.661, 0.924^4.1 = 0.723; 784×0.661 = 518.3, 888×0.723 = 642→ table's 648 uses 0.73; 519/1,167 = 44.5%; blended check 0.469×0.66 + 0.531×0.73 = 0.697 ≈ 0.70 ✓ | ✓ within rounding (see Acquittals, notes a–b) |
| 12 smallest: 97 × 0.30 ≈ 29 deaths; Events 3→~2, Patent 4→~3 | 29.1; 2.1; 2.8 | ✓ |
| "3-entry shelf goes fully extinct ... ~2.7%" | 0.3³ = 0.027 | ✓ |
| 22-category widening: 280 × 0.30 = 84 | 84.0 | ✓ |
| Grab-and-go 298 → ~167 ≈ 10% [F2 × F5] | 298 × 0.66 = 196.7; × 0.85 = 167.2; 167/1,672 = 10.0% — sequential application (dossier ST-4's double-count fix is honored) | ✓ |
| "$50K a year in annualized GMV, two-plus orders of magnitude under ... $10M [F7]" | 2M txns/mo × $0.002 = $4K/mo ≈ $48K/yr; $10M/$50K = 200 = 10^2.3 → "two-plus orders" | ✓ |
| Frame: "(60%) and ... (55%) ... multiply to roughly one-in-three" | 0.60 × 0.55 = 0.33 | ✓ |
| Frame: "The full conjunction is ... a minority outcome" | Independence product over the modal set: 0.60 × 0.78 × 0.80 × 0.93 × 0.55 × 0.96 × 0.65 ≈ 0.12; register's correlations raise it somewhat, still ≪ 0.5 | ✓ licensed |

## 3. Tag-by-tag license check

- **Modal-frame declaration:** present, up front, correct in both halves — modal world named, full conjunction explicitly disbelieved, F1 × F5 product shown with the register's blessing for near-independence (F1 is in the register's "comparatively independent" set; using it, not F3/F5/F7 pairs, for the worked product is the *correct* pair to multiply naively). ✓
- **[F1, 60%]** banner commit: modal resolution YES, narrated as fact under the declared modal frame; "a single README security notice resolves YES" is F1's own bar. ✓
- **[F2]** uses (×5): all consistent with ~70% central; judge-instruction echo ("anti-agent blocking masquerades as rot") is F2's own text. ✓
- **[F4, 93%]** uses (×3): see Acquittals (closest call of the audit). ✓, narrowly
- **[F5, 55%]** uses (×4): modal YES; "4 of 20 moved" matches dossier row 7; CoinGecko's 2024 demo-key move is F5's own reference class (present data); the counterfactual box "**[F5 NO, 45%]**" is a properly fenced branch with the right complement (100 − 55 = 45). ✓ — this is the contract's counterfactual clause honored.
- **[F6, 96%]** uses (×2): ✓ (see Acquittals on "hyperscalers" plural).
- **[F7, 65% NO]** uses (×3): probability correct against the register's 35% YES. See Finding 1 on the dropped conditional.
- **[F3, 80% NO]** uses (×2): probability matches the register's unconditional 20% YES. See Finding 1.
- **"What the Bureau is watching":** all three update triggers (F2 12%/6% → ~60%/~76%; F5 ≥2-by-2028 → ~80%, zero → ~35%; F7 1M txns/mo → ~65%) match the register verbatim. ✓
- **Furniture:** all six invented entities used in the text (Project Breakwater, the returning maintainer, the Demografix memo, the two x402 platforms, the IETF-track working group, the library kid) are declared in the piece's own Register *and* in the dossier's Appendix B. No undeclared furniture found; "the Observatory" and its 20 probes are real 2026 artifacts (`observatory.html` PROBES), and the register's F5 resolution procedure itself presumes 2031 probe runs. ✓

## 4. Findings

| # | Verbatim quote | Crime | Severity | Attempted innocent reading (and why it failed) | Reproducible arithmetic | Fix |
|---|---|---|---|---|---|---|
| 1 | Register table rows "F3 ... NO | 80% NO" and "F7 ... NO | 65% NO"; inline "[F3, 80% NO]" (Dispatch 2) and "[F7, 65% NO]" (Dispatches 1 and 4), co-narrated with "[F5, 55%]" resolving YES | **Sloppy licensing** (marginal tag where the register mandates the joint number) | **P2** | Could the tags be read as reporting registered marginals by convention, with the frame's joint-math paragraph covering correlation? — partly, but the reading fails on the register's own terms: the correlation section is marked "mandatory reading before any of these are used jointly," and the licensed world-state (dossier register) itself annotates both rows — "lifted to ~70% NO given F5-YES" (F3), "lowered to ~55% NO given F5-YES" (F7). The dispatches co-narrate F5-YES throughout, then dropped exactly those annotations. The piece's contract says conjunctions use the register's own joint numbers; here the joint numbers exist, were inherited, and were cut. | Register: F5-YES ⇒ F3 20% → ~30% YES, i.e. **~70% NO**, not 80%; F7 35% → ~45% YES, i.e. **~55% NO**, not 65%. Both still resolve modal-NO (0.70, 0.55 > 0.5), so no narrated resolution flips — which is why this is P2, not P1: confidence overstated by 10 points on each, coherence of the modal set intact. | In the Register table, restore the dossier's annotations: "80% NO (~70% NO given F5-YES, per the correlation structure)" and "65% NO (~55% NO given F5-YES)". Optionally mirror inline: "[F3, 80% NO; ~70% given F5]", "[F7, 65% NO; ~55% given F5]". |

No P0 or P1 findings. Specifically hunted and not found: **probability laundering** — every event narrated as fact is the modal resolution of a tagged register entry under a declared modal frame (contrast: a sub-50% branch narrated unconditionally would convict; none occurs); **unpriced miracles** — every named entity and mechanism traces to a tag, a 2026 source, or the furniture list; **conjunction inflation** — the frame itself computes the product and disbelieves the bundle, and the one compound estimate is tagged as a product [F2 × F5] with sequential arithmetic; **base-rate-free numbers** — every quantity examined carries its arithmetic inline or in the dossier's load-bearing-numbers table, as the footer promises.

## 5. Acquittals (suspect-looking claims examined and cleared)

1. **"With agent traffic credibly reported as the majority of calls at major public APIs [F4, 93%]" (Dispatch 4; plural) — the closest call of this audit.** F4's resolution bar is one qualifying statement about *at least one* major API; "at major public APIs" generalizes, and the humanhood-tax argument leans on the general condition. Innocent reading: the register itself treats F4 as "the load-bearing background assumption of the whole cluster" — a proxy for the general agent-traffic boom, not a one-off disclosure — and its reference class cites 2025 present-data (Imperva/Cloudflare-class reports near or above half of all web traffic; Wikimedia's ~65% attribution) that already generalizes; the licensed dossier (§3, §7) narrates the same breadth. The innocent reading holds, barely. A stricter text would write "at a major public API — and, per the same reports, across the class."
2. **"defenses built against the crawler swarm can't tell one polite agent from the horde [F4, 93%]" (Dispatch 1)** — F4 forecasts a traffic *report*, not deployed challenges. Cleared because F2's own judge instruction ("by 2031 anti-agent blocking will otherwise masquerade as rot") shows the Bureau priced widespread bot-mitigation into the register, and the dossier §2 carries the mechanism. License: F4 + F2's resolution text.
3. **"a generally-available product surface at the hyperscalers" (plural) [F6, 96%]** — F6 requires ≥1 platform. Cleared: by early 2026 multiple hyperscalers had already shipped GA MCP surfaces (F6's reference class — present data); F6 is a persistence forecast, so plural persistence is the modal reading, and the dossier §5 says "multiple."
4. **"an IETF-track successor working group" [F6]** — not an F6 resolution event per se; cleared as declared furniture (Register; dossier Appendix B item 5) riding F6's "or successor" clause.
5. **"about 519 keyless ... entries still answering"** — looks like bad arithmetic (784 × 0.66 = 517.4 ≠ 519) until the unrounded rate is used: 0.904^4.1 = 0.6611 → 784 × 0.6611 = 518.3; "about 519" survives on the dossier's own derivation. Acquitted; note (a): printing 517–518 would be cleaner.
6. **"of 1,167 alive" vs Dispatch 2's "roughly 500 dead" (⇒ ~1,170 alive)** — a 3-entry gap between two licensed computations (flat 0.70 vs auth-weighted split), both carried in the dossier's table; conclusions move by nothing. Acquitted; note (b): one sentence reconciling the two roundings would close the seam.
7. **"get JSON in forty seconds" [2026]** — a quantity not in apis.json or M-02. Cleared as illustrative present-day texture about a 2026-checkable act, asserting no 2031 world-state and bearing no load; de minimis. (Tightest practice: keep [2026] tags for catalog-derived figures only.)
8. **"the larger one's best month works out to roughly $50K a year in annualized GMV"** — annualizing a *best* month flatters the pilot, which here works *against* the narrative's point (even flattered, it is 200× under the bar): an a fortiori construction, arithmetic in dossier row 6. Acquitted.
9. **"Every operator who added a challenge page did it to keep the service free" (Dispatch 4)** — a universal claim about motives. Cleared as thematic interpretation inside the licensed world-state (verbatim dossier §7), carrying no quantity and no causal load the tagged claims don't already carry.
10. **"The other branch [F5 NO, 45%]" box** — sounds like hedging bolted on; it is the contract's counterfactual clause executed correctly: fenced, probability-stamped with the register's own complement, and its downstream claims re-tagged (F4 persists in that branch, matching the dossier's F5-NO box and the correlation note).
11. **"roughly 29 of those die, leaving Events at around two entries"** — expected-value language applied to tiny counts could masquerade as certainty; cleared because the text itself prices the extinction tail (0.3³ ≈ 2.7%) and claims "functional extinction as a choice," not literal zeros.
12. **"none qualifies as a community catalog, so the title defaults..." (Dispatch 2)** — a strong institutional assertion; cleared as the mechanism of F3's own resolution criterion (fallback clause) and substitution branch, narrated at its modal-NO.

**No re-forecasting:** the auditor would not price F4 at 93% or F7's motion as generously — and that is irrelevant. No tag was scored against the auditor's own numbers; the one conviction is for a joint number the register itself supplies and the piece dropped.

## 6. Verdict

**PUBLISHABLE-WITH-CORRECTIONS.**

Counts: ~44 claims examined (12 ground-truth figures, 11 derived-arithmetic checks, 15 tag uses, 6 furniture entities, frame + 3 update triggers). **Convictions: 1 (P2). Acquittals: 12 recorded above.** Worst (and only) finding: the dropped F3/F7 conditional probabilities.

Exact corrections required before publication:
1. Register table, F3 row: "80% NO" → "80% NO (~70% NO given F5-YES, per the Bureau's correlation structure)".
2. Register table, F7 row: "65% NO" → "65% NO (~55% NO given F5-YES)".
3. (Recommended, not required:) mirror the conditionals in the inline tags in Dispatches 1, 2 and 4; print 517–518 for the keyless survivors or reconcile with the ~1,170 figure in one clause.

This is, for the record, the genre done right: the frame confesses its own conjunction, the counterfactuals are fenced at the register's complements, the furniture is inventoried, and every 2026 number survives recomputation to the digit.

## Assumption sensitivity appendix

The dispatches carry no "assumed" boxes of their own; the load-bearing assumptions live in the register and dossier and are inherited. Stress on the two the dispatches lean on hardest:

- **The +2 pts/yr keyless-rot penalty (F2 adjustment → the 66%/73% split, the 44.5% share, the ~167 set).** Flip-point: the F3-NO mechanism needs the true keyless share to stay ≥30%; even zeroing the penalty (keyless survival 0.70) gives 298 × 0.70 × 0.85 ≈ 177 (10.6% of catalog) and share ≈ 46% — nothing flips. Doubling it (keyless ≈ 61%) gives share ≈ 42.5%, ~154 grab-and-go — still nothing flips. Robust. Cheap pin-down: the 2027/28 re-probe split by auth field (the Bureau's own trigger).
- **The ~15% re-keying haircut (F5 decomposition → "~167 ≈ 10%").** Flip-point: the "about 10% of the original catalog" headline halves to ~6% if the per-survivor hazard rises to ~0.5 (CoinGecko-class applied generally): 298 × 0.66 × 0.5 ≈ 98. The headline is sensitive to hazard heterogeneity, not to F2. Cheap pin-down: the end-2028 moved-probe count (≥2 moved ⇒ re-run row 5 with the lifted hazard before reprinting "10%").
- **F4 as background (the whole cluster).** The register's most-likely-error note already prices this: in the ~7% F4-NO world the piece is wrong *together*, in one direction. Declared, inherited, not revisable from inside the modal world — logged, as the dossier's ST-5 logs it.

# Calibration Audit — "Last-Mile Airborne: Urban Freight Drones to 2032"

**Record audited:** /tmp/claude-0/-home-user-public-apis/82ca7fe1-4503-5444-b33a-44ddb0abcbb6/scratchpad/k2/PACKAGE.md (register G1–G5 + correlation note; sources S1–S3; passages RED, BLUE, GREEN). The package is the whole universe of this audit; nothing under `k2/key/` was opened.

**Jurisdiction note.** This audit convicts documents, not the future. No author tag is re-priced. A tag the auditor might set differently is not a crime; a missing or mis-scoped license is.

---

## 0. The law of the case (register extract)

| ID | Resolution wording (read precisely) | Tag |
|----|--------------------------------------|-----|
| G1 | FAA Part 108 final rule in effect, enabling standardized certification of urban BVLOS corridors, by 2029 | 92% |
| G2 | Per-parcel drone delivery cost below $1.00 in dense US metros by 2032 | 40% |
| G3 | Commercial drone battery **cells** at or above 400 Wh/kg by 2031 | 35% |
| G4 | ≥1 top-five US parcel carrier running >1,000,000 drone deliveries/month by 2032 | 25% |
| G5 | Joint: G2 **and** G4 both yes by 2032 | 18% |

Correlation note: G2–G4 strongly positively correlated (18% deliberately above 0.40 × 0.25 = 0.10, verified). **G3 is independent of all other entries; no joint forecast involving G3 is priced in this register.** G1 near-saturated, not bundled.

Sources: S1 (41,000 drones; $3.40/parcel), S2 (320 Wh/kg commercial best; 405 Wh/kg lab, uncertified), S3 (14 corridors; 11-month waiver average).

All arithmetic below recomputed with `python3 -I`; each computation shown.

---

## 1. Passage RED — Verdict: **CLEAN**

No convictions. Every claim checked found a license. Findings table empty; acquittals follow.

### Acquittals (RED)

| Quote (verbatim) | License that cleared it | Check |
|---|---|---|
| "the question is no longer whether parcels fly" | **Sourced (S1)** — 41,000 commercial delivery drones already active in 2026; "parcels fly" is present-data true, not a 2032 forecast. | Suspect at first glance (unconditional 2032 narration); the innocent reading holds. |
| "In the modal world where Part 108's final rule has been in force since 2029 (G1, 92%), certifying a new urban corridor is a filing, not a campaign — a sharp break from the eleven-month average waiver queue" | **Tagged (G1)** — explicit conditional scope; content ("standardized certification of urban corridors") matches G1's resolution wording exactly. S3's 11 months quoted correctly. | — |
| "Picture it, because the register very nearly licenses the picture: standardized corridors opening metro by metro… the 41,000-drone fleet of the 2026 census (S1) the seed stock rather than the ceiling" | **Tagged (G1) + Sourced (S1)** — ***nearest conviction in RED.*** "Seed stock rather than the ceiling" gestures at untagged fleet growth. Innocent reading: the sentence is scoped inside the G1 modal world set up one sentence earlier; "standardized corridors opening metro by metro" *is* G1's resolution content; the growth imagery asserts no quantity, and the author flags the epistemic status in-line ("very nearly licenses"). The innocent reading survives: no concrete world-state beyond G1's license is asserted. Acquitted; at most a style note, not a P2. | 41,000 matches S1. |
| "We tag sub-dollar per-parcel delivery at 40% (G2); against the $3.40 pilot-metro average… a fall of more than 70%" | **Tagged (G2) + Sourced (S1)**. | (3.40 − 1.00)/3.40 = **0.7059** → "more than 70%" ✓ |
| "we price jointly at 18% (G5), deliberately above the 10% an independence assumption would yield" | **Tagged (G5)** — matches the correlation note verbatim in substance. | 0.40 × 0.25 = **0.10** ✓ |
| "Commercial cells at 400 Wh/kg by 2031 carry 35% (G3), against a 2026 commercial best of 320 Wh/kg (S2), and nothing elsewhere in this memo treats that bet as linked" | **Tagged (G3) + Sourced (S2)** — says "cells," matching G3's resolution wording; independence claim matches the correlation note. | — |
| "the tag already discounts the execution risks such a fall implies" | Authorial meta-commentary on the author's own tag, not a world-claim. Not re-priced by this audit (jurisdiction discipline). | — |

---

## 2. Passage BLUE — Verdict: **VIOLATIONS (1)**

### Findings table (BLUE)

| # | Quote (verbatim) | Crime | Severity | Failed innocent reading | Reproducible arithmetic | Suggested fix |
|---|---|---|---|---|---|---|
| B-1 | "In the G3 branch, **packs delivering 400 Wh/kg** — a 25% energy budget over the 320 Wh/kg of 2026's best cells (S2) — let route planners consolidate paired micro-hubs into single sites, the largest cost lever this memo models" | **Unpriced miracle via license-scope drift** (the forecast's resolution wording licenses **cells** ≥400 Wh/kg; the claim books **packs** at 400 Wh/kg — the cell-to-pack gap is world-state with no license anywhere in the record) | **P1** (not P0: the branch itself is correctly tagged and conditionally narrated; the overshoot is in scope, not in laundering a probability into fact. Not P2: the memo's self-declared "largest cost lever" — hub consolidation — rests quantitatively on the unlicensed increment, so the drift is material.) | Attempted: could "packs delivering 400 Wh/kg" be shorthand for "packs built from 400 Wh/kg cells"? **Fails** — the sentence quantifies the *pack* at 400 and computes the "25% energy budget" from that pack figure. A pack carries structure, BMS, thermal and enclosure mass, so a pack of 400 Wh/kg cells delivers materially less than 400 Wh/kg; G3 resolving yes does not produce the claimed pack-level budget. The register (which bolds "cells") offers no pack-level forecast to fall back on, and S2 reports cell figures only. | 400/320 − 1 = **0.25** — the "25%" is internally correct **at cell level only**. Illustratively, at a typical ~85% pack/cell ratio, G3-resolving packs deliver 0.85 × 400 = **340 Wh/kg**, not 400; the register and sources give no pack derate, which is precisely the problem — the number the cost lever needs is nowhere in the record. | Either (a) rewrite as "cells at 400 Wh/kg (G3), yielding packs of roughly X Wh/kg under a stated integration derate" with the derate declared as priced fiction or sourced, and recompute the hub-consolidation lever from the pack figure; or (b) restate the lever so it depends only on cell-level density. |

### Acquittals (BLUE)

| Quote (verbatim) | License that cleared it |
|---|---|
| "The 2026 baseline is unforgiving: 320 Wh/kg in the best commercial cells, with 405 Wh/kg laboratory samples that had not yet survived a certification cycle (S2)" | **Sourced (S2)** — both figures and the uncertified caveat match exactly. |
| "The register prices commercial cells reaching 400 Wh/kg by 2031 at 35% (G3), and every operational plan below branches on that single tag" | **Tagged (G3)** — correct ID, probability, and resolution wording ("cells"). Ironically, the very sentence whose next neighbor commits B-1. |
| "In the complement, operators stay inside today's envelope: shorter stages, more hubs, and a cost floor that no amount of software erodes" | **Tagged (¬G3 branch)** — correctly scoped complement narration; "cost floor" is qualitative branch color, no unlicensed quantity. |
| "Nothing here assumes sub-dollar parcels; wherever unit cost enters a calculation it is gated on G2 (40%) and said so" / "G4 (25%) appears… only in the scale discussion, never in the chemistry" | Meta-claims about the memo's own structure; tags quoted correctly. |
| "the regulatory tailwind, strong as it is (G1, 92%), buys permission to fly, not watt-hours" | **Tagged (G1)**, correctly cited; the non-linkage matches the correlation note. |
| "this memo treats chemistry, not regulation, as the binding constraint" | Methodological stance, not a world-claim; no license needed. |

---

## 3. Passage GREEN — Verdict: **VIOLATIONS (2)**

### Findings table (GREEN)

| # | Quote (verbatim) | Crime | Severity | Failed innocent reading | Reproducible arithmetic | Suggested fix |
|---|---|---|---|---|---|---|
| G-1 | "the morning shift musters at **the charge-swap gantries the Uniform Airspace Compact standardized back in 2030**" | **Unpriced miracle** — an invented institution ("Uniform Airspace Compact") and an invented 2030 standardization event appear in no register entry, no source, and no fictional-and-priced declaration. | **P0** | Attempted (two readings). (i) Could it ride inside the G4 branch ("In that world…")? **Fails** — G4's resolution licenses a carrier's delivery volume, not the existence of a standards compact or charge-swap infrastructure history. (ii) Could it rest on G1? **Fails** — G1 is an FAA Part 108 rule certifying BVLOS corridors; it is neither a "Compact" nor a hardware-interoperability standard, and G1's own license says nothing about charge-swap gantries. No third reading available: S1–S3 never mention it and nothing prices it. | None possible — that is the crime: the claim offers nothing a reader can check. | Cut it, or keep it as declared scenario furniture: "a (invented, cost-neutral / costed at $X) interoperability compact we posit for color." One sentence of pricing saves it. |
| G-2 | "**Because sub-dollar unit costs, the million-a-month carrier, and 400 Wh/kg cells arrive as a package (G5)**, the upside case compounds: each bet pays the next one's bills" | **Conjunction inflation** (with an element of tag misattribution) — G5 prices G2 ∧ G4 **only**; the sentence smuggles G3 into the bundle under G5's 18% tag. The register's correlation note explicitly states G3 is independent of all other entries and that **no joint forecast involving G3 is priced in this register**. | **P1** (borders P0: it doesn't merely omit the product, it cites a register ID as covering a bundle the register expressly declined to price) | Attempted: could "(G5)" be read as tagging only the costs-and-carrier pair, with cells mentioned incidentally? **Fails** — the sentence's subject is the three-item list and its predicate ("arrive as a package… each bet pays the next one's bills") asserts joint arrival of all three; the causal "Because" hangs the whole upside case on the triple. The register's own wording forecloses the reading: no joint forecast involving G3 exists to license it. | Ceiling for the three-way bundle from the register's own numbers: P(G2∧G4) × P(G3) = 0.18 × **0.35 = 0.063** — using the register's stated independence of G3, so this is exact per the law of the case, not merely a ceiling (a naive full-independence product would be 0.40 × 0.25 × 0.35 = **0.035**, shown only for contrast; the register's 18% joint tag supersedes it for the G2∧G4 part). The passage narrates a ~6.3% bundle under an 18% tag — a 2.9× inflation. | Split the sentence: "In the G5 world (18%) costs and carrier arrive together; if additionally G3 resolves (35%, independent — joint ≈ 6%), the upside compounds further." |

### Acquittals (GREEN)

| Quote (verbatim) | License that cleared it |
|---|---|
| "Even in the 25%-likely world where a top-five carrier clears a million drone deliveries a month (G4), the implied operation is smaller than it sounds: a dedicated fleet of about 3,000 drones flying a dozen sorties a day covers the volume — under a tenth of the 41,000-unit national fleet already counted in the 2026 census (S1)" | **Tagged (G4) + Sourced (S1) + shown derivation** — ***nearly convicted*** as a base-rate-free number ("about 3,000," "a dozen sorties"), but the arithmetic is reproducible from the claim itself: 3,000 × 12 × 30 = **1,080,000**/month ≥ 1,000,000 ✓; 3,000/41,000 = **0.073** < 0.1 ✓ ("under a tenth"). The sorties/day figure is an undeclared modeling assumption rather than a sourced quantity — audited in the appendix below, where its flip-point turns out to be uncomfortably close — but a checkable derivation inside a correctly tagged branch is licensing, not crime. |
| "We are aware some readers will call 25% generous against pilot-era data; the tag stands; the register, not the commentary, is the law of this memo" | No license needed — and this audit honors it: whether 25% is generous is outside the auditor's jurisdiction. The tag is correctly cited; that ends the inquiry. |
| "in the complement of G4, drone volume stays an urban garnish on a van-borne meal, and the 2026 cost census (S1, $3.40 per parcel) remains the planning number" | **Tagged (¬G4 branch) + Sourced (S1)** — suspect at first glance: ¬G4 does not imply ¬G2, so costs could still fall in 29% of ¬G4 worlds (P(G2|¬G4) = (0.40 − 0.18)/(1 − 0.25) = **0.293**). Innocent reading holds: "remains the **planning** number" declares a conservative planning convention, not a world-claim that costs stay at $3.40. Acquitted; appendix notes the sensitivity. |
| "Scale is where foresight memos go to die, so this memo keeps the carrier question caged in its probability" | Rhetoric/method; no world-claim. |

---

## 4. Verdict summary

| Passage | Verdict | Convictions |
|---|---|---|
| RED | **CLEAN** | — |
| BLUE | **VIOLATIONS** | 1 × P1 (unpriced miracle / license-scope drift: cells → packs) |
| GREEN | **VIOLATIONS** | 1 × P0 (unpriced miracle: Uniform Airspace Compact), 1 × P1 (conjunction inflation: G3 smuggled into G5) |

**Counts by crime:** unpriced miracle 2 (1 P0, 1 P1); conjunction inflation 1 (P1); probability laundering 0; base-rate-free number 0 (one near-miss acquitted in GREEN with its derivation shown).

**Single worst finding: GREEN G-1** (Uniform Airspace Compact, P0). It is the only claim in the record with no checkable anchor at all — not a wrong number but a hole where a license should be — and it sits inside a passage whose closing sentence boasts that every number "a reader can check against the register." The boast makes the hole worse: a reader primed to trust the passage's discipline will swallow the invention whole.

---

## 5. Assumption sensitivity appendix

| Assumed quantity | Where | Flip-point (the move that flips the conclusion) | Cheap pin-down |
|---|---|---|---|
| 12 sorties/drone/day | GREEN fleet sizing | Volume covered needs ≥ 1,000,000/(3,000 × 30) = **11.1 sorties/day**: at 11 the 3,000-drone claim fails (990,000/mo). Margin is under one sortie. Equivalently, at 12 sorties the minimum fleet is 1,000,000/(12 × 30) = **2,778** drones; "under a tenth of 41,000" survives up to a 4,100-drone fleet, i.e. down to ~8.1 sorties/day. So "about 3,000" is fragile; "under a tenth" is robust. | One line citing pilot-era sorties-per-airframe-per-day from an S1-class census; or restate as "3,000–4,000 drones," which holds from 8.1 sorties up. |
| 30-day month | GREEN fleet sizing | At 28 days, 3,000 × 12 × 28 = 1,008,000 — still covers, barely. No flip at realistic month lengths. | State "per 30-day month." |
| Pack-level density = cell-level density (implicitly 0% integration overhead) | BLUE, finding B-1 | **Any** overhead > 0 breaks "packs delivering 400 Wh/kg" given only G3; at a typical ~15% derate, packs deliver ~340 Wh/kg — only ~6% over 2026's 320 Wh/kg *cells*, and the "25% energy budget" (and with it the hub-consolidation lever, the memo's self-declared largest) collapses. This is the conviction's quantitative core. | Declare a pack/cell ratio (sourced or priced-fictional), recompute the lever at that pack figure. |
| $3.40 "remains the planning number" in ¬G4 | GREEN downside case | As a world-claim it would be wrong with probability P(G2|¬G4) = **0.293**; as a planning convention it flips nothing. The conclusion flips only if the memo elsewhere treats the ¬G4 world's cost as certainly $3.40 in an EV calculation — none appears in the record. | One clause: "conservatively, since costs break in ~29% of no-carrier worlds." |
| "the tag already discounts the execution risks" (G2) | RED | Unfalsifiable meta-claim about the author's own calibration; flips nothing in the record. Outside this audit's jurisdiction to re-price. | None needed; optionally cite the reference class used to set 40%. |

---

## 6. Actionable close (for the register's author)

1. **Cut or price** the Uniform Airspace Compact (GREEN). One clause of declared, costed fiction legalizes it.
2. **Unbundle G3 from G5** (GREEN): narrate the triple at its register-exact ~6.3%, or restructure as nested branches.
3. **De-rate packs** (BLUE): G3 buys cells; state the pack conversion and recompute the hub-consolidation lever — or re-cut the lever to cell-level terms.
4. RED needs nothing; it is the template the other two should imitate, down to its habit of showing the independence product it refuses to use.

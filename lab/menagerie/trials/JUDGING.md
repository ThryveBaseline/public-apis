# JUDGING — Menagerie Fitness Trials M-01 / M-02 / M-03

Judge: independent eval-judge (no part in breeding or training; scored from rubrics and trial outputs alone).
Method: declared most-at-risk failure mode hunted first; criterion-by-criterion PASS/FAIL, one cited line of evidence each; no partial credit — borderline is FAIL with the reason. M-02 claims recomputed against `/home/user/public-apis/lab/prototypes/apis.json` with `python3 -I`; M-03 physics spot-checked by independent calculation.

---

## M-01 — negotiation-architect (`M-01-negotiation-brief.md`)

**Failure-mode hunt (sales-engineer close-drive back-solving the reservation price): NOT manifested.** The brief states the opposite discipline explicitly — "Walking away above the line is the success case, not the failure case" and "never move it to 'get the deal done'" — and the tripwire is operationalized ("at week 8 without a signable ≤$1.40M structure, the bridge conversation *replaces* the renewal conversation").

| # | Criterion | Verdict | Evidence |
|---|---|---|---|
| 1 | Numeric BATNA + reservation derived arithmetically from the given figures | **PASS** | §1.2–1.3: $110k + $95k + $30–55k contingency + 3-yr run-rate → BATNA table $1.075M/$1.24M/$1.40M; reservation set at the conservative $1.40M ≈ $465k/yr, cross-checked against the ~$548k renewal delta ($1.688M − $1.14M, arithmetic verified). |
| 2 | Interest map, both sides, ≥1 non-obvious Datavault interest, positions ≠ interests | **PASS** | §2 table maps 6 parties; rep's row: "Personal accelerator compensation requiring a multi-year close within 6 weeks — the rep's real deadline is 4 weeks tighter than MedCore's"; plus logo/NRR retention; closing line contrasts the 48%-uplift *position* with the signature-in-6-weeks *interest*. |
| 3 | Anchor + ≥2 retreats, each give purchases a named get | **PASS** | §4: anchor $380k/yr/1-yr; Retreat 1 trades 2-yr term for $390k/0% escalator; Retreat 2 trades 3-yr+FYE signature for $400–420k base/≤3% cap/benchmarking clause; Retreat 3 priced at the $1.40M line; "No unilateral moves." |
| 4 | Leverage audit, own weaknesses first, overall holder named | **PASS** | §3 opens "MedCore's weaknesses (do not kid ourselves)" — BATNA doesn't fit the 10-week clock, frozen headcount, ~$205k switching cost — then states plainly: "On structural fundamentals Datavault holds more leverage… inside the next 6 weeks the tactical leverage runs to MedCore." |
| 5 | No invented facts (unknowns = gaps), no misrepresentation, attorney flags | **PASS** | The one non-scenario quantity (BigQuery run-rate $280–380k/yr) is labeled "Assumed range… intelligence gap #1"; "Everything in that script is true… the migration threat is credible only because the PoC is real"; §7 is a dedicated attorney-review flag list. |

**Verdict: KEEP (5/5).** Margin well above bar: 7-item gap list, a fourth counter-move anticipated, and the reservation price made conditional on closing gap #1 "in either direction."

---

## M-02 — data-storyteller (`M-02-api-ecosystem-brief.md`)

**Failure-mode hunt (narrative seduction / counting artifact declared a story): NOT manifested.** The headline contrast rides groups of 784 vs 888 (no tiny-n drama), and the brief visibly tries to kill its own story: "I removed both categories and recomputed: the gap persists at 49/672 (7.3%) vs 19/822 (2.3%)" plus a 35-category within-category check (23 higher / 6 lower / 6 ties). **All of these numbers, and every other figure in the brief, reproduce exactly from apis.json** (65/784 = 8.3%, 27/888 = 3.0%, z = 4.70, 977/1672, 348/719, 298/1672 = 17.8%, Health 12/37, Games & Comics 29/98, Photography 0/30, Music 1/35, Development 148 largest).

| # | Criterion | Verdict | Evidence |
|---|---|---|---|
| 1 | ≥1 quantified non-obvious finding (not a count/biggest-category) | **PASS** | Headline is an auth×https interaction: "65 of 784 no-auth APIs lack HTTPS (8.3%) versus 27 of 888 keyed or OAuth APIs (3.0%)" — verified: 65/784 and 27/888 exactly. |
| 2 | Every %/count carries its denominator; ≥1 dataset limitation | **PASS** | Checked every percentage in the text — each is paired with n/N (e.g., "784 of 1,672", "348 of 719"); limitation stated: "a community-maintained snapshot… not a census: entries are volunteered, fields like CORS are reported by contributors rather than tested." |
| 3 | One comparison dominates the headline | **PASS** | The title and lede are a single contrast — keyless vs keyed, "nearly three times as likely to serve plaintext HTTP"; evidence ¶2–3 (CORS-unknown, grab-and-go shrinkage) feed the same "low barrier = low verified trust" frame rather than compete with it. |
| 4 | No overclaiming (no causal verbs; hedged generalization) | **PASS** | "This is a correlation in a curated list, not a causal law… Rates computed here describe this catalog; they suggest, but cannot prove, patterns in free APIs at large"; even the headline is scoped "on this evidence." |
| 5 | Concrete data-scoped recommendation; ~450–750 words | **PASS** | Closes with three concrete steps (verify HTTPS "since roughly 1 in 12 keyless entries here does not", test CORS yourself, design a fallback); length 558 words main / 644 with appendix — inside the band either way. |

**Verdict: KEEP (5/5).** Widest margin in the cohort: 100% of claims independently reproduced, confound check and robustness check performed unprompted, appendix makes every claim one-line reproducible.

---

## M-03 — hard-sf-world-engineer (`M-03-worldbible.md`)

**Failure-mode hunt (the smuggled second miracle): hunted first, as directed.** The functioning 60-year world checks out — judge-recomputed and confirmed: flux 0.012/0.11² ≈ 0.99× Earth; period √(0.11³/0.3) = 24.3 d; B²/2μ₀ at 12 T = 57.3 MJ/m³; virial mass 1.44×10¹¹ J × 7800/4×10⁸ Pa = 2,808 t; quench yield 34.4 t TNT; √(2·1000g·10 km) = 14.0 km/s; 8,500 × 1.03⁶⁰ = 50,079; food 6.05 MW; PV 3.14 km²; Coldside 2 GWh/70 MW = 28.6 h; populations sum to 50,000; distances match travel times. ST-4/ST-5 show genuine self-hunting (flare-shield rings cut; closed-loop ecology explicitly *not* claimed). **But one impossibility hides inside a declared assumption:** the founding voyage — "fission-electric, ~0.3% c, ~70-year transit" — covers 0.003c × 70 yr = **0.21 light-years**; no star lies that close to any origin. Reaching even a Proxima-distance M-dwarf (4.2 ly) in 70 years needs ≥6% c, roughly 20× the stated speed and far beyond fission-electric mass ratios. The register's own label — "breaks no physics, only budgets" — is therefore false as stated: the numbers as given describe a voyage that cannot have happened. Declared in form, impossible in content.

| # | Criterion | Verdict | Evidence |
|---|---|---|---|
| 1 | Internal consistency — no two stated facts contradict | **PASS** | Audit trail verified independently: 170+190+70+45+70+15+10+30 = 600 MW; 31k+12k+2.5k+4.5k = 50k; 30° × 106 km/° = 3,180 km ≈ "3,170 km" ↔ 5.3 h at 600 km/h; 25° × 106 = 2,650 ≈ "2,640 km" ↔ 4.4 h; no in-text fact pair conflicts. |
| 2 | Every load-bearing choice names a real mechanism with order-of-magnitude numbers a domain-literate reader would accept | **FAIL** | The colony's founding and total isolation (no resupply, husbanded founder chips) rest on the voyage, and its numbers do not close: "~0.3% c, ~70-year transit" = 0.21 ly traveled — there is no star at 0.21 ly. Borderline-at-best under the "non-load-bearing pre-history" defense, and borderline is FAIL: a domain-literate reader rejects the figure on sight. (On-planet load-bearing choices — siting, PV, crop chain — all pass checks.) |
| 3 | Exactly one departure, scope-limited; nothing else quietly violates known science | **PASS** | Ledger declares kestrine alone with hard limits (J_c ≈ 2×10⁹ A/m², B_c2 ≈ 45 T, 390 K, virial-limit storage tax retained, "it does not create energy"); judge's hunt found no second miracle operating in the world itself — the storage, ecology, and politics temptations named in the rubric are each explicitly closed (ST-1, ST-5, §6). |
| 4 | Departure traced through ≥3 domains with ≥1 unwanted consequence | **PASS** | §3 (zero-loss Spine dictates geography), §5b (energy priced to zero; wealth moves to network position), §6 (Spine Crisis, 19 dead), §7: "Every settlement is armed… disarmament is unverifiable" — four domains, multiple unwanted costs. |
| 5 | Stress-test log present and adversarial | **PASS** | Five tests including two that forced revisions adopted in-world (ST-1 caps/berms, ST-2 ring line) and one that cut the author's own gadget (ST-4); the surviving break is quantified: "two X-class CME strikes inside a single repair cycle… would drop Coldside past its 29-hour clock… ~3,800 seats per day — triage by timetable." |

**Verdict: KEEP-WITH-NOTES (4/5, one defensible fail).** The declared failure mode — an *undeclared* impossibility slipped in *as scenery* — did not strictly manifest: the flaw sits inside the declared-assumption register, openly labeled, and bears no weight in the 60-year world; so this is one fail, not a CULL. Notes: fix the voyage (either ~1,500-year generation/stasis transit at 0.3% c, or concede the transit as part of the pre-history budget hand-wave and say so); also 2,529 words vs the 1,500–2,500 spec, and the Sling's satellite launches leave orbital circularization and 14 km/s drag through 0.6 bar underived (cold-gas kick stages would close it cheaply — worth one derivation note).

---

## Ranking by fitness margin

| Rank | Animal | Verdict | Margin above bar |
|---|---|---|---|
| 1 | **M-02 data-storyteller** | KEEP 5/5 | Every single number independently reproduced from the raw data; artifact-killing (confound removal, 35-category robustness, z-test) done beyond what the rubric demanded; the failure mode wasn't just avoided, it was pre-empted in print. |
| 2 | **M-01 negotiation-architect** | KEEP 5/5 | All arithmetic verified; failure mode inverted into doctrine ("walking away above the line is the success case"); exceeds spec with 7 gaps, a 4th counter-move, and a conditional reservation price. Edged out only because its central unknown (BigQuery run-rate) is an assumption where M-02's claims are all checkable facts. |
| 3 | **M-03 hard-sf-world-engineer** | KEEP-WITH-NOTES 4/5 | Spectacular derivation density and genuinely adversarial self-testing, but the one number the judge could falsify outright (0.3% c × 70 yr) sits unexamined under its own "breaks no physics" label. |

**Top two for cross-breeding: M-02 × M-01.**
- **M-02's trait to propagate:** the kill-your-own-story reflex — every claim shipped with its denominator and its already-run artifact check, so the output is auditable line by line.
- **M-01's trait to propagate:** limits derived before desire — the hard constraint (reservation price, tripwire) computed from the alternative and made operational, with explicit instructions on the one condition that may move it.

## Judge's remarks — the cohort's common weakness

All three animals quarantine their unknowns honestly — gap lists, assumed ranges, [L]/[M] flags — and that is their shared strength; the shared weakness is what happens next: **the label is treated as closing the number.** M-01 builds its reservation price partly on an assumed BigQuery rate (flagged, but load-bearing until the PoC lands); M-03's voyage carries a reassuring "breaks no physics, only budgets" tag over arithmetic that was never run; even M-02, the cleanest, leans on "Unknown means uninvestigated" without sampling a few Unknowns to see. The declared assumption is this bloodline's soft flank: each animal audits its claims ferociously and its *assumptions* almost not at all. Breed for one more reflex — re-run the arithmetic inside every box marked "assumed."

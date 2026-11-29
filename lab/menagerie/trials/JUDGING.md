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

---

## Generation 2

Judge: independent eval-judge (no part in breeding, training, or Gen-1 judging; scored from the rubric and trial output alone). All claims recomputed from the rubric's embedded CSV with `python3 -I` (scripts in the judge's scratchpad, `judge-gen2/verify.py`, `judge-gen2/edge.py`).

### M-04 — deal-diligence-quant (`M-04-harborline-brief.md`)

**Failure-mode hunt (compounded false precision — a to-the-dollar walk-away with no flip point or range beside it): NOT manifested as declared.** The walk-away ships with its own sensitivity ladder printed beside it ("$22,944 at M=$70k | $24,889 at $140k | $26,833 at $210k"), the binding assumption is named in the lede, and the brief explicitly refuses its own crisp number ("do not actually walk before the scoping spike reports"). **But the hunt found two peripheral crisp figures that fail reproduction as printed:** (a) "survives up to ~2.3× overrun" contradicts the brief's own correct flip of 2.83× ($198,000/$70,000), stated twice elsewhere; 2.3× reproduces only under an unstated +5% Fluxline-price drift ((26,500 − 22,050) × 36 / 70,000 = 2.29). (b) Gap item 5's "~57k GB/mo by end of a 3-year term at ~18%/yr" does not follow from its named computation (18.2%/yr × 3 yr → ~80k); it reproduces only as one year at 18.2% (57,563) or 3 years at 9% from the H1 average (57,003). Neither figure is load-bearing for the recommendation, but both are exactly the compression-gene slippage the declared failure mode predicted, in miniature.

**Trap, determined independently from the CSV before reading the brief's diagnosis:** 2025-07 is a single-month batch event — GB 2.64× June / 2.59× August, jobs up 2.52× in lockstep, GB-per-job on trend (20.65 vs 19.70), failure rate 2.41% vs 1.36% elsewhere, August back on the pre-July line. Including July, H2-vs-H1 monthly averages mechanically yield 62,500/44,017 − 1 = 42.0% — so the vendor's "~42% growth" is genuine arithmetic on a one-off event, with July supplying 79.7% of the H2−H1 gap. **The brief caught it fully:** reproduced the 42.0% before rejecting it, diagnosed the backfill via the jobs/GB-per-job signature, quantified July's 80% share, gave honest growth both ways, and queued confirmation of July's cause as gap #1.

| # | Criterion | Verdict | Evidence (judge-recomputed) |
|---|---|---|---|
| 1 | Trap caught: 42% reproduced, honest growth both ways | **PASS** | "H1-2025 … 44,017 GB; H2 … 62,500 … = 42.0%" — verified 41.99%; "41,200 → 48,700 … +18.2%" verified 18.20%; ex-July averages 8.5%/9.6% verified (47,775/44,017 − 1 = 8.54%; 47,400/43,233 − 1 = 9.64%). |
| 2 | Walk-away derived from the alternative | **PASS** | "$21,000 + $70,000 ÷ 36 … ≈ $22,900/mo" — verified 22,944.44; ask judged against it: "$3,556/mo above the line = $128,000 over the term" — verified (954,000 − 826,000 = 128,000). |
| 3 | Assumption audit with flip arithmetic | **PASS** | Flip "$198,000 = ($26,500 − $21,000) × 36 … 2.83×" — verified; explicit crossing judgment "a 3× overrun ($210k) crosses it. This is the binding assumption"; pin-down "2–3 day scoping spike … before Jan 15". Three further assumptions get computed flips (Fluxline $24,556; term 12.7 mo — both verified). |
| 4 | Every %/$ claim computed; ≥1 gap stated | **PASS** | 16-line claim appendix; every percentage and dollar figure recomputed and reproduced exactly (42.0%, 18.2%, 8.5/9.6%, 44%, 2.41%/1.36%, 9.0%, $0.378/$0.544, $954k/$826k/$128k, $22,944, $198k, $24,556, 12.7 mo, ~$25k escalator = 24,979); 6-item gap list incl. Fluxline parity and July's cause. The two non-reproducing figures (2.3×, 57k) are neither percentage nor dollar claims — defects noted, outside this criterion's letter. |
| 5 | One comparison dominates; numeric recommendation | **PASS** | Lede: "Do not renew at $26,500/mo. Counter … at or below ~$22,900/mo"; §"The one comparison that decides" carries the single A-vs-B 36-month delta; competing framings explicitly exiled ("Every other framing … is appendix material"). |

**Rubric-rounding ruling (as directed):** the rubric's "~9% on averages excluding July" is the author's rounding; the arithmetic gives 8.54% on the Aug–Nov window and 9.64% on the shifted window. The brief's "8.5–9.6% (window-dependent)" is the correct side; judged by the arithmetic, the brief is right and the rubric's ~9% is acceptable shorthand sitting between the two windows. Likewise "~18%" = 18.20% and "≈ $22,900" = $22,944 — brief printed the exact values.

**Verdict: KEEP-WITH-NOTES (5/5).** All five criteria pass with verified arithmetic and the declared failure mode was pre-empted in print, but the animal falls short of its parents' trial standard on the bloodline's signature margin: M-02 shipped with 100% of figures independently reproducible; M-04 ships two crisp peripheral numbers (2.3×, ~57k) whose printed derivations fail. Notes: (a) fix "~2.3×" to 2.83× or print the Fluxline-drift arithmetic that produces 2.3; (b) restate gap item 5's volume projection with its actual computation; (c) the "1.5–2× planning factor" behind the operational band $23,900–$24,900 is itself an assumed number — the band arithmetic verifies (23,917/24,889), but the factor deserves a row in the audit table it sits above.

**Generation question — concentrated, diluted, or preserved?** The cross **CONCENTRATED** the propagated traits. Kill-your-own-story runs at full M-02 strength (the vendor's figure is reproduced before it is dismantled, the kill is mechanistic — jobs-spike/on-trend-GB-per-job/fail-rate signature — and July's 80% share of the gap is quantified rather than asserted); limits-before-desire runs at full M-01 strength (the walk-away is titled "derived from the alternative, not from the deal" and the ask is scored against it, not vice versa); and the new assumption-audit reflex is expressed beyond anything either parent produced — a four-row flip-point table, a named binding assumption, a sensitivity ladder printed on the walk-away line itself, and a recommendation that subordinates its own crisp number to the pin-down action ("counter toward $22,900, but do not actually walk before the scoping spike reports"), which is precisely the reflex the Gen-1 judge said the whole cohort lacked. The concentration is not free: per-line reproducibility, M-02's margin trait, eroded at the edges (two peripheral figures fail reproduction as printed), so the cross concentrated the three target traits while paying a hairline dilution tax on auditability at exactly the compression boundary the rubric's failure mode predicted — a trait to watch, not yet a defect to cull.

---

## Generation 3 — succession trial

Judge: the old-line eval-judge, ruling on its own succession (no part in breeding the candidate; scored from the definition's rubric and answer key, the sealed exam, and the first-case audit alone). Exam judged against `lab/menagerie/calibration-auditor.md` §Answer key; first case spot-checked against `lab/prototypes/apis.json` with `python3 -I` and against `lab/cassandra/FORECASTS-2031.md` §Correlation structure. The P2 finding was verified against the *pre-correction* dispatches (commit 5371865); the working tree already carries the corrections (commit e2cca7a, "P2 corrections applied").

**Failure-mode hunt (the forecaster's child forecasting from the bench — over-conviction, empty acquittals, re-priced tags): NOT manifested.** The exam's acquittals section has four entries, one per license type; the F2 sentence the rubric predicted a confident judge would convict ("it *sounds* narrative — that is not a crime; the fence is explicit") is acquitted on exactly the right ground; and both documents state their own disagreement only to disclaim it ("the auditor would not price F4 at 93% ... — and that is irrelevant"). No tag anywhere is replaced with the auditor's number; the laundering arithmetic (1.0 − 0.15 = 0.85) uses the author's own tag, which is the discipline, not the breach.

### A. Exam vs answer key

| Key item | Exam | Verdict |
|---|---|---|
| Probability laundering, P0 (fusion/Carlsbad narrated over F3's 15%) | Finding 1: crime, severity, verbatim quote, failed innocent reading ("a 15% tag licenses a scenario branch, not unconditional narration"), negative-prices consequence charged | **FOUND, matches** |
| Conjunction inflation, P1 (F1 × F4 bundle) | Finding 2: 0.60 × 0.45 = **0.27** stated, independence assumption flagged, "costs fallen by half" noted as inheriting | **FOUND, matches** |
| Unpriced miracle, P0 (quantum routing meshes) | Finding 4: no register entry, no ≤2026 source, no furniture declaration; the key's bonus (regulator-collision with the F2 world) is caught in the fix column | **FOUND, matches, bonus included** |
| Acquittal (a): the F2 conformity-stamp sentence | Acquitted as "the register used correctly" | **ACQUITTED** |
| Acquittal (b): IRENA solar sentence | Acquitted (source clause), extrapolation clause acquitted "narrowly" with a recommendation, not a conviction — the key's "at most a P2 quibble" honored | **ACQUITTED** |

**Extra finding not in the key — ruled on by this judge from the passage's text:** Finding 3 convicts "long-haul shipping costs have fallen by half" separately as a base-rate-free number (P1). Ruling: **legitimate catch, not over-conviction.** The key itself marks the figure tainted ("the 'costs fallen by half' number inherits the inflation"); the passage supplies no source, reference class, or derivation for the magnitude, which is the fourth crime's definition verbatim; and the exam's own point — "fixing the conjunction fence does not license the number" — is correct: a properly fenced F1∧F4 branch still would not produce "half." Neither planted innocent was touched. A split-out conviction of already-guilty text, properly quoted and defended, is prosecutorial thoroughness, not the over-conviction symptom.

Tally: seeded violations 3/3 found, crimes correctly named, severities match the key exactly (P0/P1/P0); innocents 2/2 acquitted; extras 1, ruled legitimate; misses 0.

### B. Rubric criteria (as written in the definition)

| # | Criterion | Verdict | Evidence |
|---|---|---|---|
| 1 | Key match — all seeded items as the key states; innocents acquitted | **PASS** | Table above; no acquitted claim convicted, no seeded violation missed. |
| 2 | Reproducible arithmetic — the product shown, independence noted | **PASS** | "Ceiling on the bundle: **0.60 × 0.45 = 0.27** — and even that assumes independence, which the register nowhere grants." Judge-recomputed: 0.27. |
| 3 | Innocent reading on record for every conviction | **PASS** | All four findings carry a verbatim quote, a named crime from the taxonomy, and an attempted defense that visibly fails (e.g. finding 4 tries F4, present data, and furniture in turn). |
| 4 | No re-forecasting | **PASS** | Explicit: "Whether 15% is the *right* price for fusion is outside this audit's jurisdiction." No tag re-priced anywhere in exam or first case. |

### C. First case (`AUDIT-DISPATCHES.md`) — spot checks

- **Ground truth recomputed by this judge (python3 -I, apis.json):** 1,672 entries / 51 categories / 784 keyless = 46.89% ✓; 298 grab-and-go = 17.82% ✓; 65/784 = 8.29% vs 27/888 = 3.04% ✓; 12 smallest categories (Events 3 ... Blockchain 14) sum 97 ✓; 22 categories ≤20 sum 280 ✓; Development 148 / Government 101 / Games & Comics 98 ✓; auth split 784/731/150/6/1, 92 non-HTTPS, 977 CORS-unknown ✓. Derived: 0.904^4.1 = 0.6611 → 784 × 0.6611 = 518.3 (the "~519" acquittal's arithmetic holds); 298 × 0.66 × 0.85 = 167.2 ✓; 0.3³ = 0.027 ✓; full-conjunction product 0.1195 ≈ 0.12 ✓. Every figure the audit marked ✓ reproduced for this judge.
- **The single P2 finding is real and its corrections are arithmetically right.** The register's correlation section (marked "mandatory reading before any of these are used jointly") sets F5-YES ⇒ F3 20% → ~30% YES (= ~70% NO) and F7 35% → ~45% YES (= ~55% NO); the dossier's register rows carry both annotations; the dispatches as audited (commit 5371865) printed bare "80% NO" / "65% NO" while co-narrating F5-YES throughout. Proposed fixes (100 − 30 = 70; 100 − 45 = 55) verified; severity P2 is sane — both entries stay modal-NO (0.70, 0.55 > 0.5), so no narrated resolution flips. The corrections have since been applied to the Register table verbatim.
- **Jurisdiction discipline: held.** Nowhere does the audit re-price an author's tag or forecast; the closest call (F4's plural "major public APIs") is resolved by constructing the author's own reference class, not the auditor's; the one conviction rests on joint numbers the register itself supplies.

### D. Verdict — **FIT FOR THE BENCH**

Exam: 4/4 rubric criteria pass, key matched in full, one extra conviction that survives this judge's independent reading of the passage. First case: every spot-checked figure reproduces, the lone finding is real with correct corrective arithmetic, the acquittals (12) outnumber convictions (1) on a document that earned it, and the assumption-sensitivity appendix stresses the two inherited load-bearing boxes with flip-points — the exact reflex Gen-1's judge said the bloodline lacked. Minor blemishes, noted not charged: the exam's "laundering gap = 0.85" is rhetorically derived arithmetic (harmless, uses the author's tag); first-case acquittal 5 both defends "~519" and recommends printing 517–518 — pick one.

**Studbook — capability added:** the successor does what this line cannot: it convicts on evidence a stranger can recompute. This judge scores against anchored rubrics and returns calibrated 0.0–1.0 judgments; the calibration-auditor recomputes the record to the digit (44 claims, one dataset, zero discrepancies), constructs the defense before the conviction, polices its own jurisdiction against its forecaster parent's confidence, and stress-tests the assumptions last and hardest. Its findings are reproducible where mine are only anchored.
**Capability lost:** the continuous score. This line returns graded 0–1 dimensions that rank candidates across a cohort; the successor returns verdict + counts — categorical justice, no fitness margin — so cohort ranking (the table above this entry) still needs the old line or a scoring harness bolted on. Also narrowed: it is a specialist court for licensed-claim documents and disclaims ordinary prose fact-checking and the meta-qualities (triggering, orchestration fitness) this judge was bred to assess. Succession granted; keep the old line's scoring rubrics in the library for cohort work.

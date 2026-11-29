# ANNO 2031 — World Dossier for the Free/Public API Commons

**Project Cassandra, stage 2 · World engineering office**
**Built:** 2026-11-29 · **Setting date:** 2031-01-01
**Method:** Every claim below is (a) derived from grounding data — `lab/prototypes/apis.json` (1,672 APIs: 784 no-auth / 731 apiKey / 150 OAuth), `lab/menagerie/trials/M-02-api-ecosystem-brief.md`, repo git history (2016-03-20 → 2026-08-14 upstream) — (b) a consequence of a registered forecast, tagged `[Fn, p%]`, or (c) declared furniture (Appendix B). Untagged causal claims are defects; report them.

This is the **modal world**: **F1 YES · F2 ~70% survival · F3 NO · F4 YES · F5 YES · F6 YES · F7 NO**, with the Bureau's correlation structure honored. Under its joint-shape rules, F5-YES lifts F3 to ~30% and F7 to ~45% — both still resolve NO, so the modal set is jointly coherent, not seven independent coin flips.

---

## Forecast Register

| World feature | Forecast | Modal resolution | Probability |
|---|---|---|---|
| Upstream `public-apis` records ≥1 commit in 2030 (a bare pulse, not a revival) | F1 | YES | 60% (band 45–75) |
| ~70% of the 1,672 snapshot URLs still resolve; ~500 dead | F2 | ~70% central | P(≥60% survive)=78% |
| Keyless share of the largest maintained catalog stays ≥30% (via the frozen-catalog fallback clause) | F3 | NO | 80% (lifted to ~70% NO given F5-YES) |
| An operator of a major public API credibly reports AI-agent traffic as the majority of calls | F4 | YES | 93% |
| ≥3 of the 20 Observatory probes now refuse keyless access | F5 | YES | 55% |
| Agent-native protocol (MCP or successor) is GA product surface at ≥1 top-10 platform | F6 | YES | 96% |
| Per-call machine payments at production scale (≥10M txns/mo or ≥$10M GMV) | F7 | NO — pilots exist, scale doesn't | 65% NO (lowered to ~55% NO given F5-YES) |

---

## 1. The Catalog: a lighthouse running on its battery

On 2031-01-01, `public-apis/public-apis` is not archived and not alive. Its last maintenance era ended with the 2026-08-14 cliff (git history); what followed matches its own 2022–2026 dormant era — strays, not curation. In 2030 the default branch received exactly one commit: a README banner from a returning former maintainer, warning that link data is frozen as of 2026 **[F1, 60%]**. One banner commit resolves F1 YES, exactly as the forecast's bar allows ("a single README security notice resolves YES").

The frozen list still shows 1,672 entries and a 46.9% keyless share (784/1,672, apis.json) — but the territory under the map has rotted: roughly **500 of the 1,672 documentation URLs are dead** (1,672 × 0.30 ≈ 502) **[F2, ~70% survival]**. Decay is not uniform. F2's adjustment table puts ~2 pts/yr of extra loss on the keyless half, which M-02 flagged as the least-maintained cohort (8.3% no-HTTPS vs 3.0% keyed). Solving the weighted split gives **keyless survival ≈ 66%, keyed ≈ 73%**: ~519 of 784 keyless and ~648 of 888 keyed entries alive **[F2]**; derivation in the numbers table.

So the dead catalog's composition barely moved: keyless is 519/1,167 ≈ **44.5%** of survivors, and the *listed* share is frozen at 46.9% because nobody re-audits fields. This is how F3 resolves NO even under real re-keying pressure **[F3, 80% NO]** — mechanism in §5.

## 2. A developer's first hour: 2026 vs 2031

**2026:** You open the README, pick a cat-facts URL, `curl` it, get JSON in forty seconds. Only 298/1,672 entries (17.8%) cleared all three grab-and-go bars (no auth, HTTPS, confirmed CORS — M-02), but the failure mode was mundane: dead link, missing CORS header.

**2031:** You don't open the README; your coding agent queries an agent-tool registry over an MCP-descendant protocol, a GA surface at every hyperscaler that matters **[F6, 96%]**. The hour is *faster* at the head, *slower* at the tail. Head: institutional survivors (national weather, Wikimedia-class, Open-Meteo-class) publish typed tool descriptors; the agent is calling them before you finish describing the feature. Tail: the hobby endpoint you remember from 2026 has a ~1-in-3 chance of being gone **[F2]**, and if alive it may answer your agent's first request with a bot-mitigation challenge, because defenses built against crawler load don't distinguish one polite agent from the swarm **[F4, 93%]** — F2's judge instructions anticipated exactly this: by 2031, anti-agent blocking masquerades as link rot. So a 2031 developer maintains a credential kit — keys, signed-agent credentials, challenge-solver quota — the way a 2026 developer maintained an `.env` file, and "keyless" has quietly come to mean "keyless for humans with a browser," a shrinking privilege (§7).

What didn't change: no meter is running. Your agent holds credentials, not a balance — machine payments stayed in pilot **[F7, 65% NO]** (§6).

## 3. Running a free endpoint when most callers are agents

F4 resolved YES early and loudly: by 2028, statements of the Wikimedia-2025 type ("~65% of our most expensive traffic is AI scrapers" — F4's own reference class) had hardened into the qualifying form: a major public-data operator reporting **AI agents and crawlers as the majority of all request volume** **[F4, 93%]**.

The economics for a small operator, in round numbers. A 2026 hobby API serving 5M calls/month of ~5 KB JSON pushes ~25 GB/month — one $20 VPS at a mean ~2 req/s. Let agent traffic double total volume three times over 2027–2030 (the F4 trend at order-of-magnitude): 40M calls/month ≈ 15 req/s mean with spiky agent bursts — a real service now: bigger instance, cache layer, on-call human. Call it **~$2,000/year, a 10× cost jump for zero new human users** **[F4-consequence; arithmetic in table]**. At that price a donation-funded mascot API faces a three-way fork: die (F2's agent-load extinction tail), beg (CDN sponsorship), or key up (feeding F5) — which is exactly why F5 and F2 are positively coupled in the Bureau's joint shape.

The keying wave resolved F5 YES with the correlated, lumpy texture the forecast predicted, not twenty independent dice: **4 of the 20 Observatory probes moved, on effectively two pricing memos**. CoinGecko closed its last open paths, completing the enclosure begun with its 2024 demo-key move (per-endpoint hazard ~0.5 in F5's own decomposition); and the single operator behind Agify, Nationalize, and Genderize made free-tier keys mandatory — one decision, three probes **[F5, 55%]**. The beloved nonprofits (PokeAPI, Cat Facts, kanye.rest; hazard 0.05–0.10) did not key: they sheltered under a CDN's free agent-shield sponsorship program (furniture: "Project Breakwater," Appendix B — such a program is an F5 update-trigger mechanism the Bureau priced; the name is flavor).

## 4. The long tail, hollowed

Apply F2's death rate to the 2026 category structure (apis.json, 51 categories) and the damage concentrates where the catalog was thinnest. The 12 smallest categories — Events (3), Patent (4), Programming (5), Continuous Integration (6), Authentication & Authorization (7), Phone (7), Data Validation (8), Open Source Projects (9), Vehicle (10), Tracking (11), Dictionaries (13), Blockchain (14) — held 97 APIs. At ~30% mortality: **97 × 0.30 ≈ 29 deaths across the twelve**, leaving Events at ~2, Patent at ~3 **[F2]**. Widen to the 22 categories with ≤20 entries (280 APIs) and ~84 die. No category is *expected* to zero out — a 3-entry category goes extinct with probability only 0.3³ ≈ 2.7% under independent rot — but two or three live entries is functional extinction as a *choice*: M-02's "design with a fallback API from day one" becomes impossible in a dozen categories because no fallback is left. The big five (Development 148, Government 101, Games & Comics 98, Geocoding 94, Cryptocurrency and Transportation 77 each) survive as recognizable neighborhoods. The 2031 commons is a barbell: institutional head, mascot middle under sponsorship, and a tail of memorial plaques.

The grab-and-go set fares worst: 298 entries in 2026 (M-02) × 0.66 keyless-survival ≈ 197, minus the F5-class re-keying hazard (~15% per surviving endpoint over the period) ≈ **~167 truly open, verified endpoints — about 10% of the original catalog** **[F2 × F5]**.

## 5. Institutions: the registry that didn't inherit, the catalog that couldn't die

F6's resolution is the background hum of 2031: agent-native API surfaces are GA at multiple top-10 platforms, with an IETF-track successor to MCP in late-stage standardization **[F6, 96%]**. The curation energy that once went into README pull requests now goes into registry manifests — the migration F1's adjustment table already observed in 2026.

Here is the load-bearing institutional irony, and the resolution of the F5-YES/F3-NO tension. The agent registries are where the *life* is, but none qualifies as "the largest actively-maintained community-governed catalog of public APIs": they are vendor-operated, keyed/OAuth-skewed from birth, with public free APIs a minority of listings — so F3's substitution branch (where most of its probability lives) never fires. The community-governed niche still belongs to the frozen `public-apis` list, pulse-checked by one README commit **[F1, 60%]**, and under F3's fallback clause the judge measures the largest catalog regardless of activity: keyless share reads 46.9%, frozen in amber. **F3 resolves NO not because the world stayed open but because the instrument stopped updating** **[F3, 80% NO]**. The map outlived the territory; the Observatory's probe runs, not the catalog, are the ecosystem's actual vital signs.

> **THE OTHER BRANCH — F1 NO (~40%): the zero-commit year.** In two of five tellings, 2030 passes without a single commit — the first zero-commit calendar year in the repo's history, breaking a streak that survived even the dormant era's 427-day gap. Nothing dramatic causes it: the 2026 revival pair never returns, GitHub never auto-archives, the repo crosses from "dormant" to "geological." The README still draws stars; the stars measure nostalgia.
>
> Downstream, little changes — F1 is maintainer sociology, comparatively independent of the monetization cluster — but one detail flips: with no pulse at all, even the symbolic claim to "maintained community catalog" dies, and F3's judge reaches the frozen-catalog fallback one step sooner. Counterfactual branch only; the modal world got its one commit.

## 6. Money: the meter that stayed in the lab

F7 resolved NO, on the graveyard base rate — but NO ≠ nothing happened, and the Bureau's correlation note (F5-YES lifts F7 to ~45%) demands visible motion. In the modal world: x402-class pilots run in production at two platforms; the largest reports ~2M paid machine transactions in its best month at a ~$0.002 average — roughly **$50K/year annualized GMV, two-plus orders of magnitude under the $10M bar** **[F7, 65% NO; arithmetic in table]**. What pre-empted scale is the forecast's own −8 adjustment: bilateral bulk licensing. AI labs and big data operators signed flat-fee deals, as ad networks once pre-empted micropayments; per-call settlement got squeezed into the one niche with no bulk counterparty — the long tail — precisely the population too poor to integrate payment rails before dying (§3, §4). The keyed-up probes of F5 chose *keys* (identity) over *meters* (payment): credentials were a 2026-mature technology, machine settlement wasn't.

> **THE OTHER BRANCH — F5 NO (~45%): the commons held.** In nearly half of tellings, fewer than 3 probes key up. CoinGecko still closes (halfway through the door since 2024), but the Agify-trio operator keeps its anonymous tier as marketing and the mascots never move. The mechanism isn't operator virtue — the F5-NO branch correlates with a milder agent-load cost shock and earlier, broader CDN agent-shield sponsorship (F5's own −8 update trigger). Under the Bureau's joint shape this branch drags F3 to ~12% and F7 to ~25%: an even more open world, where the frozen 46.9% keyless share is only modestly wrong about reality.
>
> Texture difference for a 2031 developer: §2's credential kit stays optional for the long tail; "keyless" still mostly means keyless. §7's unwanted cost arrives anyway — challenges at the *infrastructure* layer are driven by F4, which this branch does not escape. Counterfactual branch only; the modal world keyed up.

## 7. The unwanted cost: the humanhood tax

Nobody who defended the free commons wanted this result: **the defenses priced anonymity out of it.** Agent-majority traffic **[F4, 93%]** forced even surviving free endpoints behind bot-mitigation — and with per-call payment unavailable as a sorting mechanism **[F7, 65% NO]**, the only remaining sorter is *identity*: challenges, signed-agent credentials, registered keys **[F5, 55%]**. M-02's "an API that asks nothing of you" has inverted twice over: in 2026, asking nothing signaled operator neglect (the 8.3%-no-HTTPS finding); in 2031 it is unsustainable — the endpoint that asks nothing is sponsored, dead, or about to be one of those. The anonymous beginner — the kid who in 2026 could `curl` a cat fact from a library computer with no account anywhere — now needs an identity chain before the first byte of JSON. The commons survived as infrastructure and died as a *doorway*. Every operator who added a challenge page did it to keep the service free; the sum of those defenses is a commons you must be credentialed to enter. No one in the modal world voted for that total.

---

## Load-bearing numbers

| # | Quantity | Arithmetic | Source + tag |
|---|---|---|---|
| 1 | ~502 dead URLs / ~1,170 alive of 1,672 | 1,672 × 0.30 = 501.6 dead; 1,672 × 0.70 = 1,170.4 | apis.json count × [F2, ~70% central] |
| 2 | Keyless survival ≈66% vs keyed ≈73% | F2's +2 pts/yr keyless penalty on an 8.5%/yr blended loss: 0.469(x+2)+0.531x = 8.5 → keyed x≈7.6%/yr, keyless ≈9.6%/yr; 0.924^4.1≈0.72, 0.904^4.1≈0.66 → 784×0.66≈519 keyless, 888×0.73≈648 keyed alive; keyless share of survivors 519/1,167≈44.5% | apis.json auth split + M-02 neglect finding + [F2 adjustment table] |
| 3 | Long-tail hollowing: ~29 deaths across the 12 smallest categories | 12 categories ≤15 entries hold 97 APIs (apis.json); 97 × 0.30 ≈ 29; Events 3→~2, Patent 4→~3; P(3-entry category zeroes)=0.3³≈2.7%. Wider: 22 categories ≤20 entries, 280 APIs → 280×0.30=84 deaths | apis.json category counts × [F2] |
| 4 | Hobby-endpoint cost shock ~10× | 2026: 5M calls/mo × 5 KB ≈ 25 GB/mo, ~2 req/s, ~$20/mo VPS. Three doublings of agent-driven volume by 2030: 40M calls/mo, ~15 req/s mean with 10× bursts → ~$150–200/mo ≈ $2K/yr | order-of-magnitude model of [F4, 93%] traffic trend |
| 5 | Surviving grab-and-go set ≈167 (~10% of catalog) | 298 (M-02 three-bar set) × 0.66 keyless survival ≈ 197; × 0.85 (1 − F5-class ~15% re-keying hazard) ≈ 167 | M-02 §3 × [F2] × [F5] |
| 6 | Machine-payment pilots two orders under threshold | ~2M txns/mo × ~$0.002 ≈ $4K/mo ≈ $50K/yr GMV vs the $10M/yr or 10M txns/mo bar | [F7, 65% NO] resolution criterion; pilot scale is the modal "visible motion" |
| 7 | F5 resolution margin | 4 probes moved of 20 (CoinGecko + the one-operator Agify/Nationalize/Genderize trio) ≥ 3 required | PROBES array + [F5, 55%] decomposition (CoinGecko hazard ~0.5) |

## Appendix B — Furniture (no causal weight)

1. **"Project Breakwater"** — name of the CDN free agent-shield sponsorship program sheltering mascot APIs (the *existence* of such programs is an F5 update-trigger mechanism; the name and branding are invented).
2. **The returning maintainer** who pushes the single 2030 README-banner commit (F1's resolution event needs an author; identity invented).
3. **"Demografix memo"** — the internal pricing memo that keyed the Agify trio (the move is [F5]; the memo as artifact is flavor).
4. **The two named x402-pilot platforms** of §6 (pilot existence and scale ceiling are [F7-NO] texture; names withheld/invented).
5. **The IETF-track MCP successor working group** of §5 (protocol-succession is covered by F6's "or successor" clause; the specific body is flavor).
6. **The library-computer kid** of §7 — illustrative person, not data.

Furniture count: 6. Nothing above load-bears on any of them.

## Stress-test log

**ST-1 — Break the correlation structure: can F5-YES coexist with F3-NO?** Attack: if agent pressure keys up real endpoints (F5 YES), surely the measured keyless share collapses below 30% (F3 YES), contradicting the modal set. Resolution: it holds, for two reasons the forecasts themselves supply. (i) F3's share is measured on a *catalog*, and the modal catalog is frozen — entries are never re-audited, so real-world re-keying doesn't move the measured 46.9% (F3's own −3 adjustment: "catalogs lag reality"). (ii) Even measuring reality, the derived keyless share among *surviving* endpoints is ~44.5% (table row 2) minus a ~15% re-keying haircut ≈ 38% — still above 30%. And per the Bureau's joint shape, F5-YES only lifts F3 to ~30%, i.e., still modal-NO. **No revision needed; §5 was rewritten to make the mechanism explicit rather than implicit.**

**ST-2 — Hunt the smuggled second miracle.** Found and convicted: an early draft of §3 had the mascot APIs surviving agent-load *for free* — "CDN sponsorship" doing unexplained, unlimited work. That is frictionless economics: someone pays for 8× traffic. Revision: sponsorship is now explicitly an F5 update-trigger mechanism the Bureau priced ("a CDN launches free agent-shield sponsorship → −8"), bounded to the small mascot cohort, the program itself declared furniture, and the three-way fork (die/beg/key) carrying the main population. A second sweep caught a milder smuggle: §2's "attestation wallet" implied a mature universal identity standard; trimmed to credentials-plus-challenges, which F5+F6 cover.

**ST-3 — Cheapest exploit: "why doesn't someone just fork the catalog?"** A weekend fork would break the F1/F3 institutional picture. Resolution from grounding: forking was always free, yet the 2022–2026 dormant era produced no successful successor fork (git history: curation returned to the *original* in Feb 2026 or not at all) — star-capital is non-forkable. F3's substitution branch prices the serious version of this exploit (a successor catalog) at most of its 20 points; modal-NO means the fork that matters didn't consolidate by 2031. The exploit exists as failed attempts; the world doesn't break. **No revision; documented.**

**ST-4 — Accounting consistency: do F2 deaths and F5 keyings double-count?** If a keyed-up endpoint is also counted dead, the numbers double-dip. Audit: F5's resolution rule firewalls this ("a dead endpoint counts as not moved; death is Forecast 2's business"), and the table keeps the populations disjoint. **Revision made: an early version of row 5 took the 15% re-keying haircut off the pre-mortality 298 instead of the 197 survivors, double-counting ~15 endpoints; corrected to sequential application.**

**ST-5 — The documented way the world still breaks.** The Bureau's most-likely-error note, inherited intact: six of seven forecasts lean on the agent-boom-continues premise. A capability plateau or regulatory freeze c. 2028 fails F4, F5, and F7's motion *together* — one correlated narrative error, not seven independent misses. In that world (~7% per F4's residual), §§2–7 are wrong in the same direction at once, and the Bureau says to re-price everything from scratch. This break cannot be revised away from inside the modal world; it is the known fault line, logged.

---
*Cassandra stage 2, world-engineering office. Every untagged causal claim is a defect: auditors should hunt §2's texture sentences first. Handing off to the data-storyteller for public dispatches.*

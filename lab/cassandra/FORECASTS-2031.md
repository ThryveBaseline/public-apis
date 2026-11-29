# Project Cassandra — Forecasts for the Free/Public API Commons, Horizon 2031-01-01

**Office:** Foresight Bureau, forecasting office
**Issued:** 2026-11-29
**Resolution date for all forecasts:** 2031-01-01 (UTC), unless a forecast states otherwise.
**Grounding:** local clone of `public-apis` (full history to 2016-03-20; last visible upstream commit 2026-08-14), `lab/prototypes/apis.json` (1,672-API snapshot: 784 no-auth / 731 apiKey / 150 OAuth; 92 non-HTTPS; 977 CORS-unknown), `lab/menagerie/trials/M-02-api-ecosystem-brief.md`, `lab/experiments/superforecast-public-apis.md` (the Bureau's prior 90-day forecast, ~40%), the 20-endpoint PROBES array in `lab/prototypes/observatory.html`. No internet access; everything beyond these files is knowledge as of early 2026.

**Standing caveat for the fiction team:** these are calibrated probabilities, not plot points. A 60% forecast *should* fail in roughly two of five tellings. The correlation section at the end is mandatory reading before any of these are used jointly.

---

## Forecast 1 — Upstream repo shows life in 2030

**Headline:** *Will `public-apis/public-apis` record at least one commit on its default branch with committer date in calendar year 2030?* — **~60%**.

**Resolution criterion & judge of record:** Resolves YES if, inspecting upstream `public-apis/public-apis` on GitHub (or its successor host if GitHub renames/migrates it with continuity of history) after 2031-01-01, at least one commit on the default branch carries a committer date in 2030-01-01T00:00Z–2030-12-31T23:59Z. Bot commits, typo fixes, and merge commits count. Repository archived or deleted before any 2030 commit → NO. Judge: any auditor with read access to the repo; `git log --since/--until` on a fresh clone is the procedure.

**Reference class & base rate:**
- Repo's own history, yearly grain: every calendar year 2016–2026 has ≥1 default-branch commit, *including* every year of the 2022–2026 dormant era (strays and the Feb–Aug 2026 revival). Naive base rate ≈ 100% — clearly too generous for a repo now 3.5 months into a post-cliff silence, forecast 4 years out.
- Dormant-era 90-day windows with ≥1 commit: 9/16 ≈ 56% (from the Bureau's 2026-11-29 forecast). The longest observed gap is 427 days; none yet spans a full calendar year, but 2030 is far enough out that maintainer attrition and archival become live.
- Outside class — very-high-star (>100k) GitHub list-repos that went dormant: archival or deletion within 4 years is uncommon (maintainers rarely bother; GitHub does not auto-archive), and occasional drive-by commits persist. Informal base rate for "≥1 commit in year N+4 given dormancy at N": call it 55–70%.

**Decomposition:** P(YES) ≈ P(not archived/deleted by end-2030) × P(≥1 commit in 2030 | alive) ≈ 0.85 × 0.70 ≈ **0.60**.

**Adjustments:**

| Factor | Direction | Magnitude |
|---|---|---|
| Every dormant calendar year so far still got ≥1 commit; the bar is one commit in 12 months | ↑ | +10 |
| 2026 cliff mirrors 2022 cliff (which was followed by 427 days of silence but *not* a zero-commit year) | ↔ | 0 |
| 4 extra years of maintainer attrition; the 2026 revival pair may be gone; curation energy visibly migrating to agent-era registries | ↓ | −10 |
| Archival becomes more attractive as AI-crawler load on GitHub lists grows | ↓ | −5 |
| Asymmetric unknowns (stale fork; a single README security notice resolves YES) | ↑ | +5 |

**Consistency with prior Bureau forecast:** the 90-day forecast said 40% for Nov 2026–Feb 2027. That is a hazard-of-the-moment number (107 days into a gap). This forecast is a 12-month window 3+ years later: a longer window pushes up, deeper expected dormancy pushes down; 60% for a full far-out year is consistent with 40% for the immediate quarter.

**Final: 60% (band 45–75%).**
**Update triggers:** (a) any upstream commit in 2027 → ~70%; a 2028 *and* 2029 each with ≥1 commit → ~80%. (b) Repository archived → ~3%. (c) Full-year 2027 or 2028 with zero commits → ~40%.

---

## Forecast 2 — Link rot in the 1,672-URL snapshot

**Headline:** *What fraction of the 1,672 API documentation URLs in the 2026-11 snapshot still resolve (non-404, non-parked, non-dead-host) on 2031-01-01?* — **central estimate ~70% surviving; P(≥60% survive) ≈ 78%**.

**Resolution criterion & judge of record:** On or within 14 days after 2031-01-01, an automated pass over all 1,672 `link` URLs from `lab/prototypes/apis.json` (frozen copy is the canonical list), GET with redirects followed, a browser-class User-Agent, and a human-equivalent fallback for bot-blocked hosts. A URL **survives** if it returns 2xx/3xx-to-2xx with content that is not a registrar parking page, domain-for-sale page, or generic hosting placeholder. 404/410, NXDOMAIN, connection-refused dead hosts, and parked pages are **dead**. Important judge instruction: a 403/429 from a bot-mitigation layer (Cloudflare challenge etc.) is **not** death — retry as a human would; by 2031 anti-agent blocking will otherwise masquerade as rot. Soft-404s (200 with "page not found") are dead; judge samples 100 URLs manually to estimate soft-404 correction. The headline binary resolves YES if survivors ≥ 1,003/1,672 (60%).

**Reference class & base rate (stated honestly):** the published link-rot literature is mostly about *citation* links, which is an imperfect match:
- Spinellis (2003), URLs cited in computing papers: ~half unreachable within ~4 years → ~16%/yr loss.
- Koehler (1999–2004 longitudinal), random web pages: roughly half gone within a few years, then a long-lived residue — decay is front-loaded on pages that were already stale.
- Klein et al. (2014), STM literature: ~1 in 5 links rotted; Hennessey & Ge (2013), biomedical web citations: half-life ~9.3 years → ~7%/yr.
- Zittrain et al. (Harvard, 2013/2021): ~50% of links in Supreme Court opinions and ~25% of deep links in NYT articles dead over ~decade-plus spans.

Raw class average (~10–16%/yr) over 4.1 years would give 49–65% survival. But our population is systematically *longer-lived* than citation links: these are root-ish documentation URLs on service domains, all verified alive at snapshot time by an actively curated list that prunes dead entries (survivorship filtering), and ~95% HTTPS on maintained hosts. Against that: ~47% of the services are keyless hobby/side-project APIs, which M-02 showed are the catalog's least-maintained half (8.3% of them lacked even HTTPS), and the 2026–2030 period adds a *new* mortality mechanism — AI-crawler load pushing small free services to shut down rather than pay the bandwidth.

**Adjustments from a 12%/yr citation-class anchor:**

| Factor | Direction | Magnitude |
|---|---|---|
| Fresh curation at snapshot (all alive at t=0; front-loaded decay already paid) | ↑ survival | −4 pts/yr off loss rate |
| Service/domain roots, not deep links | ↑ survival | −2 pts/yr |
| Keyless-half neglect (M-02: least-invested operators) | ↓ survival | +2 pts/yr on the keyless 47% |
| Agent-load extinction wave on small free services, 2027–2030 | ↓ survival | +1–3 pts/yr, uncertain |

Net annual loss ≈ 8–9%/yr → survival ≈ 0.915^4.1 ≈ **0.70**.

**Final: ~70% of URLs surviving (80% CI: 55–80%). Binary headline P(≥60% survive) = 78% (band 70–85%).**
**Update triggers:** (a) A 2027 or 2028 re-probe of the same 1,672 URLs — observed annual loss >12% → drop central to ~60%, P(≥60%) to ~50%; loss <6% → raise central to ~76%. (b) Credible reports of a free-API shutdown wave attributed to AI-crawler costs → −5 pts on central. (c) Major CDNs offering free bot-shielding to small APIs → +3 pts.

---

## Forecast 3 — Keyless share falls below 30%

**Headline:** *On 2031-01-01, do keyless (no-auth) APIs constitute under 30% of the then-largest actively maintained community catalog of public APIs?* — **~20%**.

**Resolution criterion & judge of record:** Identify the largest actively-maintained (≥1 update in trailing 12 months) community-governed catalog of public/free APIs as of 2031-01-01 — `public-apis/public-apis` if it has resumed maintenance; otherwise the most-starred/most-referenced successor (e.g., a fork, an APIs.guru-style directory, or an open agent-tool registry whose entries are predominantly public APIs). Compute share of entries requiring no credential of any kind for baseline access. Resolves YES if that share < 30.0%. If *no* community catalog with ≥500 entries and activity exists, resolves NO (status quo artifact persists, frozen at 46.9%... but frozen catalogs don't count as "then-existing maintained catalog" — in that case the judge falls back to the largest catalog regardless of activity, i.e., the frozen one, and resolves NO). Judge: auditor applying the M-02 counting method (`auth == "No"` or equivalent field).

**Reference class & base rate:** composition of slow-moving curated catalogs. In this snapshot keyless = 784/1,672 = **46.9%**. Catalog composition changes by accretion and rare pruning; a 17-point share move in 4 years has no precedent within this repo's decade (category and auth mixes drifted a few points per era, not tens). Base rate for a >15-point composition swing in a sticky directory over 4 years: ~10%.

**Adjustments:**

| Factor | Direction | Magnitude |
|---|---|---|
| Real-world re-keying wave (operators adding keys against agent load) — but catalogs lag reality by years; entries are rarely re-audited | ↑ | +5 |
| Succession risk: if the "then-largest catalog" is an agent-era registry (MCP-style), its composition skews keyed/OAuth from birth — the question could resolve YES by *substitution*, not drift | ↑ | +8 |
| If public-apis stays frozen/barely-updated, the measured share barely moves (fallback clause → NO) | ↓ | −3 |

**Final: 20% (band 10–32%).** The probability lives almost entirely in the substitution branch — a new catalog with different DNA — not in the old catalog's entries changing.
**Update triggers:** (a) An agent-tool registry (MCP registry or similar) crosses the "largest community catalog of public APIs" line → jump to ~45%. (b) public-apis revives and begins re-auditing auth fields → ~30%. (c) 2028 check shows keyless share in the leading catalog still >42% → ~10%.

---

## Forecast 4 — AI-agent traffic reported as the majority of calls to a major public API

**Headline:** *Before 2031-01-01, is automated/AI-agent traffic credibly reported as the majority (>50%) of calls to at least one major public API?* — **~93%**.

**Resolution criterion & judge of record:** Resolves YES if, before the resolution date, the operator of a major public API (an API operated by an organization with >100M users, or an API widely acknowledged as top-tier public infrastructure: Wikimedia APIs, OpenStreetMap, a national weather/data API, a top-10 developer API) — or a credible third-party measurement firm (Cloudflare Radar, Akamai, a peer-reviewed study) — publicly states that more than half of request volume to that API is automated traffic in which AI agents/crawlers/assistants are identified as the dominant or majority component. Generic "bot traffic >50%" with no AI attribution does **not** count; "AI crawlers and agents now account for most requests" does. Judge: the Observatory editor, against the published statement.

**Reference class & base rate:** trajectory of bot-share reporting. By 2025, Imperva/Cloudflare-class reports already put automated traffic near or above half of *all web* traffic, and Wikimedia publicly attributed ~65% of its most expensive traffic to scrapers, naming AI training/retrieval bots — that is one definitional hair from resolving this already. Base rate that an existing, accelerating, operator-incentivized disclosure trend produces one qualifying statement in 4+ years: very high, ~90%.

**Adjustments:**

| Factor | Direction | Magnitude |
|---|---|---|
| Agent traffic growth 2026–2030 (assistants making API calls on behalf of users) is the central story of the period | ↑ | +5 |
| Operators have PR and pricing incentives to publish exactly this number (justifying keys, 402s, agent tiers) | ↑ | +3 |
| Resolution-bar risk: statements may blur "bots" vs "AI agents," and a strict judge could balk | ↓ | −5 |

**Final: 93% (band 87–97%).** The residual 7% is almost entirely judging-bar risk, not world risk.
**Update triggers:** (a) Any single qualifying statement → 100%. (b) By end-2028, still only "bot" (non-AI-attributed) majorities reported → ~80%. (c) Industry convergence on standard agent-identification headers (making attribution easy) → ~97%.

---

## Forecast 5 — At least 3 of the 20 Observatory probes go paid/keyed

**Headline:** *On 2031-01-01, have at least 3 of the 20 PROBES endpoints moved from keyless-free to paid or key-required access?* — **~55%**.

**Resolution criterion & judge of record:** For each of the 20 endpoints frozen in the PROBES array (Open-Meteo, PokeAPI, Deck of Cards, Rick and Morty, Agify, Nationalize, Genderize, Httpbin, CoinGecko, REST Countries, Dog CEO, Cat Facts, Jikan, Open Library, SpaceX, Random User, JokeAPI, kanye.rest, Advice Slip, Frankfurter): an endpoint has **moved** if, on 2031-01-01, the probe URL (or the operator's documented replacement for that exact resource) refuses to return the equivalent data without a registered key, token, signed-agent credential, or payment. Rate limits alone, or an optional key with a functioning anonymous tier, do not count. A dead/shut-down endpoint counts as **not moved** (death is Forecast 2's business; conflating them double-counts). Resolves YES if ≥3 of 20 moved. Judge: Observatory probe run plus manual check of each operator's docs.

**Reference class & base rate:** famous free APIs that added mandatory keys/paywalls over a 4–5-year span. From the 2018–2026 record: Google Maps (2018 billing), Twitter (2023), Reddit (2023), and within this very list CoinGecko already moved most of `api.coingecko.com` behind a (free) demo key in 2024 — the `/ping` probe is one of the last open paths. Historical per-endpoint hazard for popular free APIs: roughly 10–15% over 4 years. But 2027–2030 is not a normal period: agent traffic (Forecast 4) is precisely the force that converts "free because it's cheap" into "keyed because it's not," and several of these (CoinGecko, Random User, JokeAPI, the Agify trio) already run freemium funnels one pricing memo away from mandatory keys.

**Decomposition:** per-endpoint 4-year move probability ~0.15 (heterogeneous: CoinGecko ~0.5; non-profit/hobby mascots like PokeAPI, Cat Facts, kanye.rest ~0.05–0.10; infrastructure-minded Open-Meteo ~0.15). Binomial n=20, p̄=0.15 → P(≥3) ≈ 0.60. But the moves are *positively correlated* (one common cause: agent load + one well-publicized "we had to add keys" blog post creating a norm). Correlation fattens P(0–1 moves) as well as P(many), pulling P(≥3) slightly down from the independent figure.

**Adjustments:**

| Factor | Direction | Magnitude |
|---|---|---|
| Agent-load cost shock on exactly this class of endpoint | ↑ | +5 |
| Several endpoints are beloved donations/nonprofits with CDN sponsorship; keying would betray their identity | ↓ | −5 |
| Shutdown-doesn't-count rule removes a chunk of probability mass (a stressed hobby API more often dies than monetizes) | ↓ | −5 |

**Final: 55% (band 40–70%).**
**Update triggers:** (a) By end-2028, ≥2 already moved → ~80%; zero moved → ~35%. (b) CoinGecko closes `/ping` or any one probe adds mandatory signed-agent headers → +10. (c) A CDN launches free "agent shield" sponsorship for hobby APIs → −8.

---

## Forecast 6 — Agent-native API standard as a first-class surface on a top-10 platform

**Headline:** *On 2031-01-01, is an agent-native API description/connection standard (MCP or a successor) a first-class, GA, documented product surface at ≥1 of the top-10 cloud or API platforms?* — **~96%**.

**Resolution criterion & judge of record:** "Top-10 cloud or API platform" = the ten largest by revenue/traffic among cloud providers and API-infrastructure companies (AWS, Microsoft Azure, Google Cloud, Alibaba, Oracle, IBM, Cloudflare, Salesforce/Mulesoft, Akamai/Fastly tier, Apigee-class). "First-class product surface" = a generally-available, documented, supported product or platform feature whose stated purpose is serving/connecting APIs to AI agents via an open agent-native protocol (MCP or a successor standard that cites or supersedes it) — not a sample repo, labs preview, or blog demo. Resolves YES if at least one such surface exists *and is not deprecated* on 2031-01-01. Judge: product documentation pages as of the resolution date.

**Reference class & base rate:** this is mostly a *persistence* forecast, not an *emergence* forecast. By early 2026 the emergence had already happened: Cloudflare shipped GA remote-MCP-server hosting; Microsoft put MCP into Windows and Azure product surfaces; AWS published supported MCP servers; OpenAI and Google adopted the protocol client-side. Reference class: "open protocol adopted as GA product by multiple hyperscalers remains a product surface 4–5 years later" (cf. OAuth2, OpenAPI/Swagger, GraphQL, gRPC — all still first-class a decade on; protocol *replacement* happens, but the clause "or successor" covers exactly that). Base rate ≈ 95%.

**Adjustments:**

| Factor | Direction | Magnitude |
|---|---|---|
| "Or successor" clause absorbs the main risk (MCP superseded by a W3C/IETF-blessed descendant) | ↑ | +2 |
| Tail: agent paradigm shifts so hard (agents browse/act without typed tool protocols) that the whole category is quietly deprecated by all ten | ↓ | −2 |
| Tail: AI winter / regulatory freeze shrinks agent products to non-GA status | ↓ | −1 |

**Final: 96% (band 92–99%).** For the fiction team: treat agent-native API surfaces as *background furniture* of 2031, not a departure.
**Update triggers:** (a) Any top-10 platform *deprecating* its MCP surface without a successor → −10 and re-examine. (b) An IETF/W3C successor standard chartered → +2 (clinches the successor branch). (c) 2029 passes with MCP registries still growing → ~98%.

---

## Forecast 7 — Bureau's choice: machine payments for API calls reach production scale

**Headline:** *Before 2031-01-01, are per-call machine payments (HTTP 402 / x402 / pay-per-crawl or successor) credibly reported in production at scale — ≥10M paid machine-to-machine API/content transactions per month, or ≥$10M annualized GMV, attributed by a named platform?* — **~35%**.

*Why this one:* it is the fork in the road for daily life in the 2031 commons. If machine payments scale, "free" APIs become "fractions-of-a-cent" APIs and the keyless commons survives as a priced commons; if they don't, the commons bifurcates into walled keyed gardens and a shrinking gift economy. Every texture choice downstream (does a character's agent *pay* for the weather?) hangs on it.

**Resolution criterion & judge of record:** Resolves YES if, before the resolution date, a named payment platform, CDN, or operator (Coinbase/x402-class, Cloudflare pay-per-crawl, Stripe-class agentic-commerce rails, or successors) publicly reports crossing either threshold for machine-initiated per-call/per-crawl payments for API or content access. Aggregated human-checkout e-commerce completed by agents does **not** count; the payment must be per-request/per-resource machine settlement. Judge: Observatory editor against the published figures; a credible third-party estimate (reputable analyst report) also qualifies.

**Reference class & base rate:** micropayment schemes reaching scale within ~5 years of launch. The reference class is a graveyard: HTTP 402 reserved since 1997 and unused; Flattr, Blendle-style, Brave BAT, Web Monetization/Coil — all failed to reach anything like these thresholds. Base rate for "micropayment scheme at year ~1 reaches scale by year ~5": generously **10–15%**.

**Adjustments:**

| Factor | Direction | Magnitude |
|---|---|---|
| The historical failure cause — human attention cost per transaction — is *absent*: agents don't feel checkout friction. This is the first structural change to the problem in 25 years | ↑ | +15 |
| Launch backing is unprecedented: CDN-side (Cloudflare pay-per-crawl) and payment-side (x402 with major exchange backing) shipped in 2025 with real counterparties | ↑ | +8 |
| Counter-force: bilateral bulk licensing deals (AI lab ↔ publisher) may capture the value before per-call rails mature, exactly as ad networks pre-empted micropayments last time | ↓ | −8 |
| Regulatory/stablecoin uncertainty on machine-initiated settlement | ↓ | −5 |

Net: ~12% + 10 ≈ ~22%... pre-mortem pass: assume this missed low — the miss would be underweighting that *only one* platform must report *one* threshold, and 50 months is long in agent-years; thresholds are modest (10M calls/month is one mid-size API's day). Adjust once: **+10**.

**Final: 35% (band 20–50%).**
**Update triggers:** (a) Any platform reports ≥1M paid machine transactions/month by end-2028 → ~65%. (b) x402-class protocol adopted as a first-class surface by a top-10 platform (couples to Forecast 6) → +10. (c) A second wave of bilateral bulk-licensing megadeals with per-call rails still in pilot by 2029 → ~18%.

---

## Correlation structure (mandatory for joint use)

**The cluster: Forecasts 3, 5, and 7** (with Forecast 4 as their common upstream driver). All three are expressions of one latent variable — *monetization pressure from agent traffic on the free commons*. The fiction team must not treat them as independent coin flips; their joint distribution is lumpy:

- **If (5) resolves YES** (≥3 probes keyed): raise (3) from 20% → **~30%** (the same pressure re-keys catalogs and births keyed-native registries) and (7) from 35% → **~45%** (operators who added keys are operators shopping for settlement rails).
- **If (5) resolves NO**: drop (3) → ~12% and (7) → ~25%.
- **If (7) resolves YES** (machine payments at scale): raise (5) → **~70%** (a working payment rail is the single biggest enabler of moving endpoints off free) and (3) → ~28%.
- **(4) at 93% is effectively the load-bearing background assumption of the whole cluster.** In the ~7% world where (4) resolves NO — agent traffic never credibly dominant anywhere — cut (5) to ~30%, (7) to ~15%, and (3) to ~10%. A story set in that world is a story about the agent boom *stalling*, and every other departure should be re-priced.
- (1), (2), (6) are comparatively independent: (6) is near-ceiling regardless; (1) is maintainer sociology; (2) is mostly ordinary rot, though a YES on (5)-style pressure adds the shutdown-wave tail noted in its triggers (weak positive coupling between the cluster and *lower* URL survival).

Joint sanity check: P(all of 3,5,7 YES) under independence would be 0.20×0.55×0.35 ≈ 3.9%; with the shared driver it is more like **7–9%**. P(all three NO) ≈ 24% independent, more like **30%** correlated.

## Most-likely-error note for the set

The set's dominant risk is **a single correlated narrative error, not seven independent ones**: six of seven forecasts lean on the premise that 2027–2030 continues the 2025–26 agent-traffic boom roughly on trend. If that premise breaks (capability plateau, regulatory shock, economic winter), forecasts 4, 5, 7, and the substitution branch of 3 are all simultaneously too high — the set would fail *together*, in the overconfident direction. Secondary risks: Forecast 2's reference class is citation-link literature stretched to cover curated service docs (if wrong, most likely wrong *optimistically* — the agent-load extinction mechanism has no historical base rate at all); and Forecast 3 may suffer status-quo bias in the opposite direction (too low) if catalog succession happens faster than directory history suggests. Forecast 6 is the best-grounded number in the set (persistence of an already-shipped reality); Forecast 7 is the most speculative (a one-year-old mechanism priced against a 25-year graveyard).

---
*Filed by the Foresight Bureau forecasting office. Prior art: `lab/experiments/superforecast-public-apis.md` (maintained consistent; see Forecast 1). Data appendix lives in `lab/prototypes/apis.json` and `lab/menagerie/trials/M-02-api-ecosystem-brief.md`.*

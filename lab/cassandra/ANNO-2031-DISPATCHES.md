# ANNO 2031: Dispatches from the API Commons

**Project Cassandra, stage 3 · Foresight Bureau · Audited science fiction**
*Setting date: 1 January 2031. Written: 29 November 2026.*

What you are about to read is the **modal world**: for each of the Bureau's seven registered forecasts, the single most probable resolution, assembled into one coherent New Year's Day five years out. Read it the way you'd read a weather map, not a prophecy. Each dispatch below is the likeliest version of its own question — but the forecasts' own arithmetic forbids believing all of them at once. The repo-pulse forecast (60%) and the keying forecast (55%), which the Bureau prices as nearly independent of each other, multiply to roughly one-in-three before the other five questions are even counted. The full conjunction is, by the Bureau's own joint math, a minority outcome. Something below is probably wrong; the genre's one promise is that you can see exactly how much was staked on each piece. Everything invented is declared in the Register at the end.

---

## Dispatch 1: The First Hour

In 2026, a developer's first hour with a free API started in a README [2026]: pick a URL from a 1,672-entry list, `curl` it, get JSON in forty seconds. The fine print was already grim — only 298 of 1,672 entries (17.8%) cleared all three grab-and-go bars of no auth, HTTPS, and confirmed CORS [2026] — but the failure modes were mundane. A dead link. A missing header.

The 2031 first hour doesn't start in a README. It starts with your coding agent querying a tool registry over an MCP-descendant protocol — a generally-available product surface at the hyperscalers, with an IETF-track successor working group grinding through late-stage standardization [F6, 96%]. The hour is faster at the head and slower at the tail. Head: institutional survivors publish typed tool descriptors, and your agent is calling the national weather service before you've finished describing the feature. Tail: that hobby endpoint you remember fondly from 2026 has roughly a one-in-three chance of being gone [F2, ~70% survival] — and if it's alive, it may greet your agent's first request with a bot-mitigation challenge, because defenses built against the crawler swarm can't tell one polite agent from the horde [F4, 93%].

One thing hasn't changed: no meter is running. Your agent carries credentials, not a balance. The per-call payment rails everyone expected stayed in pilot — two platforms run x402-class settlement in production, and the larger one's best month works out to roughly $50K a year in annualized GMV, two-plus orders of magnitude under the Bureau's $10M production-scale bar [F7, 65% NO].

## Dispatch 2: The Instrument Stopped Updating

The `public-apis` list — the commons' beloved front door since 2016 — got exactly one commit in 2030: a README banner from a returning former maintainer, warning that the link data is frozen as of 2026 [F1, 60%]. One banner commit is a pulse, not a revival. But a pulse was all the forecast required.

Here is the quietly strange consequence. The frozen list still reports what it reported in 2026: 1,672 entries, 46.9% of them keyless (784 of 1,672) [2026]. Meanwhile the territory under the map moved. Roughly 500 of those 1,672 documentation URLs are dead (1,672 × 0.30 ≈ 502) [F2, ~70% survival], and among the survivors, the Bureau's rot model puts the true keyless share nearer 44.5% — about 519 keyless and 648 keyed entries still answering, of 1,167 alive [F2]. Nobody re-audits the fields of a frozen catalog, so the question "did keyless APIs fall below 30% of the largest community catalog?" resolves NO — not because the world stayed open, but because the instrument stopped updating [F3, 80% NO]. The agent registries, where the life actually is, are vendor-run and keyed from birth; none qualifies as a community catalog, so the title defaults to the lighthouse running on its battery. The map outlived the territory. In 2031 you check the Observatory's live probes for vital signs, and the catalog for history.

## Dispatch 3: The Hollow Categories

The rot is not evenly spread, and the 2026 data told us where it would bite. The keyless half of the catalog was already its least-maintained half: 65 of 784 no-auth entries lacked even HTTPS (8.3%), versus 27 of 888 keyed ones (3.0%) [2026]. The Bureau priced that neglect into the rot model: keyless entries survive at roughly 66%, keyed at 73% [F2].

Apply ~30% mortality to the 2026 category structure [F2] and the damage pools where the shelves were thinnest. The twelve smallest of the catalog's 51 categories — from Events (3 entries) and Patent (4) up to Blockchain (14) — held 97 APIs between them [2026]; about 29 of those die, leaving Events at around two entries and Patent at three. Widen to the 22 categories with twenty entries or fewer — 280 APIs in 2026 — and roughly 84 are gone. No category is *expected* to hit zero (a 3-entry shelf goes fully extinct with probability only about 2.7% under independent rot), but two live entries is extinction as a *choice*: the 2026 advice to "design with a fallback API from day one" is now impossible in a dozen categories, because no fallback is left. The big neighborhoods — Development (148 entries in 2026), Government (101), Games & Comics (98) [2026] — survive recognizably. And the truly open set fares worst of all: the 298 grab-and-go endpoints of 2026 shrink to roughly 167 — about 10% of the original catalog — once rot and re-keying both take their cut [F2 × F5].

The mascots, at least, were spared. PokeAPI, Cat Facts, and kanye.rest never keyed up; they sheltered under a CDN's free agent-shield sponsorship — Project Breakwater, as the program branded itself — rather than betray their identities with a signup form [F5, 55%].

## Dispatch 4: The Humanhood Tax

The keying wave, when it came, was lumpy rather than general — exactly as the Bureau predicted. Four of the twenty Observatory probe endpoints now refuse keyless access [F5, 55%], and it took only two pricing memos: CoinGecko closed its last open paths, finishing the enclosure it began with its 2024 demo key, and one operator's internal document — the Demografix memo, as it's now known — made keys mandatory for Agify, Nationalize, and Genderize in a single decision. One memo, three probes.

> **The other branch [F5 NO, 45%]:** in nearly half of tellings, fewer than three probes key up — CoinGecko still closes, but the Demografix trio keeps its anonymous tier as marketing and the commons holds. That world is gentler at the edges, but it does not escape what follows: the challenges arrive at the infrastructure layer regardless, driven by agent-majority traffic [F4, 93%].

Because here is the cost nobody voted for. With agent traffic credibly reported as the majority of calls at major public APIs [F4, 93%], and per-call payment unavailable as a sorting mechanism [F7, 65% NO], the only sorter left is *identity*: challenges, registered keys, signed-agent credentials [F5, 55%]. Every operator who added a challenge page did it to keep the service free. The sum of those defenses is a commons you must be credentialed to enter.

Consider the kid at the library computer. In 2026 she could `curl` a cat fact with no account anywhere on Earth — an API that asked nothing of her, from a catalog where 46.9% of entries asked nothing of anyone [2026]. In 2031 the endpoint may well still be free, still answering, still sponsored. But between her and the first byte of JSON stands a challenge built for the swarm, and she has no credential kit, no agent, no identity chain. The commons survived as infrastructure. As a *doorway* — the thing that made it a commons — it closed, one well-intentioned defense at a time.

---

## What the Bureau is watching

- **Re-probe the 1,672 URLs in 2027 or 2028** [F2]: observed annual loss above 12% drops central survival to ~60%; below 6% raises it to ~76%.
- **Count moved probes at end-2028** [F5]: two or more already keyed pushes the forecast to ~80%; zero drops it to ~35%.
- **Watch the payment rails' first million** [F7]: any platform reporting ≥1M paid machine transactions per month by end-2028 lifts machine payments from 35% to ~65%.

---

## Register

**Forecasts used (probabilities as registered, 2026-11-29):**

| Tag | Claim | Modal resolution | Probability |
|---|---|---|---|
| F1 | Upstream repo records ≥1 commit in 2030 | YES | 60% |
| F2 | Share of the 1,672 snapshot URLs surviving to 2031 | ~70% central | P(≥60% survive) = 78% |
| F3 | Keyless share of largest maintained catalog falls below 30% | NO | 80% NO (~70% NO given F5-YES) |
| F4 | AI-agent traffic reported as majority of calls at a major public API | YES | 93% |
| F5 | ≥3 of 20 Observatory probes go keyed/paid | YES | 55% |
| F6 | Agent-native protocol GA at a top-10 platform | YES | 96% |
| F7 | Per-call machine payments at production scale | NO | 65% NO (~55% NO given F5-YES) |

**Furniture (invented; no causal weight):** Project Breakwater (the CDN agent-shield program); the returning maintainer (author of the 2030 banner commit); the Demografix memo (the pricing memo behind the Agify-trio keying); the two x402-pilot platforms; the IETF-track MCP-successor working group; the library-computer kid.

**2026 sources (all figures recomputed from raw data before printing):** `lab/prototypes/apis.json` (1,672-API snapshot: 784 no-auth / 731 apiKey / 150 OAuth / 6 X-Mashape-Key / 1 User-Agent; 92 non-HTTPS; 977 CORS-unknown; 51 categories); `lab/menagerie/trials/M-02-api-ecosystem-brief.md` (the 8.3%-vs-3.0% neglect finding; the 298-entry grab-and-go set); `lab/cassandra/FORECASTS-2031.md` (forecasts and correlation structure); `lab/cassandra/ANNO-2031-DOSSIER.md` (derived 2031 quantities and their arithmetic).

*Dispatches are set in the modal world of the Cassandra dossier; derived 2031 numbers (≈502 dead URLs, 66%/73% survival split, ≈167 grab-and-go survivors, ≈$50K pilot GMV) carry their arithmetic in the dossier's load-bearing-numbers table.*

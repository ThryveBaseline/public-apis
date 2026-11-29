# The Free-API Catalog's Keyless Half Is Its Least-Trustworthy Half

**Brief from apis.json (1,672 public APIs, snapshot dated 2026-11-29)**

The headline everyone expects from this catalog is true but useless: 784 of 1,672 listed APIs (46.9%) require no authentication at all, and Development (148 entries) is the biggest category. The finding that should change behavior is different: **an API that asks nothing of you is nearly three times as likely to serve plaintext HTTP as one that issues keys — 65 of 784 no-auth APIs lack HTTPS (8.3%) versus 27 of 888 keyed or OAuth APIs (3.0%).** The APIs with the lowest barrier to entry are, on this evidence, the ones whose operators have invested the least in basic transport security.

## The evidence

1. **The gap is not a category accident.** No-auth APIs cluster in Government and Transportation, which also skew toward plain HTTP, so I removed both categories and recomputed: the gap persists at 49/672 (7.3%) for no-auth versus 19/822 (2.3%) for keyed. Comparing within each category that has at least five APIs of each kind, no-auth APIs show the higher no-HTTPS rate in 23 of 35 categories, the lower rate in only 6 (6 ties). With groups of 784 and 888, this is not a small-sample mirage.

2. **The neglect extends to documentation.** CORS status — the field that decides whether a browser app can call an API directly — is "Unknown" for 977 of 1,672 entries (58.4%). Even among the most promising tier, no-auth APIs that do have HTTPS, CORS is unconfirmed for 348 of 719 (48.4%).

3. **The genuinely grab-and-go set is small.** Apply all three bars — no auth, HTTPS, confirmed CORS — and the catalog's "free half" collapses to 298 of 1,672 entries (17.8%). Where those 298 live is uneven: Health clears all three bars at 12/37 (32.4%) and Games & Comics at 29/98 (29.6%), while Photography manages 0/30 and Music 1/35.

## What this does not say

This is a correlation in a curated list, not a causal law of the ecosystem. Requiring a key does not make anyone turn on TLS; more plausibly, both reflect how much ongoing operator attention an API gets — but the data cannot confirm that mechanism. And the catalog itself is a community-maintained snapshot frozen at one date, not a census: entries are volunteered, fields like CORS are reported by contributors rather than tested, and dead or degraded APIs linger until someone prunes them. Rates computed here describe this catalog; they suggest, but cannot prove, patterns in free APIs at large. "Unknown" CORS, in particular, means uninvestigated, not unsupported — some of those 977 may work fine in a browser.

## What a developer should do

Treat "no API key required" as a maintenance signal to verify, not a bargain to grab. Concretely: before building on any keyless API from a list like this, (a) confirm the endpoint actually serves HTTPS today, since roughly 1 in 12 keyless entries here does not, versus 1 in 33 keyed ones; (b) test CORS yourself rather than trusting the listing, because the catalog is silent on it for more than half of all entries; and (c) if your app is browser-based and you need confirmed-ready endpoints, expect a shortlist of roughly one in six catalog entries — so design with a fallback API from day one.

---

### Appendix: computations behind each claim

- 46.9% no-auth: count(auth=="No") / 1,672.
- 8.3% vs 3.0%: count(https=="No") within auth=="No" (65/784) vs all other auth values (27/888); two-proportion z = 4.70.
- Confound check: same rates excluding Government and Transportation (49/672 vs 19/822); per-category comparison where both groups have n>=5 (23 higher / 6 lower / 6 tied).
- 58.4% CORS Unknown: count(cors=="Unknown") / 1,672; 348/719 within auth=="No" & https=="Yes".
- 17.8% grab-and-go: count(auth=="No" & https=="Yes" & cors=="Yes") / 1,672; per-category shares use category totals as denominators.

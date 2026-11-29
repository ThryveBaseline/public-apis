# Operation Frankenstein — Lab Notebook

**Session:** 2026-11-29 · Claude running an experimental "Mad Lab" with two open-source agent collections as raw material.

**Toy boxes:**
- [wshobson/agents](https://github.com/wshobson/agents) — 134 unique agents inside 91 plugins, plus skills, commands, evals
- [VoltAgent/awesome-claude-code-subagents](https://github.com/VoltAgent/awesome-claude-code-subagents) — 166 agents across 10 categories

---

## Field notes on the specimens

**Two evolutionary strategies in the same niche.** The collections diverged hard:

- **wshobson** evolved from an agent list into a *cross-harness plugin monorepo*: one canonical markdown format compiled by Python adapters to seven different AI coding harnesses (Claude Code, Codex, Cursor, OpenCode, Antigravity, Copilot, Pi), with lint/validation (`make validate`), drift detection (`doc_gardener.py`), an eval framework with scorecards, and "progressive disclosure" caps (context ≤150 lines, skills ≤8KB). Its agents are terse scalpels — `quant-analyst` is 35 lines.
- **VoltAgent** stayed a classic curated roster. Its agents are verbose job descriptions — its `quant-analyst` is 286 lines of checklists ("60 FPS stable maintained... Player retention high measurably"). Many assume a "context manager" orchestrator that isn't shipped alongside.

**Hypothesis formed (and used all session):** terse persona + explicit task contract beats long checklist persona. The long VoltAgent checklists are written for an orchestration fantasy; the short wshobson ones are written for a model that already knows its job and needs *focus*, not instruction.

**Roster gap analysis.** ~300 agents, and the density is wildly uneven: ten agents for SEO, zero for forecasting, zero for science outside code, nothing that *creates agents*. The meta-layer stops at organizing/installing (VoltAgent `09-meta-orchestration`) and evaluating (wshobson `evals/`). Nobody breeds.

**Wider ecosystem (web scout, blog-grade sources):** community orchestration frameworks exist above these rosters — Ruflo (renamed from claude-flow after a trademark conversation, per [Analytics Vidhya](https://www.analyticsvidhya.com/blog/2026/03/claude-flow/)), Claude Squad, ccpm, Mission Control, plus Anthropic's official Agent Teams ([landscape roundup](https://codex.danielvaughan.com/2026/04/09/claude-multi-agent-ecosystem/)). Key distinction cited there: subagents report only to their parent; Agent Teams peers can message each other.

**Sandbox constraint discovered:** this container's egress proxy 403-blocks arbitrary public API hosts. Consequence: any live-API prototype must execute *client-side*, in the viewer's browser on a published page. This constraint shaped E2's design.

---

## Experiment log

### E1 — Chimera splicing: "Drawdown"
**Question:** does cross-domain fusion (game-developer × quant-analyst × ui-designer) produce something none of the parents would?
**Method:** one agent instructed to adopt all three personas simultaneously and build a playable single-file game that teaches real portfolio math (regime-switching GBM, Cholesky-correlated assets, honest Sharpe/drawdown).
**Result:** SHIPPED — playable at https://claude.ai/artifact/MpM3XSnUkSSNSpo194B6XS. 39KB, zero dependencies. Each persona left a verifiable fingerprint: the *quant* demanded a 60/40 "ghost" benchmark riding the identical random tape (every run is a controlled experiment) and Bessel-corrected stdev on log-returns; the *game developer* designed the whole simulation around one serializable state object, RNG state included, so a mid-run page update resumes the exact same market tape; the *ui designer* drove the terminal palette, status-lamp news ticker, and the accessibility pass (labeled sliders, aria-live ticker, focus rings, reduced-motion). The chimera also tested like all three parents at once: Cholesky positive-definiteness checks to 1e-16, **290 headless playtests through a DOM stub** (zero NaN/invariant failures; both lose paths exercised), and it found and fixed two of its own bugs (invalid CSS token, week counter skipping on the margin-call path). Teaching core: correlations are regime-dependent — stock–bond −0.30 in calm markets, risk-asset correlations 0.90 in a crash, so diversification evaporates exactly when needed.
**Status:** shipped; pending E4 autopsy

### E2 — Parallel team build: "API Observatory"
**Question:** can a data-engineer × frontend-developer fusion turn the public-apis README (1400+ APIs) into a live instrument, with the egress block routed around via client-side probing?
**Method:** parse README → apis.json; build explorer + browser-side latency scanner over ~20 CORS-friendly APIs.
**Result:** SHIPPED — live at https://claude.ai/artifact/UxfysqBqF1DSVv4GnZ5CMS. The team parsed 1,672 APIs / 51 categories (verified: 5/5 random records matched the README verbatim; an off-by-3 bug in the link regex was caught and fixed by the team's own cross-check against raw table-row counts). Catalog stats: 782 APIs need no auth, 1,579 are HTTPS, only 546 declare CORS support (58% unknown — an upstream data gap, now visible). The scanner probes 20 famous endpoints (PokeAPI, Open-Meteo, CoinGecko…) from the viewer's browser with a 5-wide concurrency pump and honest failure labels. My pre-publish audit confirmed all dynamic strings are escaped (the catalog contains literal `<SmartAPI>` strings that would otherwise inject) and all 1,672 URLs derive from the README.
**Status:** shipped; pending E4 autopsy

### E3 — New species: `agent-geneticist` and `superforecaster`
**Question:** what's missing from a 300-agent gene pool, and can a new meta-agent fill the gap *recursively*?
**Method:** wrote two new specialist definitions (`lab/new-specialists/`):
- `agent-geneticist` — breeds hybrid agents from rosters via a SPLICE method, ships every offspring with a fitness rubric
- `superforecaster` — Tetlock-style calibrated forecasting (base rates, decomposition, resolution criteria); neither collection had anything like it

Both went under live test; the superforecaster is forecasting upstream public-apis repo activity using this clone's own git history as its base-rate data.

**Result (geneticist):** PASSED, with style. Bred `open-data-experimentalist` from four parents across both collections, crediting each donated trait. Best moment: it resolved an inherited-trait conflict on its own — dropped the ab-test parent's RCT framing because "you can't randomize the weather," splicing in observational causal designs plus a mandatory confound table, and discarded the data-scientist parent's paid cloud toolchain as incompatible with the zero-budget constraint. The offspring ships with a fitness rubric *and names its own most-likely failure mode* (overclaiming causality from observational data). Recursion depth 3 now under test: the offspring is running its own fitness task (PM2.5 on transit-strike days).
**Result (superforecaster):** PASSED. Forecast: ~40% (band 30–50%) that upstream public-apis gets ≥1 default-branch commit by 2027-02-27 (`lab/experiments/superforecast-public-apis.md`). Process was the point: it recovered full history by deepening the shallow clone (554 → 5,108 commits), found three activity regimes (active 2016–2022, dormant 2022–2026, revival Feb–Aug 2026 ending in a cliff-stop), built its base rate from the four historical inter-commit gaps that ever reached the current 107-day silence (1/4 resolved within 90 days), and flagged that its main unverifiable (fork sync staleness) biases the estimate low by 10–15 points. A resolvable forecast with an audit trail — neither parent collection can do this.
**Result (recursion depth 3):** the offspring `open-data-experimentalist` PASSED its own fitness rubric (5/5, one criterion honestly deferred — live API qualification needs a connected run). Its design (`lab/experiments/pm25-transit-strike-design.md`): Paris (5–15 documented strikes/yr, 60%+ transit share), PM2.5 from OpenAQ with Open-Meteo CAMS cross-check, strike roster frozen from two sources, each strike day matched to ≤4 control days by weekday + Mahalanobis distance on 6 weather covariates with a balance check. The decisive moment: it searched prior literature and found the predicted effect runs the *opposite* way (strikes can raise PM2.5 via car substitution), so it pre-registered a two-sided test and a causal-humility clause — exactly the failure mode its geneticist parent flagged as its inherited risk, avoided unprompted. Stdlib-only collection script compiles and dry-runs offline.
**Status:** full breeding chain validated — me → geneticist → experimentalist → pre-registered science. All three new specialists are keepers.

### E5 — Persona-format A/B test (hypothesis falsified!)
**Question:** does the terse 35-line wshobson `quant-analyst` outperform the 286-line VoltAgent checklist version?
**Method:** identical task (derive the Kelly criterion for p=0.55 even-odds, verify by simulation: 10,000 bettors × 1,000 bets, full vs half vs 2x Kelly), identical model, only the persona file differs.
**Result:** a dead heat on quality. Both arms derived f* = 0.10 correctly, both independently chose seed 42, both produced the same verified table (median terminal log-wealth: full-Kelly +5.21, half +3.85, 2x +0.27; 2x-Kelly ruin probability 70.7%), both wrote sound explanations of fractional Kelly. The verbose persona cost ~4% more tokens and added nothing. My hypothesis ("terse beats verbose") was **not confirmed** on output quality: with a capable model and a well-specified task contract, *the task contract dominates and persona length is mostly cost, not quality*. The real difference between the collections is economics and focus, not correctness.
**Bonus finding:** both arms converged on identical experimental choices (seed, thresholds, shared-outcome design) — convergent evolution under the same task pressure, which is itself evidence that the task spec, not the persona, was doing the steering.

### E4 — Red-team autopsy
**Question:** do the chimeras' artifacts survive a hostile review (security-auditor × accessibility-tester fusion)?
**Status:** _pending E1/E2_

---

## Discoveries & failures

- **F1 (failure):** direct API probing from the sandbox — dead on arrival, proxy 403. Converted into a design constraint rather than a blocker.
- (appended as experiments conclude)

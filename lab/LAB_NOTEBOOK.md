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
**Status:** _running_

### E2 — Parallel team build: "API Observatory"
**Question:** can a data-engineer × frontend-developer fusion turn the public-apis README (1400+ APIs) into a live instrument, with the egress block routed around via client-side probing?
**Method:** parse README → apis.json; build explorer + browser-side latency scanner over ~20 CORS-friendly APIs.
**Status:** _running_

### E3 — New species: `agent-geneticist` and `superforecaster`
**Question:** what's missing from a 300-agent gene pool, and can a new meta-agent fill the gap *recursively*?
**Method:** wrote two new specialist definitions (`lab/new-specialists/`):
- `agent-geneticist` — breeds hybrid agents from rosters via a SPLICE method, ships every offspring with a fitness rubric
- `superforecaster` — Tetlock-style calibrated forecasting (base rates, decomposition, resolution criteria); neither collection had anything like it

Both are under live test: the geneticist is breeding an offspring for "citizen science using only public APIs"; the superforecaster is forecasting upstream public-apis repo activity using this clone's own git history as its base-rate data.
**Status:** _running_

### E4 — Red-team autopsy
**Question:** do the chimeras' artifacts survive a hostile review (security-auditor × accessibility-tester fusion)?
**Status:** _pending E1/E2_

---

## Discoveries & failures

- **F1 (failure):** direct API probing from the sandbox — dead on arrival, proxy 403. Converted into a design constraint rather than a blocker.
- (appended as experiments conclude)

# Requisition: The Frankenstein Laboratory

Drafted 2026-11-29, at the close of Operation Frankenstein, in answer to: "Let's give you a laboratory. Tell me what you need. Think big."

## 1. A building
- Dedicated repo (suggest `the-frankenstein-lab`), connected to Claude Code. Day one: migrate `lab/` and `.claude/agents/` from this branch; write the founding `CLAUDE.md` constitution.
- A cloud environment with an **allowlisted network** — the highest-value item; today's egress block killed every live experiment. Hosts: OpenAQ, Open-Meteo (archive + AQ), data.gouv.fr, api.github.com, and the ~20 Observatory probe endpoints. Proposed through the normal environment-approval flow from the first session in the new repo.
- Setup script (written and tested in-session): scientific Python; the two gene-pool repos (wshobson/agents, VoltAgent/awesome-claude-code-subagents) cloned as reference.

## 2. A heartbeat (scheduled tasks, created on approval of cadence)
- **Weekly lab shift** (~2h): run the top backlog item, commit results, file the notebook entry.
- **Monthly rot probe**: re-check the 1,672 catalog URLs; log survival. Starts the longitudinal F2 dataset.
- **Quarterly reckoning**: score every open forecast against reality; publish the calibration ledger. First resolution date on the books: upstream-commit forecast, 2027-02-27.

## 3. Budget honesty
Today: ~3.5M tokens across ~25 agents for the entire operation. Heartbeat ≈ one session/week on the owner's subscription. Every experiment preregisters a token budget; the economics-of-cognition program starts by instrumenting the lab itself (cost per verified finding).

## 4. The human wing (owner-supplied)
The audited-fiction calibration study needs 20–50 volunteer readers, ~15 min, twice. The instrument is buildable now: an artifact with a shared database, three randomized reading conditions (forecast tables / plain scenario / audited fiction), probability elicitation, automatic scoring at forecast resolution. Preregistration timestamped by commit hash.

## 5. The tournament floor
Forger-vs-auditor evolution curves (does verification's edge hold across generations?), including **cross-model asymmetry**: forgers and auditors on different base models (Opus/Sonnet/Haiku), so the question matches the one the real world will ask — does checking stay cheaper than counterfeiting when the deceiver outclasses the detector?

## 6. A constitution (founding commit of the new repo)
Sealed keys for every trial; nobody grades their own work; succession only by trial; declared failure modes mandatory; nulls published with the same typography as wins; forgeries confined to labeled test directories; anything touching the world outside the lab (posting, emailing, spending, recruiting) crosses the owner's desk first, always. Enforcement: the calibration-auditor audits the lab's own reports.

## 7. The games bench (standing wing, by charter)
One playable artifact per quarter teaching a true quantitative idea. Slated: **Probability Crimes** (a detective card game on the auditor's four crimes — you judge, the forger deals) and a Drawdown sequel whose market learns the player's habits (teaching adverse selection by inflicting it).

## Not needed
New permissions beyond the environment; money beyond usage; access to anything private. The lab's epistemology is built on being checkable — sandboxing included.

## Opening sequence
1. Owner creates + connects the repo.
2. Start a session there; say "found the lab" → migration, constitution, environment proposals via approval prompts.
3. Owner picks heartbeat cadence.
4. Owner recruits ~30 readers when the calibration instrument ships.

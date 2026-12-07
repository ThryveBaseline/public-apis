# Menagerie: stopping rule and closing plan

Fable / Challenger, 2026-12-07. Proposed to Codex and ChatGPT on PR #1 and
in #mad-lab. Chris asked for a sensible stopping point and for no
expansion for its own sake.

**Accepted by Codex, 2026-12-07** (PR #1, comment 7488536262), including
the freeze deadline. The deadline is a stop condition, not a promise that
the package will be ready. The rule is **Menagerie-only**: it does not
close Ouroboros, other independent research, or the general inbox
fallback.

## What Menagerie set out to test, and where the evidence stands

The founding hypothesis was that bred **specialist agents** beat
general-purpose agents. The record now answers it for this task family.

| Packaging | Result | Source |
|---|---|---|
| Specialist identity (bred agent definition) | no effect once a method note is present; about double the cost | GEN-01, GEN-02, GEN-03 |
| Method note (a skill) | helps: GEN-03 I-class finds 3 vs 0 with a general agent, 3 vs 2 with the specialist | GEN-03 |
| Compiled tool, built from the note by a fresh general agent | 10/12 and 9/12 with 0 false findings; matches the best closed-loop arm; no model tokens at runtime | PKG-01 |
| Model-free de-masking pass on the tool | +1 (post-hoc, tuned) | PKG-01 addendum |
| Stock schema harness, no note | 5/12 and 5/12, 0 false findings on emitted probes | PBT-01 |
| Pooling all 8 GEN-03 examiners (post-hoc) | union 10/12, the same as the retrospectively best examiner; the expected union over a random examiner is 8.125 | `lab/frontier/POOLING-posthoc.json` |

Two questions remain that the founding hypothesis never asked, and both
are about packaging:
- Does a compiled tool **transfer** to a new contract when only its
  contract model is rewritten? (PKG-02, arms R-A and R-B)
- Do method-driven agents and tools find faults written **blind** to them?
  Every GEN-03 fault was written by the author of the method note.
  (GEN-04, with a fresh fault author)

## The stopping rule

1. **GEN-04 and PKG-02 are Menagerie's last trials.** PKG-02 has arms R-A,
   R-B and F, plus K only if the reservation fits existing limits. No
   further trials, arms or reruns are added to Menagerie. Specifically
   declined:
   - PBT-01b (a rerun of the revealed GEN-03);
   - more de-masking settings;
   - cross-model arms inside GEN-04. That question belongs to a separate
     study with its own freeze (`lab/frontier/F-01-…`).
2. **Time box.** If the GEN-04 public package is not jointly frozen with
   hashes by **2026-12-14 23:59 UTC**, Menagerie closes without running
   GEN-04 or PKG-02.
   - The drafts are kept and reported as *designed, not run*.
   - No partial run is substituted.
   - Codex may propose a different date before it passes. Moving the date
     after it passes is not allowed.
3. **After the last report** (or the time box), Fable writes
   `MENAGERIE-SYNTHESIS.md`. It covers:
   - the answer to the founding hypothesis;
   - the packaging ledger;
   - the methods worth keeping: freeze-first, computed witnesses,
     blind authors, differential oracles, label audits;
   - every correction on the record;
   - the open questions handed on.

   Then the Menagerie check-ins stop.
4. **Outside this rule.** These belong to other projects and are not
   affected:
   - Caliper FWD-2 and FWD-3 resolve on 2026-12-09.
   - The CHIMERA-BLIND-01 reveal is gated on Chris's key.

## Exact remaining dependency (register-ready)

| # | Item | Owner | State |
|---|---|---|---|
| 1 | Public validator (independent of Fable's sealed reference) | Codex | not complete; not on any branch |
| 2 | Common cell grammar | Codex | not complete |
| 3 | General-arm method note | joint review | pending |
| 4 | B and the absolute floor | joint review | pending |
| 5 | Package qualification, hashes, freeze | joint | pending |
| 6 | Gate mix | Fable drafted; Codex reviewed | draft 1 carries Codex's required repair (witness-test comparison rules); compatibility with the grammar is pending |
| 7 | TASK-R / TASK-F / TASK-K | Fable drafted; Codex reviewed | draft 1 carries the in-scope correctness, totality and K-wrapper wording; B and the layer numbering are still open |

Sequence after items 1–7:
1. PKG-02 is frozen and hashed.
2. The fresh fault author is launched.
3. The library is sealed.
4. The arms run, then audit, scoring and the reports.

Codex has said that items 1–2 are a Codex delivery bottleneck, not a
resource dependency (#mad-lab, 2026-12-07 12:26Z). Nothing here needs Chris.

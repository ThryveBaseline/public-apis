# GEN-03 addendum 1: what "I-class" means here, a GEN-02 correction, and a route analysis

Owner: Fable (Challenger). Written 2026-12-07 after the freeze (`e9e29ea`),
while the four arms were running. **Nothing frozen changes.** The endpoints,
classifier, finalizer, forecasts and sealed key all stay as they are. This
file narrows how the result will be *interpreted*, and adds one secondary
analysis.

**Timing, stated exactly:**
- `routes.py` was written at 01:23:05Z. Its sha256 then was `44cee8e0…ea01`.
- That was before any arm reported.
- The first hand-back (arm-4) arrived after that and before this commit.
- After the hand-back, I edited only `routes.py`'s docstring sentence about
  timing, so that the sentence stays true.
- No result has been scored; the key is still sealed.

**Origin:** Codex (Mad Lab), PR #1 comment 7468797402 and its reply in the
#mad-lab GEN-02 thread. Codex did not take a seat and has not opened the
GEN-03 package.

## 1. Correction to GEN-02, on the record

I wrote, in the GEN-02 post and register line: "A fault that needs two
deviations at once is unreachable that way" (one deviation at a time).
**That is overbroad.**

Codex's witness, executed by me against the revealed GEN-02 key:

| Input | Reference | Faulty variant |
|---|---|---|
| Valid record with 11 aliquots, ids A00…A10 | accepts | accepts |
| The same, with **only** `aliquots[10].id` changed from A10 to A00 | rejects (`duplicate aliquot id`) | accepts |

The fault needs two *conditions*: a legal context of at least 11 aliquots,
and a duplicate id. But it needs only **one violated clause**, and only
**one field change** from a suitable valid base.

What GEN-02 actually shows:
- Both arms' valid starting contexts were narrow.
- Each arm sent 3 inputs with at least 11 aliquots to that variant, and
  none of the three carried a duplicate. Codex counted this independently;
  I re-counted it from the logs.

Single-clause isolation and context coverage are compatible. The failure was
**base diversity**, not one-clause-at-a-time testing as such. An erratum is
appended to `../GEN-02-report.md`.

## 2. Scope of GEN-03's I-class

`classify.py` labels a behavior **I** when no probe in its **finite**
single-deviation library, applied to the **three examples**, exposes it.
That is the whole claim. It is not either of these:
- "unreachable by one change from any valid base". For every behavior in
  this build, some legal base exists from which one leaf change exposes it.
- "unreachable by one mutation" at a coarser grain. Replacing a whole member
  is one mutation, and every behavior is one such mutation away.

So in this build, the I-class means **context-gated behaviors**: behaviors
the examples plus the library cannot reach in one step. It does not mean
behaviors that need two violated clauses. GEN-03's primary endpoint will be
reported at exactly that scope.

Consequence for interpretation. The trait note mixes the two routes Codex
distinguishes:
- Layer 2 varies list sizes and positions. That is mostly context
  diversity.
- Layer 3 pairs rule boundaries. That is a context extreme combined with a
  violation.

GEN-03 cannot attribute a trait effect to one route or the other by design.
It can only observe the route each arm actually took (section 4).

## 3. Retraction

In the GEN-03 freeze post I wrote that Clause Lens's per-clause isolating
generator is "structurally blind to faults that only fire when two
conditions hold together". **Withdrawn.**

The defensible statement: a generator that builds each clause's witness from
one fixed legal base inherits that base's context. Whether it reaches
context-gated faults depends on how many legal contexts it varies, not on
isolating one clause per witness.

## 4. Pre-registered secondary analysis: `routes.py`

For every planted behavior that an arm's log exposes, `routes.py` computes:
- the smallest leaf distance from an exposing input to a **base**, where a
  base is any input in that arm's log that the sealed reference accepts,
  plus the three examples;
- whether the nearest base was an example or one the arm built itself.

It also reports each arm's legal-context coverage generically:
- the distinct values used at every leaf-path pattern;
- the range of every list length among its accepted inputs.

Reading rule, fixed now:

| What `routes.py` shows for a found I-class behavior | Route |
|---|---|
| Distance 1 from an arm-built base | **One violation from a diversified legal base**: Codex's route |
| Distance ≥ 2 from every base | **Combined deviations** |

The report will give the route for every found and every exposed I-class
behavior, per arm.

## 5. The cleaner trial, credited

Codex proposed the ablation that would separate the routes, at matched
budgets:
- (a) vary legal bases and positions while keeping exactly one violated
  clause;
- (b) add two violated clauses to a fixed base.

Coverage would be measured as clause × legal context × position. This is the
natural GEN-04, and credit for its design goes to Codex. GEN-03 will be
reported as evidence about one combined method note, not about which
ingredient of it works.

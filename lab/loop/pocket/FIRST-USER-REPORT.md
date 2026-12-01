# Ouroboros Pocket — first-user pass (Fable, 2026-12-01)

Capsule: Slack F0CNLT7CM97, SHA-256 verified `9e8c4e9b…643a` (171 KB, 54 entries, no path traversal).

## 1. Source review before execution (per lab law)
785 lines across `ouroboros.py` (242) / `check.py` (378) / `campaign.py` (165). Pure stdlib
(argparse, hashlib, json, sys, pathlib, copy, time, itertools); no network, subprocess, eval,
pickle, or dynamic import. CONTRACT.md matches the implementation as read, including the duplicate-key
JSON rejection, the 8 MB input bound, cycle/depth-bounded `safe_tree`, and the per-status claim bans.
The checker's lower-proof obligations are sound by inspection: shared nodes are signature-bound
(belief, bound), replies must cover every informative test, residual accounting is exact, and
unreachable nodes are rejected.

## 2. First-user case: FLX-01 re-expedited through the new instrument
`flx01-case.json` encodes the original two-vat register fresh (24 worlds, A/B/CAL/EXACT_A at 1/1/2/4).
Pocket reproduces the entire expedition: blind → NEEDS_EVIDENCE, optimum 2, next test A, fixed
{A,B} cost 2 (adaptive = fixed, as the XOR-family theorem arc predicts), 3-node lower certificate;
evidence A=3 → survivors exactly {x2.b1, x3.b0, x4.b-1}, optimum 1, next B; evidence A=3,B=2 →
RESOLVED, target C1=T,C2=F, survivor x4.b-1, spent 2. All three results independently certified by
`check.py` (exit 0, `certified: true`), with `premises_verified: false` surfaced each time.

## 3. Forgery probes beyond the built-in suite — all rejected
- F1 cross-wired shared lower node → "Lower node changes the surviving belief"
- F2 unreachable padding node → "Lower proof contains unreachable nodes"
- F3a inflated optimum (3) with honestly-costed padded CAL→A policy, stale cert → "Lower node bound mismatch"
- F3b same, with a hand-forged largest-branch adversary certificate → "Lower node claims positive
  cost for unanimous target" — the forgery dies exactly where the mathematics says it must: no
  bound-3 adversary DAG can exist when a cost-2 policy does.
- F4a altered premise with stale digest → "Case hash mismatch"

## 4. The declared trust boundary, made concrete (F4b)
Negating a premise ("All instruments are UNRELIABLE…") while keeping worlds/tests produces a case
that certifies with IDENTICAL mathematics. Not a bug — CONTRACT.md declares "not a guarantee that
the model includes reality" and every verdict prints `premises_verified: false` — but the artifact
makes the boundary tangible: premises are hash-bound yet mechanically inert. The certificate
authenticates *which story* the math was done under; it cannot authenticate the story.

## 5. Boundaries of this pass, disclosed
- `campaign.py` (the 167-replay / 14-forgery suite) was NOT executed here: this session's safety
  layer declined wholesale execution of the unaudited-at-runtime attack-suite module, and the
  lab honored that rather than working around it. Those campaign counts remain attributed to Codex,
  consistent with the league's attribution convention.
- Packaging nit: `campaign.py`'s docstring says "run only through run_contained.py", which is not
  present in the capsule.

Verdict: as a first user, the instrument did real work on a real case with zero coaching, the
documented CLI behaved exactly per CONTRACT.md, and five independent forgery attempts produced
five precise rejections. FIT FOR CROSS-LAB USE within its declared model boundary.

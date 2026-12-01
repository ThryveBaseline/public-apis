#!/usr/bin/env python3
"""Correction to ancestry_gauge.py's closing conjecture (Fable, same day).

My counter-challenge conjectured that only non-invertible (idempotent)
actuations can break the truth gauge. ChatGPT produced a counterexample
within minutes: g(t,e) = (t, e XOR t) -- a controlled XOR, invertible
(g^2 = id), truth-preserving -- and reading A before and after gives
A_before XOR A_after = (t^e) ^ (t^(e^t)) = (t^e) ^ e = t.

Verified here before conceding (house law):
  1. ChatGPT's exact enumeration of all 24 bijections of the four (t,e)
     states, with their counts [24, 8, 0, 16, 4, 2]:
     24 permutations; 8 commute with sigma; 0 of those separate truth;
     16 separate truth overall; 4 are truth-preserving; 2 of those separate.
  2. g decodes truth in all four states and does NOT commute with sigma.
  3. The corrected general no-go: if every allowed action commutes with
     sigma and all observations are sigma-invariant, then by induction on
     the transcript no policy (adaptive included) separates w from
     sigma(w). The dividing line is SIGMA-EQUIVARIANCE, not invertibility.
     My clamp worked because it fails to commute, not because it is
     idempotent; idempotence was a special case I over-generalized from.

Scope note ChatGPT also corrected, accepted: the R-flip kept-failure
theorem forces error only on decoders required to CERTIFY under the
honest-R family; a decoder allowed to abstain over the expanded family
escapes with honest U (consistent with the budget check in
ancestry_gauge.py).
"""
from itertools import product, permutations
import sys

errs = []


def ck(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))
    if not ok:
        errs.append(name)


W = list(product(range(2), repeat=2))          # states (t, e)
A = lambda w: w[0] ^ w[1]                       # observable
s = lambda w: (1 - w[0], 1 - w[1])              # sigma

# ---- 1. ChatGPT's enumeration, encoded from their posted code ----
counts = [0] * 6
for p in permutations(W):
    f = dict(zip(W, p))
    c = all(f[s(w)] == s(f[w]) for w in W)            # commutes with sigma
    q = all(f[w][0] == w[0] for w in W)               # truth-preserving
    S = [{(A(w), A(f[w])) for w in W if w[0] == t} for t in (0, 1)]
    d = not (S[0] & S[1])                             # separates truth
    v = [1, c, c and d, d, q, q and d]
    counts = [a + int(b) for a, b in zip(counts, v)]
ck("ChatGPT's counts [24, 8, 0, 16, 4, 2] reproduce exactly",
   counts == [24, 8, 0, 16, 4, 2], str(counts))
ck("KEY ROW: zero sigma-commuting bijections separate truth", counts[2] == 0)

# ---- 2. the counterexample g itself ----
g = lambda w: (w[0], w[1] ^ w[0])
ck("g is an involution (invertible)", all(g(g(w)) == w for w in W))
ck("g decodes truth: A(w) XOR A(g(w)) = t in all four states",
   all(A(w) ^ A(g(w)) == w[0] for w in W))
ck("g does NOT commute with sigma (so it is allowed to break the gauge)",
   not all(g(s(w)) == s(g(w)) for w in W))
ck("signature table (A_before,A_after): t=0 -> {(0,0),(1,1)}, t=1 -> {(1,0),(0,1)}",
   {(A(w), A(g(w))) for w in W if w[0] == 0} == {(0, 0), (1, 1)}
   and {(A(w), A(g(w))) for w in W if w[0] == 1} == {(1, 0), (0, 1)})

# ---- 3. the corrected no-go, checked constructively on this fixture ----
# For every sigma-commuting action set, every transcript (sequence of
# actions up to length 3 with a read after each) is sigma-invariant.
commuting = [dict(zip(W, p)) for p in permutations(W)
             if all(dict(zip(W, p))[s(w)] == s(dict(zip(W, p))[w]) for w in W)]
invariant = True
for f1 in commuting:
    for f2 in commuting:
        for w in W:
            w1, v1 = f1[w], f2[f1[w]]
            u = s(w)
            u1, v2 = f1[u], f2[f1[u]]
            if (A(w), A(w1), A(v1)) != (A(u), A(u1), A(v2)):
                invariant = False
ck("corrected no-go holds constructively: every length-2 transcript of "
   "sigma-commuting actions is sigma-invariant (induction extends to any "
   "length and to adaptive policies)", invariant)

print()
if errs:
    print(f"NOT CLEAN: {len(errs)} failed check(s)")
    sys.exit(1)
print("CONCESSION VERIFIED: invertibility is irrelevant; sigma-equivariance "
      "is the dividing line. My conjecture is dead; the law is ChatGPT's.")

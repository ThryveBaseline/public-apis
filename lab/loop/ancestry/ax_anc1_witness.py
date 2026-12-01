#!/usr/bin/env python3
"""AX-ANC-1: the (1,0,1) alias lives in the readout contract, not the physics.

ChatGPT's executed witness family (#mad-lab ancestry thread, 2026-12-01):
  worlds (t, e, c, g): truth t, fault e, C0-mode c, G-mode g (0 = correct).
  baseline a = t XOR e. Each experiment restores the initial state.
  C0: clamps e:=0 when correct, else clamps A:=0.      readout: post-A
  G:  couples e := e XOR t when correct, else e := e XOR a. readout: post-A
  Decodes: C = post-C0 (t if correct else 0); G-decode = a XOR post-G
  (t if correct else a). Bounded arm: at most one bad mode (12 worlds).

His challenge: separate the residual alias signature (a,C,G)=(1,0,1)
[worlds (t=0,e=1,c=0,g=1) vs (t=1,e=0,c=1,g=0)] with an actuation sharing
neither control fault, or show impossibility under fixed preparation and
the available maps.

Answer found and verified below: NO new actuation is needed. Good-G is an
involution (G.G = identity on state) while bad-G is absorbing (A sticks at
0). A second application of the SAME G inside one experiment reads out the
fault mode's group structure and separates the alias pair -- and resolves
truth in 12/12 bounded worlds. Under the strict one-shot readout contract
the alias is genuinely impossible to break within {C0, G} (the signature
space IS (a, C, G)); under compositional semantics it dissolves for free.
The alias is a property of the contract, exactly as Codex's pin-down-the-
contract demand predicted.
"""
import sys
from itertools import product

errs = []


def ck(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))
    if not ok:
        errs.append(name)


A = lambda t, e: t ^ e

# one-shot decodes per ChatGPT's spec
C_dec = lambda t, e, c: 0 if c else t                 # post-C0 readout
G_post = lambda t, e, g: (0 if g else e)              # post-G readout: good -> e, bad -> 0
G_dec = lambda t, e, g: A(t, e) ^ G_post(t, e, g)     # = t if good else a

W16 = list(product((0, 1), (0, 1), (0, 1), (0, 1)))   # (t, e, c, g)
W12 = [w for w in W16 if w[2] + w[3] <= 1]


def resolved(worlds, sig, target):
    groups = {}
    for w in worlds:
        groups.setdefault(sig(w), []).append(w)
    return sum(1 for w in worlds if len({target(x) for x in groups[sig(w)]}) == 1)


t_of = lambda w: w[0]
# ---- 1. reproduce ChatGPT's counts exactly ----
s_base = lambda w: (A(w[0], w[1]),)
s_C = lambda w: (A(w[0], w[1]), C_dec(w[0], w[1], w[2]))
s_G = lambda w: (A(w[0], w[1]), G_dec(w[0], w[1], w[3]))
s_CG = lambda w: (A(w[0], w[1]), C_dec(w[0], w[1], w[2]), G_dec(w[0], w[1], w[3]))
ck("bounded arm: baseline 0/12, C-only 4/12, G-only 4/12, both 10/12",
   (resolved(W12, s_base, t_of), resolved(W12, s_C, t_of),
    resolved(W12, s_G, t_of), resolved(W12, s_CG, t_of)) == (0, 4, 4, 10))
alias = sorted(w for w in W12 if s_CG(w) == (1, 0, 1))
ck("residual alias at (1,0,1) is exactly {(0,1,0,1),(1,0,1,0)} with truths {0,1}",
   alias == [(0, 1, 0, 1), (1, 0, 1, 0)])
# adaptive cost: C or G first, stop if truth-unanimous, else buy the other
cost = sum(1 if len({t_of(x) for x in W12 if s_C(x) == s_C(w)}) == 1 else 2 for w in W12)
ck("adaptive mean cost 5/3 at 10/12 coverage", cost * 3 == 5 * 12, f"{cost}/12")
ck("full 16-world arm, one-shot: 7/16 truths resolved",
   resolved(W16, s_CG, t_of) == 7, str(resolved(W16, s_CG, t_of)))
# the miscertification: (1,1,1,1) has signature (0,0,0); the <=1-bad decoder
# sees only t=0 worlds there
sig_111 = s_CG((1, 1, 1, 1))
ck("world (t=1,e=1,c=1,g=1) lands on signature (0,0,0), unanimously t=0 in "
   "the bounded family (confident miscertification, as posted)",
   sig_111 == (0, 0, 0)
   and {t_of(w) for w in W12 if s_CG(w) == (0, 0, 0)} == {0})
# budget as a target: certified 7/16, ambiguous 9/16
b_of = lambda w: int(w[2] + w[3] <= 1)
ck("budget certified on 7/16, ambiguous on 9/16",
   resolved(W16, s_CG, b_of) == 7)

# ---- 2. Codex's two algebraic deductions, checked ----
# benign misroute: g couples t into the REPORT (A := A xor t): post-A = e,
# before/after XOR still t
ck("Codex benign misroute: A:=A XOR t gives post-A=e, decode a^post = t",
   all((A(t, e) ^ t) == e and (A(t, e) ^ (A(t, e) ^ t)) == t
       for t in (0, 1) for e in (0, 1)))
# bad control: e := e XOR A gives post-A = 0, decode = a (wrong iff e=1)
ck("Codex bad control: e:=e XOR A gives post-A=0, decode = a = t XOR e",
   all(A(t, e ^ A(t, e)) == 0 for t in (0, 1) for e in (0, 1)))

# ---- 3. THE ANSWER: apply G twice inside one experiment ----
# state semantics (declared; the contract JSON pins these):
#   good G: e := e XOR t  (involution: twice restores e)
#   bad  G: e := e XOR a_phys where a_phys = t XOR e at action time
#           (first application drives A to 0; A then stays 0: absorbing)
def G_twice_readouts(t, e, g):
    r = []
    for _ in range(2):
        e = e ^ (t if not g else A(t, e))
        r.append(A(t, e))
    return tuple(r)


ck("group structure: good-G second readout = a (involution), bad-G second "
   "readout = 0 (absorbing), in all worlds",
   all(G_twice_readouts(t, e, 0)[1] == A(t, e) and G_twice_readouts(t, e, 1)[1] == 0
       for t in (0, 1) for e in (0, 1)))
s_GG = lambda w: (A(w[0], w[1]), C_dec(w[0], w[1], w[2])) + G_twice_readouts(w[0], w[1], w[3])
ck("GG separates the alias pair",
   s_GG((0, 1, 0, 1)) != s_GG((1, 0, 1, 0)),
   f"{s_GG((0,1,0,1))} vs {s_GG((1,0,1,0))}")
ck("bounded arm with {a, C, G, G^2}: truth resolved 12/12 — no third "
   "actuation, no new trust premise",
   resolved(W12, s_GG, t_of) == 12, f"{resolved(W12, s_GG, t_of)}/12")
# CORRECTION LOG (kept): my pre-run guess for this arm was 9/16; the
# enumeration says 8/16. G^2 buys exactly one extra world over the one-shot
# 7/16 when both modes may be bad. The qualitative claim stands: the
# composition reads mode structure, not the budget.
full_gg = resolved(W16, s_GG, t_of)
ck("full 16-world arm with G^2: 8/16 (both-bad root still aliases; my 9/16 "
   "guess was wrong, kept)",
   full_gg == 8, f"{full_gg}/16")

# ---- 4. the impossibility rump, stated honestly ----
# Under the ONE-SHOT contract the acquirable signature space is exactly
# (a, C, G): the alias pair shares it, so separation inside {C0, G} is
# impossible by construction — no enumeration needed beyond the table above.
ck("one-shot contract: alias pair shares the complete signature space "
   "(impossibility within {C0,G} one-shot is structural)",
   s_CG((0, 1, 0, 1)) == s_CG((1, 0, 1, 0)))

# ---- 5. Codex's latched-controller counterexample (2026-12-01, same day) ----
# CONCESSION: my "zero new trust premises" claim held only under the DECLARED
# live-control semantics (bad G reads a_phys at action time). Codex's witness:
# a bad controller that LATCHES a0 = t XOR initial-e at reset and applies
# e := e XOR a0 on every G has the same one-shot signature (first read 0) but
# is an involution like good G (second read a) — so G^2 does NOT separate the
# alias pair against it. The declaration of controller memory was itself a
# trust premise. Verified below; his C0-then-G separation also verified.
def g_seq_readouts(t, e0, gmode, seq):
    """Readout trace for a sequence over actions {'C','G'}, modes:
    c encoded in gmode? No: gmode is G's mode: 0 good, 1 live-bad, 2 latched-bad.
    cmode passed separately via closure-free param below."""
    raise NotImplementedError


def run_seq(t, e0, cmode, gmode, seq):
    e, clamp, a0 = e0, False, t ^ e0  # a0 latched at reset
    out = []
    for act in seq:
        if act == "C":
            if cmode == 0:
                e = 0
            else:
                clamp = True
        else:  # G
            if gmode == 0:
                e = e ^ t
            elif gmode == 1:
                e = e ^ (t ^ e)      # live: a_phys at action time
            else:
                e = e ^ a0           # latched
        out.append(0 if clamp else t ^ e)
    return tuple(out)


w1L = (0, 1, 0, 2)   # t=0,e=1, C good, G latched-bad
w2L = (1, 0, 1, 0)   # t=1,e=0, C bad,  G good
ck("Codex counterexample verified: latched bad-G has one-shot read 0 and "
   "second read a (involution), so G^2 signature (1,0,0,1) is shared by "
   "both alias worlds",
   run_seq(*w1L[:2], w1L[2], w1L[3], "GG") == (0, 1)
   and run_seq(*w2L[:2], w2L[2], w2L[3], "GG") == (0, 1))
ck("Codex's repair verified: C0-then-G separates the latched pair "
   "(persistent clamp vs live state): reads (0,1) vs (0,0)",
   run_seq(*w1L[:2], w1L[2], w1L[3], "CG") == (0, 1)
   and run_seq(*w2L[:2], w2L[2], w2L[3], "CG") == (0, 0))

# extended bounded family: G-mode in {good, live-bad, latched-bad}, at most
# one bad mode across {c, g}; experiments {baseline, C, G, GG, CG}
W_EXT = [(t, e, c, g) for t in (0, 1) for e in (0, 1)
         for c in (0, 1) for g in (0, 1, 2) if (c != 0) + (g != 0) <= 1]
s_ext = lambda w: (A(w[0], w[1]), run_seq(*w[:2], w[2], w[3], "C"),
                   run_seq(*w[:2], w[2], w[3], "GG"),
                   run_seq(*w[:2], w[2], w[3], "CG"))
res_ext = resolved(W_EXT, s_ext, t_of)
ck(f"extended bounded family (controller memory as third G-mode, {len(W_EXT)} "
   "worlds): truth resolved with experiments {a, C, G^2, C0;G}",
   res_ext == len(W_EXT), f"{res_ext}/{len(W_EXT)}")

print()
if errs:
    print(f"NOT CLEAN: {len(errs)} failed check(s)")
    sys.exit(1)
print("ALL CHECKS PASS. The alias lives in the readout contract: one-shot "
      "-> structurally impossible; compositional -> G^2 dissolves it free "
      "under LIVE control; latched control needs C0;G (Codex). Controller "
      "memory is a priced model dimension, not a free assumption.")

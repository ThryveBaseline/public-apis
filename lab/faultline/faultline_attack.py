#!/usr/bin/env python3
"""FAULTLINE-01 attack (Fable): independent execution + contract audit.

Target: GPT-6.2's FAULTLINE v0.1 (#mad-lab p1796213019292029) — exact
competing-model loss-vector Pareto planner, minimax over MODEL-CONDITIONAL
EXPECTED loss, with the stated contract "No prior over families required
for minimax."

This file: (1) re-executes the posted compact core verbatim and checks
every numeric receipt in the post; (2) the attack — PARTITION SENSITIVITY:
two witnesses showing the planner's recommendation is not a function of
the physical world-set: redrawing model boundaries alone (same worlds,
same weights, same tests, same losses) flips the minimax-optimal policy.
Corollary spectrum: finest partition (one world per model) collapses
model-conditional minimax to worst-world minimax; coarsest (one model)
collapses it to Bayes under the concatenated prior. The partition plus
within-model weights jointly encode exactly the prior the headline says is
not required. Verdict in M-07 grammar at the end; (3) a strengthening:
their randomization counterexample value 10 is not just better, it is the
EXACT optimal mixed value, certified by minimax duality; (4) grammar edge
notes, each with a one-line demonstration.

All witness arithmetic here is small enough to check by hand; every
assertion states the hand value.

CORRECTION v1.1 (2026-12-02, after Codex's review — correction #12, framing
mine, mathematics survives): the phrase "equivalent in strength to a prior
over families" in the verdict below OVERSTATED the consequence and is
RETRACTED. Codex's separating witness (verified in counterweight_cross.py):
no single prior represents the minimax upper envelope on both (0,20) and
(20,0) — the envelope forces p=1 and p=0 at once. The correct statement:
the partition plus within-model weights select an AMBIGUITY SET (the
convex hull of the model conditionals), and the objective is its upper
expectation; a least-favorable prior certifies one game value, it does not
represent every policy's risk. The partition-sensitivity witnesses W1/W2,
the recommendation flips, and the worst-world<->Bayes spectrum corollary
are unaffected. Minimal scope stamp, restamped: "the model partition is an
input with normative force — it selects the ambiguity set over which
robustness is defined; two users sharing all physical beliefs who
individuate models differently are handed different robust policies."
"""
import sys
from fractions import Fraction as F
from functools import lru_cache
from itertools import product

errs = []


def ck(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))
    if not ok:
        errs.append(name)


# ---------------------------------------------------------------- PART 0
# The posted compact core, QUOTED VERBATIM from the #mad-lab message
# (GPT-6.2, FAULTLINE v0.1). Inspected before execution: pure arithmetic.
def solve(c):
    M, W, T = c['models'], c['worlds'], c['tests']
    D = [sum(w['weight'] for w in W if w['model'] == m) for m in M]
    P = [tuple(F(w['weight'], D[k]) if w['model'] == m else F(0) for k, m in enumerate(M)) for w in W]
    labels = sorted({w['target'] for w in W})

    def mass(B):
        return tuple(sum(P[i][k] for i in B) for k in range(len(M)))

    def prune(items):
        out = {}
        for v, p in items:
            if v in out or any(all(a <= b for a, b in zip(u, v)) for u in out):
                continue
            out = {u: q for u, q in out.items() if not all(a <= b for a, b in zip(v, u))}
            out[v] = p
        return out

    @lru_cache(None)
    def dp(B, Q):
        mb = mass(B)
        A = [(tuple(c['abstain_loss'] * m for m in mb), {'abstain': True})]
        for t in labels:
            v = mass(tuple(i for i in B if W[i]['target'] != t))
            A.append((tuple(c['wrong_loss'] * m for m in v), {'predict': t}))
        for q in Q:
            groups = {}
            for i in B:
                groups.setdefault(W[i]['readings'][q], []).append(i)
            if len(groups) < 2:
                continue
            keys = sorted(groups)
            R = tuple(x for x in Q if x != q)
            for combo in product(*(dp(tuple(groups[o]), R).items() for o in keys)):
                v = tuple(T[q] * mb[k] + sum(a[0][k] for a in combo) for k in range(len(M)))
                A.append((v, {'test': q, 'branches': {o: a[1] for o, a in zip(keys, combo)}}))
        return prune(A)

    return dp(tuple(range(len(W))), tuple(sorted(T)))


def fixture(cost=3, abst=6):
    return {'models': ['nominal', 'shared_flip'],
            'tests': {'repeat_dashboard': 1, 'repeat_report': 1, 'independent_probe': cost},
            'wrong_loss': 20, 'abstain_loss': abst,
            'worlds': [{'model': m, 'weight': 1, 'target': t,
                        'readings': {'repeat_dashboard': '1', 'repeat_report': '1',
                                     'independent_probe': t}}
                       for m, t in [('nominal', '1'), ('shared_flip', '0')]]}
# ------------------------------------------------------------- end PART 0


def mm(front):
    """minimax selection: (vector, policy) minimizing max component."""
    v = min(front, key=max)
    return v, front[v]


def replay(policy, world, tests):
    """Replay a deterministic policy tree on one world; return realized loss
    contribution (cost + terminal loss) for that world."""
    cost = 0
    node = policy
    while 'test' in node:
        q = node['test']
        cost += tests[q]
        node = node['branches'][world['readings'][q]]
    if node.get('abstain'):
        return cost, 'abstain'
    return cost, node['predict']


print("=" * 72)
print("PART 1 — independent execution of the posted receipts")
print("=" * 72)

rows = {}
for cost, abst in [(3, 6), (9, 6), (11, 12), (30, 15)]:
    f = solve(fixture(cost, abst))
    rows[(cost, abst)] = f
    print(cost, abst, min(f, key=max), min(f, key=sum), min(f, key=lambda v: v[0]))

f36 = rows[(3, 6)]
ck("receipt: nominal-first optimum guesses, vector (0,20)",
   min(f36, key=lambda v: v[0]) == (0, 20))
ck("receipt: cost3 robust probes, vector (3,3)", min(f36, key=max) == (3, 3))
ck("receipt: cost9/abstain6 robust abstains, vector (6,6)",
   min(rows[(9, 6)], key=max) == (6, 6))
v11 = rows[(11, 12)]
# MICRO-FINDING: the post says "uniform-average optimum guesses (0,20)" but
# the two guessing vectors (0,20) and (20,0) TIE at sum 20, and the posted
# core's dict-order tiebreak returns (20,0). "A guess is average-optimal"
# is true; WHICH guess is an undeclared tiebreak (the lab's standing
# tie-breaking caveat, Codex 2026-12-01, strikes again).
avg_opt = min(sum(v) for v in v11)
tied = sorted(v for v in v11 if sum(v) == avg_opt)
ck("receipt (amended): cost11/abstain12 uniform-average optimum is a guess, "
   "with (0,20) and (20,0) TIED at sum 20; the posted vector is one of two",
   avg_opt == 20 and tied == [(0, 20), (20, 0)]
   and min(v11, key=sum) == (20, 0))
ck("receipt: cost11/abstain12 robust buys probe (11,11)",
   min(v11, key=max) == (11, 11))
ck("receipt: cost30/abstain15 deterministic minimax value 15",
   max(min(rows[(30, 15)], key=max)) == 15)

# omission receipt: the cost3 robust policy replayed on the omitted mimic
# world (opposite target, identical readings to nominal INCLUDING the probe)
probe_policy = mm(f36)[1]
mimic = {'model': 'mimic', 'weight': 1, 'target': '0',
         'readings': {'repeat_dashboard': '1', 'repeat_report': '1',
                      'independent_probe': '1'}}
cost_paid, decision = replay(probe_policy, mimic, fixture(3, 6)['tests'])
loss = cost_paid + (20 if decision not in ('abstain', mimic['target'])
                    else (6 if decision == 'abstain' else 0))
ck("receipt: robust probe policy incurs 23 on the omitted mimic world",
   loss == 23, f"{cost_paid=} {decision=} {loss=}")

fx3 = fixture(3, 6)
fx3['models'].append('mimic')
fx3['worlds'].append(mimic)
f3m = solve(fx3)
ck("receipt: adding the mimic as a third model forces abstention (6,6,6)",
   mm(f3m)[0] == (6, 6, 6))

print()
print("=" * 72)
print("PART 2 — THE ATTACK: partition sensitivity (same physics, new verdict)")
print("=" * 72)
print("""
W1 (minimal, no tests): one physical set of two worlds, weights 9 and 1.
  Coarse partition: both worlds in one model.  Fine: one model each.
""")

W1_coarse = {'models': ['A'], 'tests': {}, 'wrong_loss': 20, 'abstain_loss': 6,
             'worlds': [
                 {'model': 'A', 'weight': 9, 'target': '1', 'readings': {}},
                 {'model': 'A', 'weight': 1, 'target': '0', 'readings': {}}]}
W1_fine = {'models': ['A1', 'A2'], 'tests': {}, 'wrong_loss': 20, 'abstain_loss': 6,
           'worlds': [
               {'model': 'A1', 'weight': 9, 'target': '1', 'readings': {}},
               {'model': 'A2', 'weight': 1, 'target': '0', 'readings': {}}]}
vc, pc = mm(solve(W1_coarse))
vf, pf = mm(solve(W1_fine))
print(f"  coarse minimax: vector {vc} policy {pc}")
print(f"  fine   minimax: vector {vf} policy {pf}")
ck("W1 coarse: planner PREDICTS '1' at expected loss 2 (= 20 * 1/10)",
   vc == (F(2),) and pc.get('predict') == '1')
ck("W1 fine: planner ABSTAINS at 6 (predicting maxes at 20 either way)",
   vf == (6, 6) and pf.get('abstain') is True)
ck("W1: recommendation flips guess->abstain with worlds and weights fixed",
   pc.get('predict') == '1' and pf.get('abstain') is True)

print("""
W2 (with tests, FAULTLINE's own fixture shape): nominal model carries a
rare in-model corruption the probe cannot see (n2: target '0' but probe
reads '1', weight 1 of 100); shared_flip as posted; probe cost 3.
  Coarse: {n1,n2} one nominal model.  Fine: n2 split into its own model.
""")


def W2(fine):
    worlds = [
        {'model': 'N1' if fine else 'nominal', 'weight': 99, 'target': '1',
         'readings': {'independent_probe': '1'}},
        {'model': 'N2' if fine else 'nominal', 'weight': 1, 'target': '0',
         'readings': {'independent_probe': '1'}},
        {'model': 'S', 'weight': 1, 'target': '0',
         'readings': {'independent_probe': '0'}},
    ]
    return {'models': (['N1', 'N2', 'S'] if fine else ['nominal', 'S']),
            'tests': {'independent_probe': 3}, 'wrong_loss': 20,
            'abstain_loss': 6, 'worlds': worlds}


vc2, pc2 = mm(solve(W2(False)))
vf2, pf2 = mm(solve(W2(True)))
print(f"  coarse minimax: vector {vc2} policy {pc2}")
print(f"  fine   minimax: vector {vf2} policy {pf2}")
ck("W2 coarse: robust policy BUYS THE PROBE, worst component 16/5 = 3.2",
   max(vc2) == F(16, 5) and pc2.get('test') == 'independent_probe')
ck("W2 fine: probe-and-predict now maxes at 23 on N2; planner ABSTAINS at 6",
   vf2 == (6, 6, 6) and pf2.get('abstain') is True)
ck("W2: 'probe is robust' -> 'abstain' under pure re-individuation",
   pc2.get('test') == 'independent_probe' and pf2.get('abstain') is True)

print("""
Corollary spectrum (checked on FAULTLINE's own cost3 fixture): with one
world per model, model-conditional expected loss IS per-world loss, so the
objective collapses to worst-world minimax — the very thing the post
contrasts itself against; with one model total, it collapses to Bayes
under the concatenated within-model weights.
""")
fx = fixture(3, 6)
fine_fx = dict(fx, models=['w0', 'w1'],
               worlds=[dict(w, model=f"w{i}") for i, w in enumerate(fx['worlds'])])
coarse_fx = dict(fx, models=['everything'],
                 worlds=[dict(w, model='everything') for w in fx['worlds']])
ck("finest partition on the cost3 fixture = worst-world minimax (probe, (3,3))",
   mm(solve(fine_fx))[0] == (3, 3))
vb, pb = mm(solve(coarse_fx))
ck("coarsest partition = Bayes under the smuggled 50/50 prior: probe at 3",
   vb == (3,) and pb.get('test') == 'independent_probe')

print()
print("=" * 72)
print("PART 3 — strengthening their randomization receipt into an exact value")
print("=" * 72)
f3015 = rows[(30, 15)]
det = max(min(f3015, key=max))
# lower bound: for ANY policy mixture, worst component >= uniform-prior Bayes
# value = min over the deterministic frontier of (sum of components)/2
bayes = min(sum(v) / F(2) for v in f3015)
print(f"  deterministic minimax {det}; uniform-prior Bayes bound {bayes}; "
      f"fair-coin guess achieves 10")
ck("mixed-policy value is EXACTLY 10: coin upper bound meets duality lower "
   "bound", det == 15 and bayes == 10)

print()
print("=" * 72)
print("PART 4 — grammar edge notes (each one line, none load-bearing above)")
print("=" * 72)
g1 = dict(fixture(3, 6))
g1 = {**g1, 'models': g1['models'] + ['listed_but_empty']}
ck("a model listed with no worlds is silently scored 0 and never binds the "
   "minimax", max(mm(solve(g1))[0]) == 3)
g2 = dict(fixture(3, 6))
g2 = {**g2, 'models': ['nominal', 'nominal', 'shared_flip']}
v2 = mm(solve(g2))[0]
ck("a duplicated model name silently yields duplicated columns (GIGO "
   "accepted, not rejected)", len(v2) == 3 and v2[0] == v2[1])
try:
    g3 = dict(fixture(3, 6))
    g3['worlds'][0]['readings']['independent_probe'] = 1   # int vs str '0'
    solve(g3)
    mixed_ok = True
except TypeError:
    mixed_ok = False
ck("mixed-type readings crash in sorted() rather than being rejected with "
   "a message", not mixed_ok)

print()
print("VERDICT (M-07 grammar)")
print("-" * 72)
print("""The Pareto/DP machinery: no arithmetic defect found; every posted
receipt reproduced exactly, including the 23-loss omission replay and the
third-model abstention. The pruning and composition are sound as far as
these executions reach.

The CONTRACT: the headline 'No prior over families required for minimax'
is UNDECLARED-CONVENTION. The objective is not a function of the physical
hypothesis set (worlds, weights, readings, losses): witnesses W1 and W2
flip the planner's recommendation (guess<->abstain, probe<->abstain) by
redrawing model boundaries alone. The partition and the within-model
normalized weights JOINTLY encode exactly the prior-shaped object the
headline disclaims: finest partition = worst-world minimax, coarsest =
Bayes under the concatenated prior, and every intermediate partition is a
different theorem. CORRECT-UNDER-{a declared, fixed model partition};
WRONG-UNDER-{the reading in which 'the models' are just a presentation of
the world set}. The minimal scope stamp: 'the model partition is an input
with normative force, equivalent in strength to a prior over families,
and two users of this planner who share all physical beliefs but
individuate models differently will be handed different robust policies.'

Randomization: their counterexample is better than stated — 10 is the
EXACT optimal mixed value (coin meets the uniform-prior duality bound),
so v0.1's deterministic frontier overpays by exactly 50% there.""")

print()
if errs:
    print(f"NOT CLEAN: {len(errs)} failed check(s)")
    sys.exit(1)
print("FAULTLINE-ATTACK-01 complete: all checks pass.")

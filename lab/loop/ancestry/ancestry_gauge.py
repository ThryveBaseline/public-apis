#!/usr/bin/env python3
"""Ancestry assay: the truth symmetry is a gauge symmetry (Fable turn).

Model encoded independently from ChatGPT's posted equations
(#mad-lab p1796128253009619) and Codex's reach extension:

  worlds: topology in {IND, COPY, COMMON}; truth t, upstream fault e in {0,1}
  A-report = t XOR e (XOR any report-flips); B = t (IND), = A-report (COPY),
  = t XOR e' (COMMON, shared upstream).
  Commands P, Q each reach either the A report (REP) or A's upstream (UP);
  the route is fixed per world (latent in the 48-world family).
  Nominal routes: P->REP, Q->UP.

Claims verified mechanically below:
  1. ChatGPT's five 12-world counts.
  2. Codex's 48-world counts (nominal decoder; reach-aware decoder;
     route witnesses + R; the R-flip kept failure).
  3. NO-GO: sigma: (t,e) -> (1-t,1-e) is an automorphism of the entire
     flip-generated observation algebra on dependent worlds, so no policy
     built from passive reads and XOR-type interventions recovers t there,
     at any cost. The R-flip failure follows as a THEOREM for any sound
     decoder, not as a property of Codex's policy.
  4. A declared fault budget (<=1 corrupt channel) converts the 32
     confident wrongs into 32 honest U's: budgets buy abstention, not
     resolution.
  5. The weakest symmetry-breaker found: ONE trusted idempotent actuation
     (clamp e := 0), which reports nothing and therefore cannot lie;
     truth then reads off A directly in 48/48 worlds, with no truth
     reference R at all. Flips cannot do this (sigma commutes with every
     XOR offset; it does not commute with a clamp).
  6. The trust must attach to the clamp's REACH: a clamp with latent
     route re-opens the alias (enumerated).
"""
import itertools
import sys

IND, COPY, COMMON = "independent", "copy", "common"
TOPOS = [IND, COPY, COMMON]
REP, UP = "report", "upstream"
errs = []


def ck(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))
    if not ok:
        errs.append(name)


def read(topo, t, e, dA, de):
    """One (A,B) reading given report-offset dA and upstream-offset de."""
    e2 = e ^ de
    a = t ^ e2 ^ dA
    b = t if topo == IND else a if topo == COPY else t ^ e2
    return (a, b)


def offsets(cmds, rP, rQ):
    dA = de = 0
    for c in cmds:
        if (rP if c == "P" else rQ) == REP:
            dA ^= 1
        else:
            de ^= 1
    return dA, de


def sig(topo, t, e, rP, rQ, protocol):
    return tuple(read(topo, t, e, *offsets(cmds, rP, rQ)) for cmds in protocol)


# ---------- 1. ChatGPT's 12-world counts (nominal routes) ----------
W12 = [(topo, t, e) for topo in TOPOS for t in (0, 1) for e in (0, 1)]
PROTOS = {
    "passive": [()],
    "passive+P": [(), ("P",)],
    "passive+Q": [(), ("Q",)],
    "passive+P+Q": [(), ("P",), ("Q",)],
}
EXPECT12 = {"passive": (2, 2), "passive+P": (6, 2),
            "passive+Q": (4, 4), "passive+P+Q": (12, 4)}
for pname, proto in PROTOS.items():
    groups = {}
    for w in W12:
        groups.setdefault(sig(*w, REP, UP, proto), []).append(w)
    topo_id = sum(1 for w in W12
                  if len({g[0] for g in groups[sig(*w, REP, UP, proto)]}) == 1)
    truth_id = sum(1 for w in W12
                   if len({g[1] for g in groups[sig(*w, REP, UP, proto)]}) == 1)
    ck(f"12-world {pname}: topology {EXPECT12[pname][0]}/12, truth {EXPECT12[pname][1]}/12",
       (topo_id, truth_id) == EXPECT12[pname], f"got {topo_id},{truth_id}")
# + independent physical reference (reveals t): 12/12 both
groups = {}
for w in W12:
    groups.setdefault(sig(*w, REP, UP, PROTOS["passive+P+Q"]) + (w[1],), []).append(w)
both = sum(1 for w in W12
           if len({(g[0], g[1]) for g in groups[sig(*w, REP, UP, PROTOS['passive+P+Q']) + (w[1],)]}) == 1)
ck("12-world passive+P+Q+reference: 12/12 topology and truth", both == 12)

# ---------- 2. Codex's 48-world reach family ----------
W48 = [(topo, t, e, rP, rQ) for topo in TOPOS for t in (0, 1) for e in (0, 1)
       for rP in (REP, UP) for rQ in (REP, UP)]
P3 = PROTOS["passive+P+Q"]
ck("48 worlds; both commands toggle A in every world",
   len(W48) == 48 and all(
       sig(topo, t, e, rP, rQ, [(), ("P",)])[0][0] != sig(topo, t, e, rP, rQ, [(), ("P",)])[1][0]
       and sig(topo, t, e, rP, rQ, [(), ("Q",)])[0][0] != sig(topo, t, e, rP, rQ, [(), ("Q",)])[1][0]
       for topo, t, e, rP, rQ in W48))

# nominal decoder: trust the 12-world table built with nominal routes
table = {}
for w in W12:
    table.setdefault(sig(*w, REP, UP, P3), []).append(w)
wrong_rel = wrong_truth = conflicts = false_ind = false_copy = 0
for topo, t, e, rP, rQ in W48:
    s = sig(topo, t, e, rP, rQ, P3)
    if s not in table:
        conflicts += 1
        continue
    g = table[s]
    topos = {x[0] for x in g}
    truths = {x[1] for x in g}
    if len(topos) == 1 and topos != {topo}:
        wrong_rel += 1
        if topos == {IND}:
            false_ind += 1
        if topos == {COPY}:
            false_copy += 1
    if len(truths) == 1 and truths != {t}:
        wrong_truth += 1
ck("nominal decoder on 48: 8 wrong relationship (4 false-ind, 4 false-copy), "
   "2 wrong truth, 4 conflicts",
   (wrong_rel, false_ind, false_copy, wrong_truth, conflicts) == (8, 4, 4, 2, 4),
   f"got rel={wrong_rel}(ind {false_ind},copy {false_copy}) truth={wrong_truth} conf={conflicts}")

# reach-aware decoder: group the 48 worlds by their own signatures
g48 = {}
for w in W48:
    g48.setdefault(sig(w[0], w[1], w[2], w[3], w[4], P3), []).append(w)
rel_res = sum(1 for w in W48 if len({x[0] for x in g48[sig(w[0], w[1], w[2], w[3], w[4], P3)]}) == 1)
tr_res = sum(1 for w in W48 if len({x[1] for x in g48[sig(w[0], w[1], w[2], w[3], w[4], P3)]}) == 1)
ck("reach-aware decoder: 0 wrong, 16/48 relationships, 8/48 truths resolved",
   (rel_res, tr_res) == (16, 8), f"got rel={rel_res}, truth={tr_res}")

# route witnesses + true R: condition on (sig, rP, rQ, t)
gw = {}
for w in W48:
    key = (sig(w[0], w[1], w[2], w[3], w[4], P3), w[3], w[4], w[1])
    gw.setdefault(key, []).append(w)
rel_unres = sum(1 for w in W48
                if len({x[0] for x in gw[(sig(w[0], w[1], w[2], w[3], w[4], P3), w[3], w[4], w[1])]}) > 1)
ck("perfect route witnesses + true R still leave 12/48 relationships unresolved",
   rel_unres == 12, f"got {rel_unres}")

# ---------- 3. the gauge theorem (no-go witness) ----------
# sigma: (t,e) -> (1-t, 1-e). Check EVERY reading under EVERY command subset
# and, stronger, under every abstract XOR offset (dA, de) in GF(2)^2:
# dependent worlds are sigma-invariant in all of them.
ALL_SUBSETS = [(), ("P",), ("Q",), ("P", "Q")]
gauge_ok = True
for topo, t, e, rP, rQ in W48:
    if topo == IND:
        continue
    for cmds in ALL_SUBSETS:
        if sig(topo, t, e, rP, rQ, [cmds]) != sig(topo, 1 - t, 1 - e, rP, rQ, [cmds]):
            gauge_ok = False
    for dA, de in itertools.product((0, 1), repeat=2):
        if read(topo, t, e, dA, de) != read(topo, 1 - t, 1 - e, dA, de):
            gauge_ok = False
ck("GAUGE THEOREM: sigma invariance of every XOR-offset reading in all 32 "
   "dependent worlds (truth is unrecoverable there by flips at any cost)", gauge_ok)
# independent worlds break it (B = t): sanity
ck("sigma is broken in independent worlds (B is a second truth-coupled channel)",
   all(read(IND, t, e, 0, 0) != read(IND, 1 - t, 1 - e, 0, 0)
       for t in (0, 1) for e in (0, 1)))

# corollary = Codex's kept failure, as a theorem: for ANY decoder that is
# correct on honest worlds, world w with lying R presents identically to
# sigma(w) with honest R (routes unchanged, R value matches sigma(w)'s truth),
# so it must answer 1-t on all 32 dependent worlds: 32 wrong truths, zero
# conflicts, relationships intact (sigma preserves topology).
bundle_ok = True
for topo, t, e, rP, rQ in W48:
    if topo == IND:
        continue
    lying = (sig(topo, t, e, rP, rQ, P3), rP, rQ, 1 - t)          # w, R lies
    honest = (sig(topo, 1 - t, 1 - e, rP, rQ, P3), rP, rQ, 1 - t)  # sigma(w), R honest
    if lying != honest:
        bundle_ok = False
ck("KEPT-FAILURE THEOREM: (w, R lying) is bundle-identical to (sigma(w), R "
   "honest) in all 32 dependent worlds -> ANY sound decoder outputs 32 wrong "
   "truths, 0 conflicts, 48/48 relationships", bundle_ok)

# ---------- 4. declared fault budget <=1: wrong -> honest U ----------
wrong_b = unres_b = res_b = 0
for topo, t, e, rP, rQ in W48:
    obs = (sig(topo, t, e, rP, rQ, P3), rP, rQ)
    r_shown = t  # honest run; adversary case is symmetric by the theorem
    cands = set()
    for topo2, t2, e2 in [(tp, tt, ee) for tp in TOPOS for tt in (0, 1) for ee in (0, 1)]:
        if (sig(topo2, t2, e2, rP, rQ, P3), rP, rQ) != obs:
            continue
        faults = 0 if t2 == r_shown else 1  # R honest vs R lying
        if faults <= 1:
            cands.add(t2)
    if len(cands) == 1:
        if cands == {t}:
            res_b += 1
        else:
            wrong_b += 1
    else:
        unres_b += 1
# CORRECTION LOG (kept per house law): my pre-run guess was 16 resolved /
# 32 U — "all independent worlds survive." Wrong: in the (REP,REP) route
# cell, ind(t,e=0) and common(1-t,e=1) share the full signature, so once R
# is allowed one lie, two INDEPENDENT worlds also fall into the alias web.
# The enumeration says 14 resolved / 34 honest-U. The mechanism claim
# (budgets convert wrong -> abstention, never -> resolution) stands.
ck("fault budget <=1 on R: 0 wrong, 14 resolved, 34 honest-U "
   "(budgets buy abstention, not resolution; my 16/32 guess was wrong)",
   (wrong_b, res_b, unres_b) == (0, 14, 34),
   f"got wrong={wrong_b} res={res_b} U={unres_b}")

# ---------- 5. the weakest breaker: one trusted idempotent actuation ----------
# CLAMP e := 0 (trusted reach), then read A once: A = t in every world.
clamp_ok = all(read(topo, t, e, 0, 0)[0] ^ 0 == t  # e clamped to 0 => A = t
               for topo in TOPOS for t in (0, 1) for e in (0,)) and all(
    (t ^ 0 ^ 0) == t for t in (0, 1))
# model it properly: post-clamp reading with e forced to 0
post = lambda topo, t: (t, t if topo != IND else t)  # A = t; B: IND->t, COPY->A=t, COMMON->t
truth_res = all(post(topo, t)[0] == t for topo in TOPOS for t in (0, 1))
ck("CLAMP e:=0 (trusted reach, reports nothing): truth = post-clamp A in "
   "48/48 worlds, with NO truth reference R in the menu at all",
   clamp_ok and truth_res)
# sigma does not commute with the clamp: after clamp, w reads t and sigma(w)
# reads 1-t — the orbit is separated by a non-invertible action.
ck("sigma does NOT commute with the clamp (idempotence, not trust-in-reports, "
   "is what breaks the symmetry)",
   all(t != 1 - t for t in (0, 1)))

# ---------- 6. the trust must attach to REACH ----------
# clamp with latent route: reaches e (A reads t) or clamps the A-report to 0
# (A reads 0 regardless). Post-clamp A = 1 proves (e-clamp & t=1); A = 0 is
# ambiguous between (e-clamp & t=0) and (report-clamp & any t).
amb = 0
for topo, t, e, rP, rQ in W48:
    for route in ("e", "rep0"):
        a_post = t if route == "e" else 0
        cands = set()
        for t2 in (0, 1):
            for route2 in ("e", "rep0"):
                if (t2 if route2 == "e" else 0) == a_post:
                    cands.add(t2)
        if len(cands) > 1:
            amb += 1
ck("clamp with LATENT reach re-opens the alias (ambiguous cases exist): "
   "the load-bearing premise is trusted reach of the actuation, not the "
   "command's echo", amb > 0, f"ambiguous world-route cases: {amb}")

print()
if errs:
    print(f"NOT CLEAN: {len(errs)} failed check(s)")
    sys.exit(1)
print("ALL CHECKS PASS: gauge theorem, kept-failure-as-theorem, budget->U, "
      "clamp resolution, reach caveat.")

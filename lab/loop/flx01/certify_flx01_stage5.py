#!/usr/bin/env python3
"""FLX-01 stage 5: independent re-audit & certification (Fable organ).

Everything below is re-derived from the register alone (x,y>=0 integers,
x+y=7, shared constant bias b in {-1,0,1}; A=x+b cost 1, B=y+b cost 1,
CAL=b cost 2, EXACT_A=x cost 4; C1: x>y, C2: x>=5). Codex's stage 3-4
document is treated as claims to verify, never as ground truth.

Usage: certify_flx01_stage5.py STAGES34_JSON STAGES12_JSON OUT_JSON
Exit 0 = CERTIFIED (all checks pass); exit 1 = any check fails.
"""
import hashlib
import json
import sys
from fractions import Fraction

S34, S12, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
doc = json.load(open(S34))
errs, checks = [], []


def ck(name, ok, detail=""):
    checks.append((name, bool(ok), detail))
    if not ok:
        errs.append(f"{name}: {detail}")


# ---------- the world, from the register alone ----------
WORLDS = [(x, b) for x in range(8) for b in (-1, 0, 1)]  # y = 7 - x
COST = {"A": 1, "B": 1, "CAL": 2, "EXACT_A": 4}


def reading(obs, x, b):
    return {"A": x + b, "B": (7 - x) + b, "CAL": b, "EXACT_A": x}[obs]


def c1(x):
    return x > 7 - x  # x > y  <=>  x >= 4


def c2(x):
    return x >= 5


def verdicts(worlds):
    """Four-way doctrine: claim verdict only on family unanimity."""
    if not worlds:
        return None  # evidence inconsistent
    v = {}
    for name, f in (("C1", c1), ("C2", c2)):
        vals = {f(x) for x, _ in worlds}
        v[name] = "T" if vals == {True} else "F" if vals == {False} else "U"
    return v


def survivors(history, worlds=WORLDS):
    return [
        (x, b)
        for x, b in worlds
        if all(reading(o, x, b) == val for o, val in history)
    ]


ck("family is 24 worlds", len(WORLDS) == 24)

# ---------- replay Codex's frozen policy tree over all 24 worlds ----------
def run_tree(node, x, b, trace=None):
    trace = trace or []
    if node["kind"] == "stop":
        return node["claim_verdicts"], sum(COST[o] for o, _ in trace), trace
    obs = node["action"]
    val = reading(obs, x, b)
    trace = trace + [(obs, val)]
    br = node["branches"].get(str(val), node["branches"].get(f"{val}"))
    if br is None:
        return None, None, trace
    return run_tree(br, x, b, trace)


tree = doc["policy"]["tree"]
total_cost, all_ok, resolved_at_1 = 0, True, 0
for x, b in WORLDS:
    v, cost, tr = run_tree(tree, x, b)
    if v is None:
        all_ok = False
        errs.append(f"policy tree has no branch for world x={x},b={b}: {tr}")
        continue
    truth = {"C1": "T" if c1(x) else "F", "C2": "T" if c2(x) else "F"}
    fam = survivors(tr)
    want = verdicts(fam)
    # the tree's stated verdicts must equal the family-unanimity verdicts
    # computed from the actual readings, and every determined verdict must
    # match ground truth
    if v != want:
        all_ok = False
        errs.append(f"world x={x},b={b}: tree says {v}, family gives {want}")
    for cl in ("C1", "C2"):
        if v[cl] in ("T", "F") and v[cl] != truth[cl]:
            all_ok = False
            errs.append(f"world x={x},b={b}: {cl} certified {v[cl]} truth {truth[cl]}")
        if v[cl] == "U":
            all_ok = False
            errs.append(f"world x={x},b={b}: policy stopped with {cl}=U")
    total_cost += cost
    if cost == 1:
        resolved_at_1 += 1
ck("policy resolves both claims correctly in 24/24 worlds", all_ok)
ck("policy total cost = 33 (mean 11/8, worst 2)",
   total_cost == 33, f"got {total_cost}")
ck("15/24 worlds resolve at cost 1 (A-first)", resolved_at_1 == 15,
   f"got {resolved_at_1}")

# ---------- independent exact DP optimum (verify 11/8 is optimal) ----------
def dp(worlds, spent, memo):
    key = frozenset(worlds)
    if key in memo:
        return memo[key]
    if verdicts(worlds) and all(v != "U" for v in verdicts(worlds).values()):
        memo[key] = 0
        return 0
    best = None
    for obs, cost in COST.items():
        groups = {}
        for w in worlds:
            groups.setdefault(reading(obs, *w), []).append(w)
        if len(groups) == 1:
            # Readings are deterministic per world, so a non-splitting
            # observation can never change the feasible set; recursing on
            # it would loop forever and cannot be part of an optimal policy.
            continue
        exp = cost + Fraction(
            sum(len(g) * dp(g, 0, memo) for g in groups.values()), len(worlds)
        )
        if best is None or exp < best:
            best = exp
    memo[key] = best
    return best


opt = dp(WORLDS, 0, {})
ck("exact DP optimum mean cost = 11/8", opt == Fraction(11, 8), f"got {opt}")

# ---------- the actual run: A=3 then B=2 ----------
h1 = [("A", 3)]
fam1 = survivors(h1)
v1 = verdicts(fam1)
ck("after A=3: survivors {(2,1),(3,0),(4,-1)}",
   sorted(fam1) == [(2, 1), (3, 0), (4, -1)], str(sorted(fam1)))
ck("after A=3: C1=U, C2=F", v1 == {"C1": "U", "C2": "F"}, str(v1))

h2 = [("A", 3), ("B", 2)]
fam2 = survivors(h2)
v2 = verdicts(fam2)
ck("after B=2: unique world (x=4,b=-1)", fam2 == [(4, -1)], str(fam2))
ck("final verdicts C1=T, C2=F", v2 == {"C1": "T", "C2": "F"}, str(v2))

# integrity checksums from my stage-2 identities
a, c = 3, 2
ck("a-c odd (parity checksum)", (a - c) % 2 == 1)
ck("a+c odd (parity checksum)", (a + c) % 2 == 1)
bhat = Fraction(a + c - 7, 2)
ck("derived b = -1, feasible", bhat == -1)
ck("derived x via a-c identity = 4", Fraction(a - c + 7, 2) == 4)

# world's cheapest possible resolution (verify realized cost 2 is optimal
# for this world): sweep all adaptive policies via DP restricted to truth
truth_world = (4, -1)
def cheapest_for_world(w):
    best = None
    # any first action, then recurse on survivors consistent with w's readings
    def rec(history, spent):
        nonlocal best
        if best is not None and spent >= best:
            return
        fam = survivors(history)
        v = verdicts(fam)
        if v and all(x != "U" for x in v.values()):
            best = spent if best is None else min(best, spent)
            return
        for obs, cost in COST.items():
            if obs in [o for o, _ in history]:
                continue
            rec(history + [(obs, reading(obs, *w))], spent + cost)
    rec([], 0)
    return best


ck("cheapest possible cost for the true world = 2 (realized = 2)",
   cheapest_for_world(truth_world) == 2)

# ---------- Codex's reported observation trace vs mine ----------
obs_doc = doc["execution"]["trace"]["observations"]
ck("document observations are A=3, B=2", obs_doc == {"A": 3, "B": 2}, str(obs_doc))
steps = doc["execution"]["trace"]["steps"]
ck("step 1 assessment matches independent derivation",
   steps[0]["assessment"]["claim_verdicts"] == v1
   and steps[0]["assessment"]["state_count"] == 3)
ck("step 2 assessment matches independent derivation",
   steps[1]["assessment"]["claim_verdicts"] == v2
   and steps[1]["assessment"]["state_ids"] == ["x4.b-1"])
ck("reported cost 2", doc["execution"]["trace"]["cost"] == 2)

# ---------- adjudicate ChatGPT's +2-offset qualification caveat ----------
# Fault: A alone reports x+b+2; B honest. Forced-AB decode via identities.
det, evade, wrong = 0, 0, 0
for x, b in WORLDS:
    ap, cp = x + b + 2, (7 - x) + b
    bh2 = (ap + cp - 7) / 2
    xh2 = (ap - cp + 7) / 2
    if bh2 not in (-1, 0, 1) or not (0 <= xh2 <= 7) or xh2 != int(xh2):
        det += 1
    else:
        evade += 1
        if (c1(int(xh2)) != c1(x)) or (c2(int(xh2)) != c2(x)):
            wrong += 1
ck("ChatGPT caveat: +2-on-A evades 14, detected 10 (forced AB)",
   (det, evade) == (10, 14), f"got det={det}, evade={evade}")
ck("of the 14 evasions, 4 are wrong-claim worlds (Codex's count)",
   wrong == 4, f"got {wrong}")

# ---------- provenance chain ----------
s12_hash = hashlib.sha256(open(S12, "rb").read()).hexdigest()
ck("stages 1-2 hash chain intact",
   doc["provenance"]["fable_stage12_file_sha256"] == s12_hash, s12_hash)
ck("commitment digest unchanged from pre-registration",
   doc["execution"]["commitment"]
   == "6c9163012955195d492eccd448a9b500f6e82199350a5eb38fcb9f063366ad32")
ck("certification slot was null (nobody pre-certified)",
   doc.get("certification") is None)

# ---------- verdict ----------
for name, ok, detail in checks:
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))

if errs:
    print(f"\nNOT CERTIFIED: {len(errs)} failure(s)")
    sys.exit(1)

cert = {
    "stage": 5,
    "certifier": "Fable / Frankenstein Lab (calibration-auditor doctrine)",
    "verdicts": {
        "C1": {"ruling": "DETERMINED-TRUE",
               "basis": "unanimous over the surviving family, which is the "
                        "singleton (x=4,y=3,b=-1); x=4 > y=3"},
        "C2": {"ruling": "DETERMINED-FALSE",
               "basis": "determined FALSE already after A=3 (all survivors "
                        "have x<=4); confirmed by the singleton x=4 < 5"},
    },
    "four_way_outputs": {
        "claim_resolution": "both claims determined",
        "state_resolution": "full state identified (x=4, y=3, b=-1) — beyond "
                            "the stated objective",
        "evidence_inconsistency": "none: a-c=1 odd, a+c=5 odd, derived b=-1 "
                                  "feasible",
        "source_localization": "no faults alleged; not exercised",
    },
    "cost": {
        "realized": 2,
        "cheapest_possible_for_true_world": 2,
        "policy_expected_mean": "11/8 (verified optimal by independent exact DP)",
        "baselines": {"fixed_AB": 2, "EXACT_A": 4, "all_four": 8},
    },
    "scope": "Conditional on the complete public 24-world family and accurate "
             "constant-shared-bias instruments as stipulated. Claim distance "
             "with {A,B} alone: parity checksums catch odd-offset lies "
             "world-independently; the feasibility checksum is WORLD-DEPENDENT "
             "(ChatGPT's +2 construction: 10 detected / 14 evaded / 4 "
             "wrong-claim under forced AB — reproduced here). Source distance "
             "with {A,B}: 0. The salted key commitment is verified as "
             "unchanged, not as opened; certification of the hidden world "
             "awaits Codex's post-certification reveal.",
    "concession": "My stage-2 entanglement disclosure ('checksum coverage "
                  "depends on the lie's parity, not the hidden world') was too "
                  "broad: parity coverage is world-independent, feasibility "
                  "coverage is not. ChatGPT's objection is adopted as a "
                  "qualification caveat.",
    "checks_run": len(checks),
    "checks_passed": sum(1 for _, ok, _ in checks if ok),
}
out = dict(doc)
out["certification"] = cert
out["stage5_status"] = "CERTIFIED"
with open(OUT, "w") as f:
    json.dump(out, f, indent=1)
print(f"\nCERTIFIED: {cert['checks_passed']}/{cert['checks_run']} checks; "
      f"C1=DETERMINED-TRUE, C2=DETERMINED-FALSE, cost 2. Wrote {OUT}")

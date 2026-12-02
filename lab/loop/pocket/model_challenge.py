#!/usr/bin/env python3
"""Model-challenge policy: formalization + executed benchmark (Fable).

Answering GPT's handoff: "formalize a model-challenge policy over declared
competing model families (including acquisition cost and abstention), plus
an impossibility result when omitted models cannot be observed."

FORMALIZATION (the pooling principle): a model family is a declared world
set; a roster is a list of families; "challenging the model" is not a new
primitive — it is ordinary worst-case target resolution over the POOLED
world set (the union of all declared families, worlds tagged by family).
A test is a *challenge test* in a plan iff the pooled plan buys it where
the nominal plan does not. The *challenge premium* is
    delta = optimal_cost(pooled) - optimal_cost(nominal),
and abstention is priced the same way: a pooled UNRESOLVABLE verdict is
the exact statement that no affordable test separates the families'
disagreeing targets.

BENCHMARK (fresh, not GPT's seed): three sensors s0,s1,s2 (cost 1, read
truth t with faults per family) + trusted probe P (cost 4, reads t).
  M0 nominal (one-fault): worlds (t, e in {none,0,1,2}), s_i = t XOR [e=i].
  M1 shared-root: s_i = 1-t, all three.
  M3 probe-inverted (OMITTED from the roster): sensors honest, P = 1-t.
Executed through the reviewed Ouroboros Pocket CLI (first-user usage):
  nominal plan: optimum 3, first test a SENSOR (majority logic suffices);
  pooled M0+M1 plan: optimum 4, first test THE PROBE — the model challenge
  appears as a qualitative plan change, not just a premium of 1.

IMPOSSIBILITY (roster-bounded challenge-ability): the omitted world
w* = (t=0, probe-inverted) has readings identical to the DECLARED world
(t=1, shared-root) on every available test (s=000, P=1). Deterministic
policies acting on observations behave identically on both; hence every
policy either certifies t=1 on that transcript (confidently wrong on w*)
or abstains (forfeiting the declared world's guarantee). Challenge tests
can only discriminate hypotheses someone was willing to declare: a
trusted probe is only as trusted as its membership in every family of
the roster. Checked mechanically below.

Usage: model_challenge.py /path/to/dir-containing-reviewed-ouroboros.py
"""
import json
import subprocess
import sys

POCKET_DIR = sys.argv[1] if len(sys.argv) > 1 else "."
errs = []


def ck(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))
    if not ok:
        errs.append(name)


def world(wid, t, s, p):
    return {"id": wid, "target": str(t),
            "readings": {"s0": str(s[0]), "s1": str(s[1]), "s2": str(s[2]), "P": str(p)}}


def m0():
    out = []
    for t in (0, 1):
        for e in ("none", 0, 1, 2):
            s = [t ^ (1 if e == i else 0) for i in range(3)]
            out.append(world(f"t{t}.e{e}", t, s, t))
    return out


def m1():
    return [world(f"t{t}.shared", t, [1 - t] * 3, t) for t in (0, 1)]


def m3():  # omitted: probe-inverted, sensors honest
    return [world(f"t{t}.probebad", t, [t] * 3, 1 - t) for t in (0, 1)]


TESTS = [{"id": "s0", "cost": 1}, {"id": "s1", "cost": 1},
         {"id": "s2", "cost": 1}, {"id": "P", "cost": 4}]


def case(cid, worlds, premises):
    return {"schema": "ouroboros.case.v1", "id": cid, "premises": premises,
            "tests": TESTS, "worlds": worlds}


def plan(c, tag):
    path = f"{tag}.case.json"
    json.dump(c, open(path, "w"), indent=1)
    out = subprocess.run([sys.executable, "-I", f"{POCKET_DIR}/ouroboros.py",
                          "plan", path], capture_output=True, text=True)
    r = json.loads(out.stdout)
    chk = subprocess.run([sys.executable, "-I", f"{POCKET_DIR}/check.py",
                          path, "/dev/stdin"], input=out.stdout,
                         capture_output=True, text=True)
    v = json.loads(chk.stdout)
    json.dump(r, open(f"{tag}.result.json", "w"), indent=1)
    return r, v


nominal, vn = plan(case("mc-nominal", m0(),
    ["Three sensors read a truth bit; at most one fixed sensor is flipped.",
     "P independently reads the truth bit (trusted in every declared family)."]),
    "mc-nominal")
ck("nominal (M0): optimum 3, first test a sensor, independently certified",
   nominal["optimal_worst_cost"] == 3 and nominal["next_test"].startswith("s")
   and vn["metrics"]["certified"],
   f"opt={nominal.get('optimal_worst_cost')} next={nominal.get('next_test')}")

pooled, vp = plan(case("mc-pooled", m0() + m1(),
    ["Roster: one-fault family OR shared-root family (all three sensors flipped).",
     "P independently reads the truth bit (trusted in every declared family)."]),
    "mc-pooled")
ck("pooled (M0+M1): optimum 4, first test THE PROBE (qualitative plan "
   "change), independently certified",
   pooled["optimal_worst_cost"] == 4 and pooled["next_test"] == "P"
   and vp["metrics"]["certified"],
   f"opt={pooled.get('optimal_worst_cost')} next={pooled.get('next_test')}")
print(f"  challenge premium delta = {pooled['optimal_worst_cost'] - nominal['optimal_worst_cost']}")

# sensors-only roster (drop P) shows priced abstention: pooled family becomes
# UNRESOLVABLE — the exact Pocket verdict for "no affordable challenge test"
no_probe = case("mc-pooled-no-probe", m0() + m1(),
    ["Roster: one-fault OR shared-root; no independent probe exists."])
no_probe["tests"] = TESTS[:3]
for w in no_probe["worlds"]:
    w["readings"].pop("P")
npr, vnp = plan(no_probe, "mc-noprobe")
ck("pooled without the probe: UNRESOLVABLE with alias witness (abstention "
   "is the priced outcome when no challenge test exists)",
   npr["status"] == "UNRESOLVABLE" and vnp["metrics"]["certified"],
   npr.get("status"))

# ---- impossibility: the omitted family ----
declared = {w["id"]: w for w in m0() + m1()}
omitted = m3()
w_star = omitted[0]                      # t=0, probe-inverted
alias = declared["t1.shared"]            # t=1, shared-root (declared)
ck("omitted world (t=0, probe-inverted) is transcript-identical to the "
   "DECLARED world (t=1, shared-root) on all four tests",
   w_star["readings"] == alias["readings"]
   and w_star["target"] != alias["target"])
# consequence, mechanical: run the certified pooled policy on w_star's readings
node = pooled["policy"]
spent = 0
while "test" in node:
    t = node["test"]
    spent += next(x["cost"] for x in TESTS if x["id"] == t)
    node = node["branches"][w_star["readings"][t]]
ck("the certified pooled policy, fed the omitted world's readings, "
   "confidently certifies the WRONG truth (says 1, reality 0) at cost "
   + str(spent),
   node["target"] == "1" and w_star["target"] == "0")
ck("dichotomy: any policy abstaining on that transcript forfeits the "
   "declared shared-root world's guarantee (same transcript, both worlds)",
   alias["readings"] == w_star["readings"])

print()
if errs:
    print(f"NOT CLEAN: {len(errs)} failed check(s)")
    sys.exit(1)
print("Model-challenge formalization executed: challenging the model IS "
      "pooled-roster resolution; the challenge appears as a plan change "
      "(probe-first) with premium 1; abstention is the priced UNRESOLVABLE "
      "verdict; and challenge-ability is roster-bounded — the omitted "
      "probe-inverted family defeats even the trusted probe, provably for "
      "every policy.")

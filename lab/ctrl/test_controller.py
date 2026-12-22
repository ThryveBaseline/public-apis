"""Deterministic checks of controller.py. Standard library only. python3 -s test_controller.py"""
import math
import random

from controller import Hedged, LN2, Mixture, Selection, _lse, _norm

R = random.Random(20261222)
done = []


def ok(name, cond, note=""):
    assert cond, name + " " + note
    done.append(name); print("ok   ", name, note)


def rand_ll(C):
    """Log-probabilities C configurations gave one outcome, some confident and wrong."""
    return [math.log(R.choice([0.001, 0.05, 0.3, 0.6, 0.95])) for _ in range(C)]


# 1. Within an episode the weights are the exact Bayesian posterior, and the loss bound holds.
worst = 0.0
for trial in range(300):
    C = R.choice([2, 3, 4]); m = Mixture(list(range(C))); m.begin()
    tot = [0.0] * C; mix = 0.0
    for t in range(R.randint(1, 30)):
        w = m.weights(state=R.randint(0, 2))
        assert max(abs(a - b) for a, b in zip(w, _norm(tot))) < 1e-12
        if R.random() < 0.5:                       # revealed
            ll = rand_ll(C); mix += _lse([math.log(a) + b for a, b in zip(w, ll)])
            tot = [a + b for a, b in zip(tot, ll)]; m.reveal(ll)
    m.end(); worst = max(worst, max(tot) - mix)
ok("mixture: exact posterior; loss on revealed outcomes within ln C of the best", worst <= math.log(4) + 1e-9,
   f"(largest excess {worst:.4f})")

# 2. A restart starts the comparison again for every configuration.
m = Mixture(["a", "b"]); m.begin(); m.weights(); m.reveal([math.log(0.9), math.log(0.01)])
before = m.weights(); after = m.weights(restart=True)
ok("mixture: restart returns every configuration to the prior", before[0] > 0.98 and after == [0.5, 0.5])

# 3. Feedback timing: any ledger prefix replays to the same weights, whatever comes later.
m = Mixture(["a", "b", "c"], memory=True); given = []
for ep in range(40):
    m.begin()
    for t in range(12):
        given.append(m.weights(state=R.randint(0, 3), restart=R.random() < 0.05))
        if R.random() < 0.4:
            m.reveal(rand_ll(3), seconds=[1.0, 2.0, 3.0])
    m.end()
full = list(m.ledger); bad = 0
for cut in [R.randint(1, len(full)) for _ in range(60)] + [len(full)]:
    tail = [ev if ev[0] != "reveal" else ["reveal", rand_ll(3), None] for ev in full[cut:]]
    _, w1 = Mixture.replay(["a", "b", "c"], full[:cut], memory=True)
    _, w2 = Mixture.replay(["a", "b", "c"], full[:cut] + tail, memory=True)
    bad += w1 != given[:len(w1)] or w2[:len(w1)] != w1
ok("mixture: replay of a prefix reproduces its weights; later feedback cannot change them", bad == 0)

# 4. Memory: the prior of a state is the smoothed sum of closing posteriors of earlier segments that started in it.
m = Mixture(["a", "b"], memory=True, alpha=1.0)
m.begin(); m.weights(state=7); m.reveal([math.log(0.8), math.log(0.2)]); w = m.weights(state=2)
ok("memory: inside a segment a change of state does not change the prior", abs(w[0] - 0.8) < 1e-12)
m.weights(state=4, restart=True); m.reveal([math.log(0.1), math.log(0.9)]); m.end()
ok("memory: each segment adds its closing posterior to the state it started in",
   abs(m.prior(7)[0] - (0.8 + 1) / 3) < 1e-12 and abs(m.prior(4)[0] - (0.1 + 1) / 3) < 1e-12 and m.prior(2) == [0.5, 0.5])
m.begin(); m.weights(state=7); m.end()
ok("memory: a segment with nothing revealed adds nothing", abs(m.prior(7)[0] - 0.6) < 1e-12)
worst = -1e9
for trial in range(200):                           # learned prior: the bound is ln(1 / prior of the best)
    C = 3; mm = Mixture(list(range(C)), memory=True)
    for ep in range(30):
        mm.begin(); seg = None
        for t_ in range(10):
            rs = R.random() < 0.15; st = R.randint(0, 2)
            w = mm.weights(st, rs)
            if rs or seg is None:
                if seg is not None:
                    worst = max(worst, max(a + math.log(p) for a, p in zip(seg[0], seg[2])) - seg[1])
                seg = [[0.0] * C, 0.0, mm.prior(st)]
            if R.random() < 0.5:
                ll = rand_ll(C); seg[1] += _lse([math.log(a) + b for a, b in zip(w, ll)])
                seg[0] = [a + b for a, b in zip(seg[0], ll)]; mm.reveal(ll)
        worst = max(worst, max(a + math.log(p) for a, p in zip(seg[0], seg[2])) - seg[1]); mm.end()
ok("memory: on each segment the loss is within ln(1 / prior) of every configuration", worst <= 1e-9, f"(largest excess {worst:.2e})")
m.declare_change("a", 1, "restart")
ok("memory: a declared restart clears every state for every configuration", m.prior(7) == [0.5, 0.5]
   and m.ledger[-1] == ["change", "a", 1, "restart"])
ok("contract: no call clears one configuration's losses alone",
   not any(n in dir(Mixture) for n in ("clear", "reset", "forgive", "zero")))

# 5. Hedged: across a declared change, at most ln 2 worse than the better of carry and restart.
worst = 0.0
for trial in range(120):
    drift = R.random() < 0.5                       # does the change reverse which configuration is right?
    h = Hedged(["a", "b"], memory=True); carry = Mixture(["a", "b"], memory=True); fresh = None
    loss = {"h": 0.0, "carry": 0.0, "fresh": 0.0}
    for ep in range(60):
        if ep == 30:
            h.declare_change("a", 1); fresh = Mixture(["a", "b"], memory=True)
        good = 0 if (ep < 30 or not drift) else 1
        for c in (h, carry, fresh):
            if c is not None:
                c.begin()
        for t in range(6):
            st = R.randint(0, 1); wh = h.weights(st); wc = carry.weights(st); wf = fresh.weights(st) if fresh else None
            if R.random() < 0.5:
                ll = [math.log(0.9 if c == good else 0.05) for c in range(2)]
                if ep >= 30:
                    loss["h"] += _lse([math.log(a) + b for a, b in zip(wh, ll)])
                    loss["carry"] += _lse([math.log(a) + b for a, b in zip(wc, ll)])
                    loss["fresh"] += _lse([math.log(a) + b for a, b in zip(wf, ll)])
                h.reveal(ll); carry.reveal(ll)
                if fresh:
                    fresh.reveal(ll)
        for c in (h, carry, fresh):
            if c is not None:
                c.end()
    worst = max(worst, max(loss["carry"], loss["fresh"]) - loss["h"])
ok("hedged: within ln 2 of the better of carry and restart since the change", worst <= LN2 + 1e-9,
   f"(largest excess {worst:.4f})")
_, w = Hedged.replay(["a", "b"], h.ledger, memory=True)
ok("hedged: replay reproduces the run", w[-1] == wh)

# 6. Selection: records, the three policies for a declared change, replay.
def primed():
    s = Selection(["tool", "plain"])
    for i in range(100):
        s.report(0, "tool", success=i < 90)
    return s
s = primed(); ok("selection: posterior mean of 90 in 100 with a uniform start", abs(s.mean(0, "tool") - 91 / 102) < 1e-12)
means = {}
for pol in ("carry", "restart", "hedge"):
    s = primed(); s.declare_change("tool", 1, pol)
    at0 = s.mean(0, "tool")
    for _ in range(3):
        s.report(0, "tool", success=False)
    means[pol] = (at0, s.mean(0, "tool"))
old3 = (11 / 102) * (12 / 103) * (13 / 104); new3 = (1 / 2) * (2 / 3) * (3 / 4); wf = new3 / (new3 + old3)
ok("selection: carry keeps the record", abs(means["carry"][1] - 91 / 105) < 1e-12)
ok("selection: restart starts a new one", means["restart"] == (0.5, 0.2))
ok("selection: hedge starts halfway and follows the evidence",
   abs(means["hedge"][0] - (91 / 102 + 0.5) / 2) < 1e-12 and abs(means["hedge"][1] - (wf * 0.2 + (1 - wf) * 91 / 105)) < 1e-12,
   f"(after three failures: carry {means['carry'][1]:.3f}, restart {means['restart'][1]:.3f}, hedge {means['hedge'][1]:.3f})")
s = primed(); s.declare_change("tool", 1, "hedge")
for i in range(20):
    s.report(0, "tool", success=i % 10 != 0)
ok("selection: hedge returns to the old record when the new version behaves like the old",
   abs(s.mean(0, "tool") - 0.9) < 0.02, f"(mean {s.mean(0, 'tool'):.3f})")
ok("selection: another configuration's record is untouched by a change", primed().mean(0, "plain") == 0.5)

# The version question is one question for the configuration: evidence in one state moves every state.
def primed2():
    s = Selection(["tool", "plain"])
    for st, good in (("a", 90), ("b", 80)):
        for i in range(100):
            s.report(st, "tool", success=i < good)
    return s
s = primed2(); s.declare_change("tool", 1, "hedge"); b0 = s.mean("b", "tool")
for _ in range(3):
    s.report("a", "tool", success=False)
ok("selection: failures in one state after a hedged change lower trust in the others",
   abs(b0 - (81 / 102 + 0.5) / 2) < 1e-12 and s.mean("b", "tool") < 0.51, f"(state b: {b0:.3f} to {s.mean('b', 'tool'):.3f} with no outcome in b)")
s = primed2(); s.declare_change("tool", 1, "hedge")
for i in range(12):
    s.report("a", "tool", success=True)
ok("selection: successes in one state move the others back toward the old record", s.mean("b", "tool") > 0.70,
   f"(state b: {s.mean('b', 'tool'):.3f}; weight on 'behaves as before' {s.version_weights('tool')[0]:.4f})")
s = Selection(["tool", "plain"], floor=0.5)
ok("selection: an unknown state is answered, not refused", s.decide("new") is not None)
for i in range(4):
    s.report("new", "tool", success=False); s.report("new", "plain", success=False)
ok("selection: abstention needs evidence", s.decide("new") is None and Selection(["x"], floor=0.5, floor_z=0.0).decide(0) is not None,
   f"(after four failures each: expected success {s.mean('new', 'tool'):.3f}, upper bound {s.upper('new', 'tool'):.3f})")
s = Selection(["tool", "plain"])
ok("selection: a second attempt can exclude the first configuration", s.decide(("after tool", "abstained"), exclude=["tool"]) == "plain")

s = Selection(["tool", "plain", "loop"], thompson=True, seed=5, floor=0.3, probe=0.1)
truth = {("tool", 0): 0.9, ("plain", 0): 0.5, ("loop", 0): 0.5, ("tool", 1): 0.1, ("plain", 1): 0.15, ("loop", 1): 0.6,
         ("tool", 2): 0.1, ("plain", 2): 0.1, ("loop", 2): 0.1}
picks = {0: [], 1: [], 2: []}
for i in range(3000):
    st = R.randint(0, 2); c = s.decide(st); picks[st].append(c)
    if c is not None:
        s.report(st, c, success=(R.random() < truth[(c, st)]) if R.random() < 0.7 else None, seconds=2.0 if c == "tool" else 1.0)
late = {st: v[len(v) // 2:] for st, v in picks.items()}
share = lambda st, c: sum(x == c for x in late[st]) / len(late[st])
ok("selection: learns a different configuration for each announced state",
   share(0, "tool") > 0.9 and share(1, "loop") > 0.9, f"(state 0 tool {share(0, 'tool'):.2f}, state 1 loop {share(1, 'loop'):.2f})")
ok("selection: abstains where no configuration clears the floor, and still probes",
   0.8 < share(2, None) < 0.97, f"(state 2 abstains {share(2, None):.2f})")
ok("selection: cost per run is kept per configuration", s.seconds_per_run("tool") == 2.0 and s.seconds_per_run("plain") == 1.0)
_, d = Selection.replay(["tool", "plain", "loop"], s.ledger, thompson=True, seed=5, floor=0.3, probe=0.1)
flat = [ev[2] for ev in s.ledger if ev[0] == "decide"]
ok("selection: replay reproduces every decision", d == flat)
cut = len(s.ledger) // 3
_, d2 = Selection.replay(["tool", "plain", "loop"], s.ledger[:cut], thompson=True, seed=5, floor=0.3, probe=0.1)
ok("selection: a prefix replays to the same decisions", d2 == flat[:len(d2)])

# 7. Price: with equal success, the cheaper configuration answers.
s = Selection(["tool", "plain"], price=0.05)
for i in range(200):
    s.report(0, "tool", success=i % 5 != 0, seconds=3.0); s.report(0, "plain", success=i % 5 != 0, seconds=1.0)
ok("selection: equal success, the cheaper configuration is chosen", s.decide(0) == "plain")

print(f"\n{len(done)} checks passed")

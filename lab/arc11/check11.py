"""ARC-11 deterministic checks. python3 -s check11.py <predictions.npz>

1. The equal prior reproduces ARC-10's reset rule (weigh10.reset) on these predictions.
2. The controller module, fed one item at a time, gives the numpy rule's weights: equal prior, memory, and the hedge
   across a declared change. A rule that also counts the current outcome does not (control).
3. Loss bounds on revealed positions: each segment within ln(1 / prior) of every configuration; the hedge within
   ln 2 of the better of carry and restart after the change.
4. Feedback timing. (a) What the tool announces at or before a cut does not change when later tokens are replaced.
   (b) The numpy rule on earlier episodes does not change when later episodes are replaced. (c) The selection
   controller's decisions up to a question do not change when later outcomes are replaced, and a ledger prefix
   replays to the same decisions.
5. Counts: every position has one announced state; segments start in states 0, 4 or 5."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "ctrl"))
sys.path.insert(0, os.path.join(HERE, "..", "arc10"))
import analyse11 as A        # noqa: E402
import build11 as B          # noqa: E402
import mem11 as Mm           # noqa: E402
import weigh10 as W          # noqa: E402
from controller import Hedged, Mixture, Selection  # noqa: E402

SUB = 1000                    # episodes of the stream replayed through the controller module
done = []


def ok(name, cond, note=""):
    assert cond, name + " " + note
    done.append(name); print("ok   ", name, note, flush=True)


def online(d, ll, order, ctrl, change_at=None):
    """Feed a controller one item at a time. Returns its weights (C, n, T) for the episodes in `order`."""
    C, _, T = ll.shape; out = np.zeros((C, len(order), T))
    for j, i in enumerate(order):
        if change_at is not None and j == change_at:
            ctrl.declare_change(ctrl.configs[0], 1)
        ctrl.begin()
        for t in range(T):
            out[:, j, t] = ctrl.weights(int(d["state"][i, t]), bool(d["growth"][i, t]))
            if d["obs"][i, t]:
                ctrl.reveal(ll[:, i, t].tolist())
        ctrl.end()
    return out


if __name__ == "__main__":
    c = A.load(sys.argv[1]); rng = np.random.default_rng(20261222)
    d = A.stream(c, 0); N, T = d["obs"].shape
    order = np.random.default_rng(100).permutation(N); sub = order[:SUB]
    G, P = d["p"]["G"], d["p"]["P"]; ll2 = np.stack([d["ll"]["G"], d["ll"]["P"]])
    ll4 = np.stack([d["ll"][r] for r in ("G", "S", "P", "T")])

    # 1
    ds = {"obs": d["obs"], "xs": d["xs"]}
    w10 = W.reset([G, P], ds, d["growth"]); lp10 = -W.nll(W.mix([G, P], w10), d["xs"])
    lpe, we, _, _ = Mm.run(ll2, d["obs"], d["state"], d["growth"], order, prior="equal")
    ok("1. equal prior = ARC-10's reset rule", np.abs(lpe - lp10).max() < 1e-9, f"(largest difference {np.abs(lpe - lp10).max():.1e})")

    # 2
    for name, ll, names in (("two configurations", ll2, ["G", "P"]), ("four configurations", ll4, ["G", "S", "P", "T"])):
        for prior in ("equal", "memory"):
            ref = Mm.run(ll, d["obs"], d["state"], d["growth"], sub, prior=prior)[1][:, sub]
            got = online(d, ll, sub, Mixture(names, memory=prior == "memory"))
            ok(f"2. controller = numpy rule, {prior} prior, {name}", np.abs(ref - got).max() < 1e-9, f"(largest difference {np.abs(ref - got).max():.1e})")
    e = np.where(d["obs"][None], ll2, 0.0); cum = np.cumsum(e, 2)                      # control: counts the current outcome
    last = np.maximum.accumulate(np.where(d["growth"], np.arange(T), 0), 1)
    lk = cum - np.take_along_axis(cum - e, np.broadcast_to(last[None], cum.shape), 2); lk = np.exp(lk - lk.max(0)); lk = lk / lk.sum(0)
    got = online(d, ll2, sub, Mixture(["G", "P"]))
    ok("2. control: a rule that counts the current outcome differs from the controller", np.abs(lk[:, sub] - got).max() > 1e-3,
       f"(largest difference {np.abs(lk[:, sub] - got).max():.3f})")
    half = SUB // 2
    carry = Mm.run(ll2, d["obs"], d["state"], d["growth"], sub)
    rest = Mm.run(ll2, d["obs"], d["state"], d["growth"], sub, mem_restart_at=(half,))
    lph, m0 = Mm.hedge(np.stack([carry[0], rest[0]]), d["obs"], sub, start=half)
    wref = m0[sub][None] * carry[1][:, sub] + (1 - m0[sub][None]) * rest[1][:, sub]
    got = online(d, ll2, sub, Hedged(["G", "P"], memory=True), change_at=half)
    ok("2. controller = numpy rule, hedge across a declared change", np.abs(wref - got).max() < 1e-9, f"(largest difference {np.abs(wref - got).max():.1e})")

    # 3
    worst = {}
    for name, ll in (("two", ll2), ("four", ll4)):
        for prior in ("equal", "memory"):
            lp, w, n, used = Mm.run(ll, d["obs"], d["state"], d["growth"], order, prior=prior); big = -1e9
            last = np.maximum.accumulate(np.where(d["growth"], np.arange(T), 0), 1)
            for i in range(N):
                for a in np.unique(last[i]):
                    m = (last[i] == a) & d["obs"][i]
                    if m.any():
                        big = max(big, float((ll[:, i, m].sum(1) + np.log(used[i, a]) - lp[i, m].sum()).max()))
            worst[f"{name}/{prior}"] = big
    ok("3. every segment within ln(1 / prior) of every configuration, revealed positions", max(worst.values()) < 1e-9,
       "(largest excess over the bound: " + ", ".join(f"{k} {v:.1e}" for k, v in worst.items()) + ")")
    lpc, lpr = Mm.run(ll2, d["obs"], d["state"], d["growth"], order)[0], Mm.run(ll2, d["obs"], d["state"], d["growth"], order, mem_restart_at=(A.CHANGE_AT,))[0]
    lphh = Mm.hedge(np.stack([lpc, lpr]), d["obs"], order, start=A.CHANGE_AT)[0]
    post = order[A.CHANGE_AT:]; rv = d["obs"][post]
    ex = max(lpc[post][rv].sum(), lpr[post][rv].sum()) - lphh[post][rv].sum()
    ok("3. hedge within ln 2 of the better of carry and restart after the change", ex <= np.log(2) + 1e-9, f"(excess {ex:.4f})")

    # 4a
    bad = 0; tested = 0
    for sn in A.SETS:
        tok = c[f"{sn}/tok"].astype(int); st0 = c[f"{sn}/state"]
        cut = rng.integers(1, T - 1, len(tok)); tok2 = tok.copy()
        rnd = rng.integers(0, B.M, tok.shape) * (B.M + 1) + rng.integers(0, B.M + 1, tok.shape)
        after = np.arange(T)[None] > cut[:, None]; tok2[after] = rnd[after]
        st1, _ = B.lazy_states(tok2); assert (B.lazy_states(tok)[0] == st0).all()
        bad += int(((st1 != st0) & ~after).sum()); tested += int((tok2 != tok).any(1).sum())
    ok("4a. announced states at or before a cut do not depend on later tokens", bad == 0, f"({tested} sequences with a changed suffix)")
    # 4b
    ll_b = ll2.copy(); obs_b = d["obs"].copy(); late = sub[half:]
    ll_b[:, late] = np.log(rng.dirichlet(np.ones(2), (len(late), T)).transpose(2, 0, 1) + 1e-9); obs_b[late] = rng.random((len(late), T)) < 0.5
    a1 = Mm.run(ll2, d["obs"], d["state"], d["growth"], sub)[1][:, sub[:half]]
    a2 = Mm.run(ll_b, obs_b, d["state"], d["growth"], sub)[1][:, sub[:half]]
    ok("4b. earlier episodes do not depend on later ones", np.abs(a1 - a2).max() == 0.0)
    # 4c
    qrng = np.random.default_rng(7); qorder = qrng.permutation(N); qpos = qrng.integers(3, T, N)
    ans, cor, arm, ctrl = A.run_selection(d, qorder, qpos, ["G", "T", "P"], seed=3, floor=A.FLOOR, probe=A.PROBE)
    cutq = 4000; d2 = dict(d); d2["ok"] = {k: v.copy() for k, v in d["ok"].items()}
    later = qorder[cutq:]
    for k in d2["ok"]:
        d2["ok"][k][later] = rng.random((len(later), T)) < 0.5
    ans2, cor2, arm2, _ = A.run_selection(d2, qorder, qpos, ["G", "T", "P"], seed=3, floor=A.FLOOR, probe=A.PROBE)
    ok("4c. decisions up to a question do not depend on later outcomes", (arm[:cutq + 1] == arm2[:cutq + 1]).all() and (arm[cutq + 1:] != arm2[cutq + 1:]).any())
    led = ctrl.ledger; pre = led[:len(led) // 3]
    _, dec = Selection.replay(["G", "T", "P"], pre, thompson=True, seed=3, floor=A.FLOOR, probe=A.PROBE)
    ok("4c. a ledger prefix replays to the same decisions", dec == [ev[2] for ev in pre if ev[0] == "decide"], f"({len(dec)} decisions)")

    # 5
    st = d["state"]; last = np.maximum.accumulate(np.where(d["growth"], np.arange(T), 0), 1)
    starts = np.take_along_axis(st, last, 1)
    ok("5. states are 0..5 and segments start in states 0, 4 or 5", st.min() == 0 and st.max() == 5 and set(np.unique(starts).tolist()) <= {0, 4, 5},
       f"(share of positions by state: {np.round(np.bincount(st.ravel(), minlength=6) / st.size, 3).tolist()})")
    print(f"\n{len(done)} checks passed")

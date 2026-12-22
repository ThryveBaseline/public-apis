"""ARC-10 review 1 (post-hoc). python3 -s review1.py <out.json> <scratch>
Answers an outside review of 4af8d14f with computed checks on ARC-10's TEST sets and reused models (seed 0).
EXPECT.md was written first. No frozen file is changed.
A. End-to-end prefix test: replace everything after a per-sequence cut, recompute the whole pipeline from the
   tokens, and compare every prediction, event, weight and mixture at or before the cut.
B. Scope of the bounds: the reviewer's witness; revealed-position bounds on TEST; all-position regret on TEST;
   the rule that clears only one member's record.
C. Whole cost: tools, forward passes, weighting and mixing, timed separately."""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import eval10 as E  # noqa: E402
import weigh10 as W  # noqa: E402

tasks4, tasks5, tasks6, tasks8 = E.tasks4, E.tasks5, E.tasks6, E.tasks8
M = 7
SEEDS = E.GROUPS["TEST"]
LN2 = float(np.log(2))


def raw_sets(seeds):
    raw = {}
    raw["ID"] = tasks4.mix3(2000, 24, 0.35, np.random.default_rng(seeds["ID"]))
    for sn, kinds in (("NOVEL", (0, 1, 3, 4)), ("OUT", (0, 1, 6, 7)), ("TRI", (0, 1, 5))):
        raw[sn] = tasks5.mix5(2000, 24, 0.35, np.random.default_rng(seeds[sn]), kinds)
    raw["FAR"] = tasks8.mix8(2000, 24, 0.35, np.random.default_rng(seeds["FAR"]), (0, 1, 8, 9))
    return raw


def pipeline(u, xs, obs, timer=None):
    """Everything a system sees, rebuilt from inputs, states and mask alone."""
    B, Tn = u.shape
    prev_o = np.full((B, Tn), M); prev_o[:, 1:] = np.where(obs[:, :-1], xs[:, :-1], M)
    info = {"u": u, "prev_o": prev_o, "obs": obs}
    t0 = time.time(); L8 = tasks8.record8(info); t1 = time.time()
    R2 = tasks6.record6(info, 2); cnt = tasks6.contra_count(R2[1]); t2 = time.time()
    if timer is not None:
        timer["tool_lazy"] = t1 - t0; timer["tool_repair"] = t2 - t1
    return {"tok": u * (M + 1) + prev_o, "xs": xs, "obs": obs, "trig": cnt >= 1, "repair": W.increments(cnt),
            "grown": L8[4], "growth": W.first_true(L8[4]), "rec": R2[:3], "lazy": L8[:3]}


def leaky_full(ps, ds):
    ll = -np.stack([W.nll(p, ds["xs"]) for p in ps])
    return W.normalise(np.cumsum(np.where(ds["obs"][None], ll, 0.0), -1))      # counts position t itself


def clear_one(ps, ds, event):
    """Clears only the first member's record at its last event; the other keeps its whole record."""
    cum = W.evidence(ps, ds); last = W.last_event(event)
    c0 = cum[0] - np.take_along_axis(cum[0], last, -1)
    return W.normalise(np.stack([c0, cum[1]]))


def systems(pr, ds, timer=None):
    G, P, T, S = pr["LX0"], pr["P64"], pr["TX"], pr["LXS"]
    w = {}; q = {}
    for n, mem, fn in (("GP_FULL", [G, P], lambda m: W.full(m, ds)),
                       ("GP_RESET", [G, P], lambda m: W.reset(m, ds, ds["growth"])),
                       ("GP_SPEC", [G, P], lambda m: W.spec(m, ds, ds["growth"])),
                       ("GSP_RESET", [S, P], lambda m: W.reset(m, ds, ds["growth"])),
                       ("TP_FULL", [T, P], lambda m: W.full(m, ds)),
                       ("TP_RESETR", [T, P], lambda m: W.reset(m, ds, ds["repair"])),
                       ("CTRL_LEAKY", [G, P], lambda m: leaky_full(m, ds)),
                       ("GP_CLEARG", [G, P], lambda m: clear_one(m, ds, ds["growth"]))):
        t0 = time.time(); w[n] = fn(mem); q[n] = W.mix(mem, w[n])
        if timer is not None:
            timer["weigh_" + n] = time.time() - t0
    q["GP_RESETL"] = np.where(ds["trig"][..., None], q["GP_RESET"], G)
    return w, q


def prefix_max(a, b, keep):
    """Largest absolute change at kept positions; a, b are (..., B, T) or (..., B, T, K)."""
    d = np.abs(a.astype(np.float64) - b.astype(np.float64))
    if d.ndim > keep.ndim and d.shape[-1] == M and d.shape[-2] == keep.shape[-1]:
        d = d.max(-1)
    return float(np.where(keep, d, 0.0).max())


def main(OUT, SCR):
    res = {"A": {}, "B": {}, "C": {}}
    raw = raw_sets(SEEDS)
    names = ("LX0", "LXS", "P64", "TX", "P256")
    loaded = {n: E.load(os.path.join(SCR, E.MEMBERS[n].format(k=0))) for n in names}
    ref = E.make_sets(SEEDS)                      # frozen construction, with oracles and the metric masks
    rng = np.random.default_rng(20261222)
    tsum = {}
    for sn, (tok, xs, info) in raw.items():
        u, obs = info["u"], info["obs"]; B, Tn = u.shape
        tm = {}
        ds = pipeline(u, xs, obs, tm)
        assert (ds["tok"] == tok).all() and (ds["tok"] == ref[sn]["tok"]).all() and (xs == ref[sn]["xs"]).all()
        assert (ds["growth"] == ref[sn]["growth"]).all() and (ds["repair"] == ref[sn]["repair"]).all()
        pr = {}
        for n in names:
            pr[n], tm["net_" + n] = E.predict(*loaded[n], ds)
        w, q = systems(pr, ds, tm)
        for k, v in tm.items():
            tsum[k] = tsum.get(k, 0.0) + v
        # ---- A: prefix test
        cut = rng.integers(1, Tn - 1, B)                               # per-sequence cut, 1..22
        pos = np.arange(Tn)[None, :]
        keep = pos <= cut[:, None]
        resA = {}
        for variant in ("random", "all_revealed"):
            xs2 = np.where(pos >= cut[:, None], rng.integers(0, M, (B, Tn)), xs)
            new_obs = (rng.random((B, Tn)) < 0.35) if variant == "random" else np.ones((B, Tn), bool)
            obs2 = np.where(pos >= cut[:, None], new_obs, obs)
            u2 = np.where(pos > cut[:, None], rng.integers(0, M, (B, Tn)), u)
            ds2 = pipeline(u2, xs2, obs2)
            assert (np.where(keep, ds2["tok"] != ds["tok"], False)).sum() == 0
            changed = float((np.where(~keep, ds2["tok"] != ds["tok"], False)).any(1).mean())
            pr2 = {n: E.predict(*loaded[n], ds2)[0] for n in names if n != "P256"}
            w2, q2 = systems(pr2, ds2)
            r = {"share_seq_with_changed_suffix": changed,
                 "members": {n: prefix_max(pr[n], pr2[n], keep) for n in pr2},
                 "events": {e: int(np.where(keep, ds[e] != ds2[e], False).sum()) for e in ("growth", "repair", "trig", "grown")},
                 "tool_inputs": {"lazy_F": prefix_max(np.abs(ds["lazy"][0] - ds2["lazy"][0]).max(-1), 0 * keep, keep),
                                 "lazy_ctx": prefix_max(np.abs(ds["lazy"][1] - ds2["lazy"][1]).max(-1), 0 * keep, keep),
                                 "rec_F": prefix_max(np.abs(ds["rec"][0] - ds2["rec"][0]).max(-1), 0 * keep, keep),
                                 "rec_ctx": prefix_max(np.abs(ds["rec"][1] - ds2["rec"][1]).max(-1), 0 * keep, keep),
                                 "lazy_flag": prefix_max(ds["lazy"][2], ds2["lazy"][2], keep),
                                 "rec_flag": prefix_max(ds["rec"][2], ds2["rec"][2], keep)},
                 "weights": {n: prefix_max(w[n], w2[n], keep[None]) for n in w},
                 "mixtures": {n: prefix_max(q[n], q2[n], keep) for n in q}}
            resA[variant] = r
        res["A"][sn] = resA
        # ---- B: bounds on this set
        rs = ref[sn]; allm = np.ones((B, Tn), bool)
        G, P = pr["LX0"], pr["P64"]

        def loss(p, mask):
            return np.where(mask, W.nll(p, xs), 0.0).sum(-1)

        rb = {}
        best_rev = np.minimum(loss(G, obs), loss(P, obs))
        rb["full_revealed_regret_max"] = float((loss(q["GP_FULL"], obs) - best_rev).max())
        seg = W.last_event(ds["growth"]); worst = -np.inf; nseg = []
        for st in (0, 1):
            m = obs & ((seg > 0) == bool(st))
            has = ((seg > 0) == bool(st)).any(1)
            reg = loss(q["GP_RESET"], m) - np.minimum(loss(G, m), loss(P, m))
            worst = max(worst, float(reg[has].max())) if has.any() else worst
        rb["reset_segment_revealed_regret_max"] = worst
        rb["segments_per_seq_mean"] = float(1 + ((seg > 0).any(1) & (seg[:, 0] == 0)).mean())
        best_all = np.minimum(loss(G, allm), loss(P, allm))
        for n in ("GP_FULL", "GP_RESET", "GP_SPEC"):
            reg = loss(q[n], allm) - best_all
            rb[n + "_allpos_regret"] = {"mean": float(reg.mean()), "max": float(reg.max()),
                                        "share_over_ln2": float((reg > LN2).mean()),
                                        "share_over_2ln2": float((reg > 2 * LN2).mean())}
        dsm = dict(rs)
        rb["GP_RESET_summary"] = E.summarise(q["GP_RESET"], dsm)
        rb["GP_CLEARG_summary"] = E.summarise(q["GP_CLEARG"], dsm)
        rb["weight_G"] = {n: E.weight_diag(w[n], dsm) for n in ("GP_RESET", "GP_CLEARG")}
        res["B"][sn] = rb
        # ---- C: growth position and replay size
        gseq = ds["grown"].any(1)
        gpos = ds["growth"].argmax(1)[gseq]
        aff = len(tasks8._rows("AFF")) * M; gram = sum(len(tasks8._rows(n)) for n in tasks6.GRAMMAR) * M
        res["C"][sn] = {"seconds": tm, "share_seq_grown": float(gseq.mean()),
                        "growth_pos_mean": float(gpos.mean()) if gseq.any() else None,
                        "growth_pos_max": int(gpos.max()) if gseq.any() else None,
                        "steady_hyp_steps_per_pos": gram, "aff_hyp_steps_per_pos": aff,
                        "replay_hyp_steps_at_growth_mean": float(((gpos + 1) * aff).mean()) if gseq.any() else None,
                        "replay_hyp_steps_at_growth_max": int(((gpos + 1) * aff).max()) if gseq.any() else None}
        print(sn, "done", flush=True)
    # ---- B1: the reviewer's witness
    p1 = np.zeros((1, 2, M)); p1[..., 0] = 1.0
    p2 = np.zeros((1, 2, M)); p2[..., 1] = 1.0
    dsw = {"xs": np.zeros((1, 2), int), "obs": np.zeros((1, 2), bool)}
    ww = W.full([p1, p2], dsw); qw = W.mix([p1, p2], ww)
    res["B"]["witness"] = {"weights": ww[:, 0].tolist(), "mixture_loss_all_positions": float(W.nll(qw, dsw["xs"]).sum()),
                           "best_member_loss_all_positions": float(W.nll(p1, dsw["xs"]).sum()),
                           "revealed_positions": int(dsw["obs"].sum()), "ln2": LN2}
    # ---- C totals
    e2e = {"GP_RESET": tsum["tool_lazy"] + tsum["net_LX0"] + tsum["net_P64"] + tsum["weigh_GP_RESET"],
           "GP_SPEC": tsum["tool_lazy"] + tsum["net_LX0"] + tsum["net_P64"] + tsum["weigh_GP_SPEC"],
           "TP_FULL": tsum["tool_repair"] + tsum["net_TX"] + tsum["net_P64"] + tsum["weigh_TP_FULL"],
           "LX0_alone": tsum["tool_lazy"] + tsum["net_LX0"], "P64_alone": tsum["net_P64"], "P256_alone": tsum["net_P256"]}
    res["C"]["total_seconds"] = tsum; res["C"]["end_to_end_seconds"] = e2e
    res["C"]["GP_RESET_over_P256"] = e2e["GP_RESET"] / e2e["P256_alone"]
    res["C"]["overhead_over_two_passes"] = (tsum["tool_lazy"] + tsum["weigh_GP_RESET"]) / (tsum["net_LX0"] + tsum["net_P64"])
    # ---- verdicts
    A = res["A"]; sets = list(raw)
    real = [n for n in ("GP_FULL", "GP_RESET", "GP_SPEC", "GSP_RESET", "TP_FULL", "TP_RESETR")]
    a1 = all(max(list(A[s][v]["members"].values()) + [A[s][v]["weights"][n] for n in real]
                 + [A[s][v]["mixtures"][n] for n in real + ["GP_RESETL"]]
                 + list(A[s][v]["tool_inputs"].values())) <= 1e-6
             and sum(A[s][v]["events"].values()) == 0 for s in sets for v in A[s])
    a2 = all(A[s][v]["weights"]["CTRL_LEAKY"] > 1e-3 for s in sets for v in A[s])
    wt = res["B"]["witness"]
    b1 = (wt["mixture_loss_all_positions"] - wt["best_member_loss_all_positions"] > LN2 and wt["revealed_positions"] == 0
          and abs(wt["weights"][0][0] - 0.5) < 1e-12)
    b2 = all(res["B"][s]["full_revealed_regret_max"] <= LN2 + 1e-9
             and res["B"][s]["reset_segment_revealed_regret_max"] <= LN2 + 1e-9 for s in sets)
    b3 = float(np.mean([res["B"][s]["GP_RESET_allpos_regret"]["share_over_ln2"] for s in sets]))
    o, f = res["B"]["OUT"], res["B"]["FAR"]

    def kmean(r, key, kinds):
        v = [r[k + key] for k in kinds if r.get(k + key) is not None]
        return float(np.mean(v))

    wg = [o["weight_G"]["GP_CLEARG"][k]["grown"] for k in o["weight_G"]["GP_CLEARG"]]
    b4 = {"weight_G_after_growth_OUT": float(np.mean(wg)),
          "OUT_after_grown": [kmean(o["GP_CLEARG_summary"], "_after_grown", ("negoff", "quad")),
                              kmean(o["GP_RESET_summary"], "_after_grown", ("negoff", "quad"))],
          "FIB_after": [f["GP_CLEARG_summary"]["fib_after"], f["GP_RESET_summary"]["fib_after"]]}
    b4["held"] = bool(b4["weight_G_after_growth_OUT"] >= 0.95 and b4["OUT_after_grown"][0] < b4["OUT_after_grown"][1]
                      and b4["FIB_after"][0] >= b4["FIB_after"][1] + 0.5)
    res["verdicts"] = {"A1": bool(a1), "A2": bool(a2), "B1": bool(b1), "B2": bool(b2),
                       "B3": {"share_over_ln2_mean_of_sets": b3, "held": bool(b3 >= 0.05)}, "B4": b4,
                       "C1": {"ratio": res["C"]["GP_RESET_over_P256"], "held": bool(res["C"]["GP_RESET_over_P256"] <= 0.5)},
                       "C2": {"overhead": res["C"]["overhead_over_two_passes"],
                              "held": bool(res["C"]["overhead_over_two_passes"] <= 0.15)}}
    json.dump(res, open(OUT, "w"), indent=1)
    print(json.dumps(res["verdicts"], indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

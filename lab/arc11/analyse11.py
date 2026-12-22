"""ARC-11 analysis. python3 -s analyse11.py <predictions.npz> <out.json> <positions.npz>

Reads the predictions build11.py saved for five sets and three seeds, and measures three things.
  A. Every configuration runs and is graded (log loss): does memory across problems improve evidence weighting?
     What does a declared change of one configuration do to that memory?
  B. What a second configuration adds: competence, or only calibration?
  C. One configuration answers each question, or none does: learned choice, abstention, acceptance after the run,
     and declared version changes.

Roles: G = LX0 (the model with the growing tool), S = LXS (its sibling), P = P64 (plain), T = TX (the model with the
repairing tool), B = P256 (the 16x plain model), TOOL = the growing tool's own predictive, G+1 = LX0 of the next seed.

The stream: the five sets concatenated (10,000 episodes) in a seeded order. For C, each episode asks one question:
the state at a position drawn from 3..23. The controller sees what the tool announces at that position. An answer
is a configuration's most probable state. Whether it was right is reported to the controller only if the world
reveals that state (obs). STREAMS streams per seed, each with its own order, positions and controller seed.

<positions.npz> receives, per seed, whether each role was right at every position, with states and masks, so that
B and C can be re-scored without the models."""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "ctrl"))
import mem11 as Mm
from controller import Selection

SETS = ("ID", "NOVEL", "OUT", "TRI", "FAR")
ROLE = {"G": "LX0", "S": "LXS", "P": "P64", "T": "TX", "B": "P256"}
STREAMS = 10
CHANGE_AT = 5000
FLOOR, PROBE = 0.5, 0.05
ACCEPT_FLOORS = (0.5, 0.8)
CONF_BANDS = (0.3, 0.5, 0.7, 0.9, 0.99)


def load(path):
    z = np.load(path); return {k: z[k] for k in z.files}


def stream(c, k):
    cat = lambda key: np.concatenate([c[f"{sn}/{key}"] for sn in SETS])
    d = {"obs": cat("obs"), "state": cat("state").astype(int), "kind": cat("kind"), "bad": cat("bad"), "grown": cat("grown"),
         "nll_orc": cat("nll_orc"), "xs": cat("xs").astype(int), "ok_orc": cat("ok_orc"),
         "set": np.repeat(np.arange(5), [len(c[f"{sn}/obs"]) for sn in SETS])}
    g = d["grown"]; d["growth"] = g & ~np.concatenate([np.zeros_like(g[:, :1]), g[:, :-1]], 1)
    d["p"] = {r: cat(f"p_{m}_s{k}").astype(np.float64) for r, m in ROLE.items()}
    d["p"]["G+1"] = cat(f"p_LX0_s{(k + 1) % 3}").astype(np.float64)
    d["p"]["TOOL"] = cat("p_TOOL").astype(np.float64)
    x = d["xs"][..., None]
    d["ll"] = {r: np.log(np.take_along_axis(p, x, -1)[..., 0] + 1e-12) for r, p in d["p"].items()}   # ARC-10's convention
    d["ok"] = {r: p.argmax(-1) == d["xs"] for r, p in d["p"].items()}
    d["conf"] = {r: p.max(-1) for r, p in d["p"].items()}
    return d


def mean_or_none(v):
    return float(v.mean()) if v.size else None


def metrics(lp, d):
    """Excess log loss over the exact oracle, with ARC-10's columns."""
    ex = -lp - d["nll_orc"]; o = {}
    def aft(si, kinds, which):
        vals = []
        for kd in kinds:
            m = (d["set"] == si) & (d["kind"] == kd)
            e = ex[m][:, 3:]; b = d["bad"][m][:, 3:]; g = d["grown"][m][:, 3:]
            vals.append(mean_or_none(e[b if which == "after" else (b & g if which == "grown" else b & ~g)]))
        vals = [v for v in vals if v is not None]
        return float(np.mean(vals)) if vals else None
    for si, sn in enumerate(SETS):
        o[sn] = float(ex[d["set"] == si].mean())
    o["NOVEL_after"] = aft(1, (3, 4), "after"); o["OUT_after"] = aft(2, (6, 7), "after")
    o["OUT_after_grown"] = aft(2, (6, 7), "grown"); o["OUT_after_pregrowth"] = aft(2, (6, 7), "pre")
    o["FIB_after"] = aft(4, (9,), "after"); o["SQR_after"] = aft(4, (8,), "after")
    o["combined"] = float(np.mean([o["ID"], o["NOVEL"], o["OUT"], o["FAR"]]))
    return o


def mix_pred(ps, w0):
    """Two-member mixture's predictive from the weight on member 0."""
    return w0[..., None] * ps[0] + (1 - w0[..., None]) * ps[1]


# ---------------------------------------------------------------- A
def part_a(d, order):
    o = {}
    pools = {"GP": ("G", "P"), "GSPT": ("G", "S", "P", "T")}
    for pn, roles in pools.items():
        ll = np.stack([d["ll"][r] for r in roles])
        for name in ("EQ", "MEM"):
            lp, w, n, _ = Mm.run(ll, d["obs"], d["state"], d["growth"], order, prior="equal" if name == "EQ" else "memory")
            o[f"{pn}_{name}"] = metrics(lp, d)
            if pn == "GP" and name == "EQ":
                o["GP_EQ"]["_w0"] = w[0]
            if name == "MEM":
                o[f"{pn}_MEM"]["prior_by_start_state"] = {str(s): ((n[s] + 1) / (n[s].sum() + len(roles))).tolist()
                                                         for s in range(len(n)) if n[s].sum() > 0}
                o[f"{pn}_MEM"]["segments_by_start_state"] = {str(s): float(n[s].sum()) for s in range(len(n)) if n[s].sum() > 0}
    for r in ("G", "P", "T", "B"):
        o[r] = metrics(d["ll"][r], d)
    # a declared change of configuration G between problems: the memory is carried, restarted, or both are hedged
    post = np.zeros(len(order), bool); post[order[CHANGE_AT:]] = True
    first = np.zeros(len(order), bool); first[order[CHANGE_AT:CHANGE_AT + 500]] = True
    for cn, new in (("reseed", "G+1"), ("other_model", "T")):
        llg = np.where(post[:, None], d["ll"][new], d["ll"]["G"]); ll = np.stack([llg, d["ll"]["P"]]); lps = {}
        lps["equal"] = Mm.run(ll, d["obs"], d["state"], d["growth"], order, prior="equal")[0]
        lps["carry"] = Mm.run(ll, d["obs"], d["state"], d["growth"], order)[0]
        lps["restart"] = Mm.run(ll, d["obs"], d["state"], d["growth"], order, mem_restart_at=(CHANGE_AT,))[0]
        lps["hedge"] = Mm.hedge(np.stack([lps["carry"], lps["restart"]]), d["obs"], order, start=CHANGE_AT)[0]
        o[f"change_{cn}"] = {pol: {"post_all": float(-lp[post].mean()), "post_first500": float(-lp[first].mean())} for pol, lp in lps.items()}
    return o


# ---------------------------------------------------------------- B
def part_b(d, w0):
    m = np.zeros(d["obs"].shape, bool); m[:, 3:] = True
    ok = d["ok"]; o = {"accuracy": {r: float(ok[r][m].mean()) for r in ("G", "P", "T", "S", "B", "TOOL")}}
    o["accuracy"]["oracle"] = float(d["ok_orc"][m].mean())
    mixok = mix_pred((d["p"]["G"], d["p"]["P"]), w0).argmax(-1) == d["xs"]
    o["accuracy"]["GP_mixture"] = float(mixok[m].mean())
    o["accuracy"]["G_or_P"] = float((ok["G"] | ok["P"])[m].mean()); o["accuracy"]["G_or_T"] = float((ok["G"] | ok["T"])[m].mean())
    o["by_set"] = {sn: {r: float(v[m & (d["set"] == si)[:, None]].mean()) for r, v in (("G", ok["G"]), ("P", ok["P"]), ("T", ok["T"]),
                   ("B", ok["B"]), ("GP_mixture", mixok), ("oracle", d["ok_orc"]))} for si, sn in enumerate(SETS)}
    rows = {}
    for s in range(6):
        q = m & (d["state"] == s); gw = q & ~ok["G"]
        rows[s] = {"share": float(q.sum() / m.sum()), "G": float(ok["G"][q].mean()), "P": float(ok["P"][q].mean()),
                   "T": float(ok["T"][q].mean()), "oracle": float(d["ok_orc"][q].mean()),
                   "n_G_wrong": int(gw.sum()), "P_right_given_G_wrong": float(ok["P"][gw].mean()),
                   "T_right_given_G_wrong": float(ok["T"][gw].mean()), "oracle_right_given_G_wrong": float(d["ok_orc"][gw].mean())}
    o["by_state"] = rows
    gw = m & ~ok["G"]
    o["P_right_given_G_wrong"] = float(ok["P"][gw].mean()); o["T_right_given_G_wrong"] = float(ok["T"][gw].mean())
    o["oracle_right_given_G_wrong"] = float(d["ok_orc"][gw].mean())
    return o


# ---------------------------------------------------------------- C
def selective(okv, signal, coverage):
    """Accuracy on the `coverage` share of questions with the highest signal (ties by order)."""
    n = int(round(coverage * len(okv))); idx = np.argsort(-signal, kind="stable")[:n]
    return float(okv[idx].mean()) if n else None


def run_selection(d, order, qpos, arms, seed, floor=None, probe=0.0, change=None, policy=None, thompson=True, use_state=True):
    """One pass over the stream. arms: role names; change = (arm, new role) from stream index CHANGE_AT.
    Returns per-question arrays in stream order: answered, correct, arm index (-1 = abstained)."""
    N = len(order); ctrl = Selection(arms, thompson=thompson, seed=seed, floor=floor, probe=probe)
    ans = np.zeros(N, bool); cor = np.zeros(N, bool); arm = np.full(N, -1)
    for j, i in enumerate(order):
        if change is not None and j == CHANGE_AT:
            ctrl.declare_change(change[0], 1, policy)
        t = int(qpos[i]); s = int(d["state"][i, t]) if use_state else 0
        a = ctrl.decide(s)
        if a is None:
            continue
        role = change[1] if (change is not None and j >= CHANGE_AT and a == change[0]) else a
        good = bool(d["ok"][role][i, t])
        ctrl.report(s, a, success=good if d["obs"][i, t] else None)
        ans[j] = True; cor[j] = good; arm[j] = arms.index(a)
    return ans, cor, arm, ctrl


def part_c(d, k):
    N, T = d["obs"].shape; o = {"streams": []}
    for r in range(STREAMS):
        rng = np.random.default_rng(1000 * (k + 1) + r); order = rng.permutation(N); qpos = rng.integers(3, T, N)
        at = lambda a: a[order, qpos[order]]                 # per question, in stream order
        st = at(d["state"]); row = {}
        okq = {x: at(d["ok"][x]) for x in ("G", "P", "T", "B", "G+1")}; okq["oracle"] = at(d["ok_orc"])
        row["always"] = {x: float(v.mean()) for x, v in okq.items()}
        best = {s: max(("G", "T", "P"), key=lambda a: okq[a][st == s].mean()) for s in range(6)}
        row["best_arm_per_state_hindsight"] = float(np.mean([okq[best[s]][j] for j, s in enumerate(st)]))
        row["best_arm_per_state"] = best
        # learned choice among three configurations (Thompson sampling), with and without the announced state
        for name, kw in (("thompson_state", dict()), ("thompson_no_state", dict(use_state=False))):
            ans, cor, arm, _ = run_selection(d, order, qpos, ["G", "T", "P"], seed=r, **kw)
            row[name] = {"all": float(cor.mean()), "first_1000": float(cor[:1000].mean()), "second_half": float(cor[N // 2:].mean()),
                         "share_by_arm": [float((arm == a).mean()) for a in range(3)]}
        # abstention: the same controller with a floor; second half of the stream
        ans, cor, arm, ctrl = run_selection(d, order, qpos, ["G", "T", "P"], seed=r, floor=FLOOR, probe=PROBE)
        h = slice(N // 2, N); cov = float(ans[h].mean())
        ab = {"coverage": cov, "selective_accuracy": float(cor[h][ans[h]].mean()),
              "abstained_by_state": [float((~ans[h])[st[h] == s].mean()) for s in range(6)],
              "accuracy_of_G_on_abstained": float(okq["G"][h][~ans[h]].mean())}
        confG = at(d["conf"]["G"])[h]; w0 = at(d["_w0"])[h]
        pm = w0[:, None] * at(d["p"]["G"])[h] + (1 - w0[:, None]) * at(d["p"]["P"])[h]
        ab["G_always"] = float(okq["G"][h].mean())
        ab["G_own_confidence_same_coverage"] = selective(okq["G"][h], confG, cov)
        ab["GP_mixture_confidence_same_coverage"] = selective(pm.argmax(-1) == at(d["xs"])[h], pm.max(-1), cov)
        agree = at(d["p"]["G"])[h].argmax(-1) == at(d["p"]["P"])[h].argmax(-1)
        ab["G_P_agree"] = {"coverage": float(agree.mean()), "selective_accuracy": float(okq["G"][h][agree].mean()),
                           "G_own_confidence_same_coverage": selective(okq["G"][h], confG, float(agree.mean()))}
        ab["B_always"] = float(okq["B"][h].mean()); ab["B_own_confidence_same_coverage"] = selective(okq["B"][h], at(d["conf"]["B"])[h], cov)
        row["abstention"] = ab
        # acceptance after the run: G has answered; keep the answer or withhold it, from a record per announced
        # state, where the state is the tool's state alone or the tool's state with G's own confidence band
        row["acceptance"] = {}
        band = np.digitize(at(d["conf"]["G"]), CONF_BANDS)
        for fl in ACCEPT_FLOORS:
            for sig, key in (("tool_state", st), ("tool_state_and_confidence", st * 10 + band), ("confidence", band)):
                ctrl = Selection(["G"], seed=r, floor=fl, probe=PROBE); ans = np.zeros(N, bool)
                oq = at(d["obs"])
                for j in range(N):
                    if ctrl.decide(int(key[j])) is not None:
                        ans[j] = True; ctrl.report(int(key[j]), "G", success=bool(okq["G"][j]) if oq[j] else None)
                cv = float(ans[h].mean())
                row["acceptance"][f"{sig}_floor{fl}"] = {"coverage": cv, "selective_accuracy": float(okq["G"][h][ans[h]].mean()) if ans[h].any() else None,
                                                         "G_own_confidence_same_coverage": selective(okq["G"][h], confG, cv)}
        # a declared change of configuration G at question CHANGE_AT: it loses its tool (outage: G answers as
        # P does), or it is replaced by the same model from another training seed (reseed). No abstention.
        row["change"] = {}
        for cn, new in (("outage", "P"), ("reseed", "G+1")):
            post = {"G": okq[new], "T": okq["T"], "P": okq["P"]}; sp = st[CHANGE_AT:]
            bestp = {s: max(("G", "T", "P"), key=lambda a: post[a][CHANGE_AT:][sp == s].mean()) for s in range(6)}
            ceil = np.array([post[bestp[s]][CHANGE_AT + j] for j, s in enumerate(sp)])
            res = {"hindsight": {"first_250": float(ceil[:250].mean()), "first_1000": float(ceil[:1000].mean()), "all": float(ceil.mean())}}
            for pol in ("carry", "restart", "hedge"):
                ans, cor, arm, _ = run_selection(d, order, qpos, ["G", "T", "P"], seed=r, change=("G", new), policy=pol)
                c = cor[CHANGE_AT:]
                res[pol] = {"first_250": float(c[:250].mean()), "first_1000": float(c[:1000].mean()), "all": float(c.mean()),
                            "share_G_first_250": float((arm[CHANGE_AT:CHANGE_AT + 250] == 0).mean())}
            row["change"][cn] = res
        o["streams"].append(row)
    return o


def strip(o):
    if isinstance(o, dict):
        return {str(k): strip(v) for k, v in o.items() if not str(k).startswith("_")}
    if isinstance(o, (list, tuple)):
        return [strip(v) for v in o]
    if isinstance(o, (np.floating, np.integer, np.bool_)):
        return o.item()
    return o


def main(cache, out, pos_out):
    c = load(cache); res = {}; pos = {}
    for k in range(3):
        t0 = time.time(); d = stream(c, k)
        order = np.random.default_rng(100 + k).permutation(len(d["obs"]))
        A = part_a(d, order); d["_w0"] = A["GP_EQ"]["_w0"]
        res[f"seed{k}"] = {"A": A, "B": part_b(d, d["_w0"]), "C": part_c(d, k)}
        if k == 0:
            for key in ("obs", "state", "kind", "set", "xs", "ok_orc"):
                pos[key] = d[key].astype(np.int8)
        for r in ("G", "S", "P", "T", "B", "TOOL"):
            pos[f"ok_{r}_s{k}"] = d["ok"][r]
        pos[f"conf_G_s{k}"] = np.round(d["conf"]["G"] * 1000).astype(np.int16)
        print("seed", k, round(time.time() - t0, 1), "s", flush=True)
    json.dump(strip(res), open(out, "w"), indent=1)
    np.savez_compressed(pos_out, **pos)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])

"""ARC-12 analysis. python3 -s analyse12.py <predictions.npz> <out.json> [positions.npz]

Systems, for each model seed:
  G         the tool model fed by ARC-08's LAZY tool, as trained
  G12       the same frozen weights fed by the ladder tool
  P         the plain model
  TOOL      the ladder tool alone, smoothed (0.95 tool + 0.05 uniform)
  GP_RESET  ARC-10's system: G and P weighed by evidence, restarted when LAZY grows
  G12P      G12 and P weighed by evidence, restarted at every growth of the ladder
On the first NF sequences of each set, where the flat tool was computed:
  FLAT, GF, GFP   the flat tool smoothed, the frozen weights fed by it, and GF with P weighed by evidence
Ladder state of a position: 0 grammar, 1 affine, 2 one library term, 3 two terms, 4 spent.

With a third argument, also writes whether each system was right at every position, with the states, the
revealed mask and the kinds, so that the accuracy tables can be re-scored without the models."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(LAB, "arc11")); sys.path.insert(0, os.path.join(LAB, "ctrl"))
import mem11  # noqa: E402
from controller import Selection  # noqa: E402

STREAMS = 10
FLOOR, PROBE = 0.5, 0.05
SYS = ("G", "G12", "P", "TOOL", "GP_RESET", "G12P")
SUB = ("FLAT", "GF", "GFP", "TOOL", "G12", "G12P", "GP_RESET")


def nll(p, xs):
    return -np.log(np.take_along_axis(p, xs[..., None], -1)[..., 0] + 1e-12)


def starts(flag_or_level):
    """Positions where an integer level changes (a boolean array is a level)."""
    v = flag_or_level.astype(int); ch = np.zeros(v.shape, bool); ch[:, 1:] = v[:, 1:] != v[:, :-1]
    return ch


def mixture(ps, xs, obs, struct):
    """Equal-prior evidence weighting over the predictors ps, restarted where struct is True (ARC-10's rule)."""
    ll = np.stack([-nll(p, xs) for p in ps]); N = len(xs)
    _, w, _, _ = mem11.run(ll, obs, np.zeros(xs.shape, int), struct, np.arange(N), prior="equal")
    return sum(w[i][..., None] * ps[i] for i in range(len(ps))), w


def measure(p, xs, orc, kind, state, names):
    ex = nll(p, xs) - nll(orc, xs); ok = p.argmax(-1) == xs
    return {"excess": float(ex.mean()), "acc": float(ok[:, 3:].mean()),
            "by_kind": {names[str(int(q))]: [float(ex[kind == q].mean()), float(ok[kind == q][:, 3:].mean())] for q in np.unique(kind)},
            "by_state": {str(int(s)): [float(ex[state == s].mean()), float(ok[state == s].mean()), int((state == s).sum())] for s in np.unique(state)}}


def selective(ok, conf, coverage):
    """Accuracy when only the most confident `coverage` share of the questions is answered (hindsight threshold)."""
    n = int(round(coverage * len(ok)))
    return float(ok[np.argsort(-conf, kind="stable")[:n]].mean()) if n else None


def withhold(ok, conf, state, obs, k, r):
    """One question per episode at a position drawn from 3..23. The controller sees the ladder state, answers or
    withholds, and learns whether the answer was right only when that state is revealed."""
    rng = np.random.default_rng(1000 * (k + 1) + r); N = len(ok); order = rng.permutation(N); pos = rng.integers(3, 24, N)
    ctl = Selection(["system"], floor=FLOOR, probe=PROBE, seed=r)
    q_ok = ok[order, pos[order]]; q_conf = conf[order, pos[order]]; q_state = state[order, pos[order]]; q_obs = obs[order, pos[order]]
    ans = np.zeros(N, bool)
    for j in range(N):
        s = int(q_state[j])
        if ctl.decide(s) is not None:
            ans[j] = True; ctl.report(s, "system", bool(q_ok[j]) if q_obs[j] else None)
    h = slice(N // 2, N); a = ans[h]; cov = float(a.mean())
    return {"coverage": cov, "selective_accuracy": float(q_ok[h][a].mean()), "always": float(q_ok[h].mean()),
            "own_confidence_same_coverage": selective(q_ok[h], q_conf[h], cov),
            "withheld_by_state": [float((~a)[q_state[h] == s].mean()) if (q_state[h] == s).any() else None for s in range(5)],
            "share_by_state": [float((q_state[h] == s).mean()) for s in range(5)],
            "accuracy_on_withheld": float(q_ok[h][~a].mean()) if (~a).any() else None}


def main(path, outp, posp=None):
    Z = np.load(path); meta = json.loads(str(Z["meta"])); names = meta["names"]; NF = meta["NF"]; pos = {}
    sets = [sn for sn in meta["sets"]]; res = {"meta": meta, "seeds": {}}
    for k in range(3):
        R = {}; pool = {n: [] for n in ("ok", "conf", "state", "obs")}
        for sn in sets:
            g = lambda key: Z[f"{sn}/{key}"]
            xs = g("xs").astype(int); obs = g("obs"); kind = g("kind"); orc = g("orc").astype(float)
            rung = g("rung").astype(int); spent = g("spent"); state = np.where(spent, 4, rung)
            P = {"G": g(f"p_G_s{k}").astype(float), "G12": g(f"p_G12_s{k}").astype(float), "P": g(f"p_P_s{k}").astype(float),
                 "TOOL": 0.95 * g("p_TOOL").astype(float) + 0.05 / 7}
            grown = g("grown"); st_lazy = starts(grown); st_lazy[:, 0] = grown[:, 0]
            P["GP_RESET"], _ = mixture([P["G"], P["P"]], xs, obs, st_lazy)
            P["G12P"], w = mixture([P["G12"], P["P"]], xs, obs, starts(rung))
            r = {n: measure(P[n], xs, orc, kind, state, names) for n in SYS}
            r["ORC"] = {"acc": float((orc.argmax(-1) == xs)[:, 3:].mean()),
                        "by_kind": {names[str(int(q))]: float((orc.argmax(-1) == xs)[kind == q][:, 3:].mean()) for q in np.unique(kind)},
                        "by_state": {str(int(s)): float((orc.argmax(-1) == xs)[state == s].mean()) for s in np.unique(state)}}
            r["state_share"] = (np.bincount(state.ravel(), minlength=5) / state.size).tolist()
            r["weight_on_G12_by_state"] = {str(int(s)): float(w[0][state == s].mean()) for s in np.unique(state)}
            second = (rung >= 2).any(1)
            r["identical_where_no_second_growth"] = float(abs(P["G12P"][~second] - P["GP_RESET"][~second]).max()) if (~second).any() else 0.0
            r["share_sequences_second_growth"] = float(second.mean())
            r["max_rung_by_kind"] = {names[str(int(q))]: int(np.where(spent, 4, rung)[kind == q].max()) for q in np.unique(kind)}
            # the flat tool, on the first NF sequences
            f = slice(0, NF); xf, of_, kf, sf = xs[f], obs[f], kind[f], state[f]
            Q = {"FLAT": 0.95 * g("p_FLAT").astype(float) + 0.05 / 7, "GF": g(f"p_GF_s{k}").astype(float)}
            Q["GFP"], _ = mixture([Q["GF"], P["P"][f]], xf, of_, np.zeros(xf.shape, bool))
            for n in ("TOOL", "G12", "G12P", "GP_RESET"):
                Q[n] = P[n][f]
            r["sub"] = {n: measure(Q[n], xf, orc[f], kf, sf, names) for n in SUB}
            R[sn] = r
            if k == 0:
                pos[f"{sn}/state"] = state.astype(np.int8); pos[f"{sn}/obs"] = obs; pos[f"{sn}/kind"] = kind.astype(np.int8)
                pos[f"{sn}/ok_ORC"] = orc.argmax(-1) == xs; pos[f"{sn}/ok_TOOL"] = P["TOOL"].argmax(-1) == xs
            for n in ("G", "G12", "P", "GP_RESET", "G12P"):
                pos[f"{sn}/ok_{n}_s{k}"] = P[n].argmax(-1) == xs
            pool["ok"].append(P["G12P"].argmax(-1) == xs); pool["conf"].append(P["G12P"].max(-1)); pool["state"].append(state); pool["obs"].append(obs)
        for n in ("GP_RESET", "G12P", "G", "G12"):
            R[f"combined4/{n}"] = float(np.mean([R[sn][n]["excess"] for sn in ("ID", "NOVEL", "OUT", "FAR")]))
        pl = {n: np.concatenate(v) for n, v in pool.items()}
        R["withhold"] = [withhold(pl["ok"], pl["conf"], pl["state"], pl["obs"], k, r) for r in range(STREAMS)]
        res["seeds"][str(k)] = R; print("seed", k, flush=True)
    json.dump(res, open(outp, "w"))
    if posp:
        np.savez_compressed(posp, **pos)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)

"""RC as coded (EM, at most 500 steps, stops on the noise and the mean only) against the same EM run long, and against the learner's line with no drift (same model, REML)"""
import numpy as np, math, sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import real18 as R
DATA = os.path.join(HERE, "..", "data")
sets = {"grunfeld": ("plm__Grunfeld.csv", "firm", "year", "value+capital", "inv"), "gasoline": ("plm__Gasoline.csv", "country", "year", "lincomep+lrpmg+lcarpcap", "lgaspcar")}

def rc_trace(Z, y, Ze, iters):
    n, N, d = Z.shape; A = np.concatenate([np.ones((n, N, 1)), Z], -1); Ae = np.concatenate([np.ones((n, Ze.shape[1], 1)), Ze], -1); k = d + 1; S = np.eye(k); s2 = 0.1; m = np.zeros(k); AtA = A.transpose(0, 2, 1) @ A; Aty = np.einsum("nik,ni->nk", A, y); stop = None; out = {}
    def ll(m, S, s2):
        C = A @ S @ A.transpose(0, 2, 1) + s2 * np.eye(N); r = y - A @ m; return float(-0.5 * (np.linalg.slogdet(C)[1].sum() + np.einsum("ni,nij,nj->", r, np.linalg.inv(C), r)))
    for it in range(iters):
        Si = np.linalg.inv(S + 1e-10 * np.eye(k)); V = np.linalg.inv(Si[None] + AtA / s2); beta = np.einsum("nkl,nl->nk", V, (Si @ m)[None] + Aty / s2); m1 = beta.mean(0); dv = beta - m1
        S1 = (V.sum(0) + dv.T @ dv) / n; r = y - np.einsum("nik,nk->ni", A, beta); s1 = float(((r * r).sum() + np.einsum("nik,nkl,nil->", A, V, A)) / (n * N))
        done = abs(s1 - s2) / s2 + float(np.abs(m1 - m).max()) < 1e-7; m, S, s2 = m1, S1, max(s1, 1e-10)
        if (done and stop is None) or it + 1 in (500, iters):
            out[it + 1] = (np.einsum("ntk,nk->nt", Ae, beta), ll(m, S, s2), math.sqrt(s2), np.sqrt(np.diag(S)))
            if done and stop is None:
                stop = it + 1
    return out, stop

for which in sys.argv[1:]:
    f, idc, oc, xcs, yc = sets[which]; subj = R.load(os.path.join(DATA, f), idc, oc, xcs, yc); d = len(xcs.split("+")); N, keep = R.plan(subj, d)
    for mode, seed in [("shared", 1), ("spread", 1), ("spread", 2), ("spread", 3)]:
        Xtr, otr, ytr, Xte, ote, yte, ok = R.fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"])); Z, Ze, _, _ = F.coords(Xtr, Xte)
        rm = lambda p: float(np.sqrt(np.nanmean(np.where(ok, p - yte, np.nan) ** 2)))
        coded = rm(R.rc(Z, ytr, Ze)); out, stop = rc_trace(Z, ytr, Ze, 40000); t18 = rm(F.tool(Xtr, ytr, Xte, otr, ote, seed, only="line", parts=())[0])
        print(f"{which} {mode} {seed}: RC coded {coded:.4f}; criterion met at step {stop}; " + "; ".join(f"after {k_} steps rmse {rm(v[0]):.4f} loglik {v[1]:.3f} noise {v[2]:.4f} spread {np.round(v[3], 3)}" for k_, v in sorted(out.items())) + f" | learner's line without drift (REML) {t18:.4f} | OWN {rm(R.own(Z, ytr, Ze)):.4f}", flush=True)

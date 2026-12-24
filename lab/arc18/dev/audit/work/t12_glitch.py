"""where the jump in J comes from: the terms of J step by step for the additive kind, control, Gasoline shared, fold 0"""
import numpy as np, math, sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import real18 as R
DATA = os.path.join(HERE, "..", "data")
f, idc, oc, xcs, yc = ("plm__Gasoline.csv", "country", "year", "lincomep+lrpmg+lcarpcap", "lgaspcar"); subj = R.load(os.path.join(DATA, f), idc, oc, xcs, yc); d = 3; N, keep = R.plan(subj, d)
mode, seed = "shared", 1
Xtr, otr, ytr, Xte, ote, yte, ok = R.fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"]))
g = np.random.default_rng([seed, 181]); who = g.permutation(len(Xtr)); perm = np.argsort(g.random(Xtr.shape[:2]), 1); Xtr = np.take_along_axis(Xtr[who], perm[:, :, None], 1); Xte = Xte[who]
n = len(Xtr); cand, A, Ae, logs = F.kinds(Xtr, Xte); fold = np.random.default_rng([seed, 18]).permutation(n) % min(F.FOLDS, n); Gs, Ges = F.drift(otr, ote, (1, 2))
name, Z, Ze, blocks = [c for c in cand if c[0] == "additive"][0]; tr = fold != 0; Z, A, y = Z[tr], A[tr], ytr[tr]; Gs = [G[tr] for G in Gs]
k = A.shape[-1]; S, s2, ts, c2 = np.eye(k), 0.1, [0.01] * len(Gs), [1.0] * len(blocks)
for it in range(int(sys.argv[1])):
    J, w = crit(Z, blocks, A, Gs, y, S, s2, ts, c2)
    if it >= int(sys.argv[2]):
        ev = np.linalg.eigvalsh(w["H"]); th = w["th"]; quad = float((w["r"] * w["a"]).sum()); pen = float(th @ w["P"] @ th); ldC = float(np.linalg.slogdet(w["C"])[1].sum()); sg, ldH = np.linalg.slogdet(w["H"]); 
        # the same solution through a pseudo-inverse that drops the ridge-only directions
        Hn = w["H"] - 1e-8 * np.eye(len(th)); u, sv, vt = np.linalg.svd(Hn); r_ = int((sv > 1e-10 * sv[0]).sum()); thp = (vt[:r_].T / sv[:r_]) @ (u[:, :r_].T @ np.einsum("nqj,nj->q", w["ZtCi"], y)); rp = y - Z @ thp
        print(f"step {it:3d} J {J:.4f} | r'Cir {quad:.4f} th'Pth {pen:.4f} log|C| {ldC:.4f} log|H| {ldH:.4f} sign {sg:+.0f} | smallest eig(H) {ev[:3]} largest {ev[-1]:.2e} | |th| {np.abs(th).max():.3e} |th pinv| {np.abs(thp).max():.3e} max|Z th - Z th_pinv| {np.abs(Z @ th - Z @ thp).max():.2e} | c2 {[float(f'{c:.3g}') for c in c2]} s2 {s2:.3g}")
    S, s2, ts, c2 = step(Z, blocks, A, Gs, y, S, s2, ts, c2, w)

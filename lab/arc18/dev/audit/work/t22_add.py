"""ADD: which penalty weight generalised cross-validation takes on the development cells, and what a wider grid would give"""
import numpy as np, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import real18 as R
DATA = os.path.join(HERE, "..", "data")
sets = {"grunfeld": ("plm__Grunfeld.csv", "firm", "year", "value+capital", "inv"), "gasoline": ("plm__Gasoline.csv", "country", "year", "lincomep+lrpmg+lcarpcap", "lgaspcar")}
def add_trace(Z, y, Ze, K=12, grid=(1e-3, 1e-2, 1e-1, 1.0, 10.0, 100.0, 1e3, 1e4)):
    n, N, d = Z.shape; Bs, Bes = [], []
    for j in range(d):
        lo, hi = min(float(Z[..., j].min()), float(Ze[..., j].min())), max(float(Z[..., j].max()), float(Ze[..., j].max())); kn = np.linspace(lo, hi if hi > lo else lo + 1.0, K); Bs.append(F.hat(Z[..., j], kn)); Bes.append(F.hat(Ze[..., j], kn))
    B = np.concatenate(Bs, -1); Be = np.concatenate(Bes, -1); Bc = (B - B.mean(1, keepdims=True)).reshape(n * N, -1); yc = (y - y.mean(1, keepdims=True)).reshape(-1); Om = np.zeros((d * K, d * K))
    for j in range(d):
        Om[j * K:(j + 1) * K, j * K:(j + 1) * K] = F.pen(K)
    out = []
    for lam in grid:
        H = np.linalg.solve(Bc.T @ Bc + lam * Om + 1e-8 * np.eye(d * K), Bc.T); c = H @ yc; df = float(np.trace(Bc @ H)) + n; rss = float(((yc - Bc @ c) ** 2).sum()); out.append((rss / max(n * N - df, 1e-9) ** 2, lam, df, (y - B @ c).mean(1)[:, None] + Be @ c))
    return out
for which in ("grunfeld", "gasoline"):
    f, idc, oc, xcs, yc = sets[which]; subj = R.load(os.path.join(DATA, f), idc, oc, xcs, yc); d = len(xcs.split("+")); N, keep = R.plan(subj, d)
    for mode, seed in [("shared", 1), ("spread", 1), ("spread", 2), ("spread", 3)]:
        Xtr, otr, ytr, Xte, ote, yte, ok = R.fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"])); Z, Ze, _, _ = F.coords(Xtr, Xte); rm = lambda p: float(np.sqrt(np.nanmean(np.where(ok, p - yte, np.nan) ** 2)))
        tr = add_trace(Z, ytr, Ze); best = min(tr, key=lambda t: t[0]); wide = add_trace(Z, ytr, Ze, grid=tuple(10.0 ** e for e in np.arange(-5, 8.01, 0.5))); bw = min(wide, key=lambda t: t[0])
        print(f"{which} {mode} {seed}: coded ADD {rm(R.add(Z, ytr, Ze)):.4f}; grid takes lam {best[1]:g} (df {best[2]:.1f} of {len(Z) * N}) rmse {rm(best[3]):.4f}; a grid from 1e-5 to 1e8 by half decades takes {bw[1]:.3g} rmse {rm(bw[3]):.4f}; held-out rmse by lam: " + " ".join(f"{t[1]:g}:{rm(t[3]):.3f}" for t in tr))

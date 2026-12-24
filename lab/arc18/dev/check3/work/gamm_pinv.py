"""real18.gamm, step for the smoothing parameters: np.linalg.pinv(Sl) at its default cutoff against the pseudo-inverse of the penalty's known rank
(q - 2^d, the rank the criterion itself uses), and what the fit's stopping point looks like in the criterion.
usage: gamm_pinv.py <audit folder> <name> <mode:seed>"""
import sys, os, time, math
import numpy as np
sys.dont_write_bytecode = True
B = sys.argv[1]; sys.path.insert(0, os.path.join(B, "work", "arc18"))
import real18 as R, fleet18 as F
SPEC = {"grunfeld": ("plm__Grunfeld.csv", "firm", "year", "value+capital", "inv"), "gasoline": ("plm__Gasoline.csv", "country", "year", "lincomep+lrpmg+lcarpcap", "lgaspcar"), "guns": ("AER__Guns.csv", "state", "year", "prisoners+density+income", "violent"),
        "produc": ("plm__Produc.csv", "state", "year", "pcap+emp+unemp", "gsp"), "cigar": ("plm__Cigar.csv", "state", "year", "price+ndi+pimin", "sales")}
name = sys.argv[2]; mode, seed = sys.argv[3].split(":"); seed = int(seed); f, idc, oc, xcs, yc = SPEC[name]; d = len(xcs.split("+")); subj = R.load(os.path.join(B, "data", f), idc, oc, xcs, yc); N, keep = R.plan(subj, d)
Xtr, otr, ytr, Xte, ote, yte, ok = R.fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"])); rm = lambda p: float(np.sqrt(np.nanmean(np.where(ok, p - yte, np.nan) ** 2)))  # noqa: E731
# the drift's own generalised inverses (fleet18.drift)
for o in (1, 2):
    D = np.diff(np.eye(F.KNOTS), o, axis=0); P = D.T @ D; Q = np.linalg.pinv(P); w, U = np.linalg.eigh(P); Qt = (U[:, o:] / w[o:]) @ U[:, o:].T; print(f"drift, differences of order {o}: largest entry of pinv {np.abs(Q).max():.3g}, largest difference from the inverse on the penalty's range {np.abs(Q - Qt).max():.1e}")
K = R.GK[d]; q = K ** d; Dm = np.diff(np.eye(K), 2, axis=0); P1 = Dm.T @ Dm; Ss = []
for j in range(d):
    m = np.ones((1, 1))
    for i in range(d): m = np.kron(m, P1 if i == j else np.eye(K))
    Ss.append(m)
rank = q - 2 ** d
def tpinv(Sl):
    w, U = np.linalg.eigh(Sl); w, U = w[::-1][:rank], U[:, ::-1][:, :rank]; return (U / w) @ U.T
for lam in ([1.0] * d, [0.3, 30.0, 3000.0][:d], [1e-3, 1.0, 1e4][:d]):
    Sl = sum(l * m for l, m in zip(lam, Ss)); sv = np.linalg.svd(Sl, compute_uv=False); A_, T_ = np.linalg.pinv(Sl), tpinv(Sl)
    print(f"lam {lam}: {q} columns, rank {rank}; singular values kept by pinv's default cutoff {int((sv > 1e-15 * sv[0]).sum())}; largest entry of pinv {np.abs(A_).max():.2e}, of the rank-{rank} inverse {np.abs(T_).max():.2e}; "
          + "tr(pinv S_j) coded / exact: " + ", ".join(f"{float((A_ * m).sum()):.4f} / {float((T_ * m).sum()):.4f}" for m in Ss) + f"; sum_j lam_j tr(.) coded {sum(l * float((A_ * m).sum()) for l, m in zip(lam, Ss)):.3f} (exact: the rank, {rank})")
# the whole fit as coded, and with the pseudo-inverse of the right rank
got = {}; climb0 = F.climb
def climb(crit, step, pack, unpack, state, *a, **k):
    out = climb0(crit, step, pack, unpack, state, *a, **k); got.setdefault("fits", []).append((out[0], crit)); return out
F.climb = climb; pinv0 = np.linalg.pinv
def run(tag):
    got.clear(); t0 = time.time(); p, info = R.run("GAMM", Xtr, otr, ytr, Xte, ote, seed); fits = [x for x in got["fits"] if len(x[0][1]) == 4 and len(x[0][1][3]) == d and x[0][1][0].shape == (d + 1, d + 1)]
    (J, st, aux), crit = max(fits, key=lambda x: x[0][0]); g = []
    for j in range(d):  # the slope of the criterion along each log smoothing parameter at the fit kept (zero at an optimum, unless the parameter is at a bound)
        up = list(st[3]); dn = list(st[3]); up[j] *= math.exp(0.05); dn[j] *= math.exp(-0.05); g.append((crit((st[0], st[1], st[2], up))[0] - crit((st[0], st[1], st[2], dn))[0]) / 0.1)
    print(f"{name} {mode} {seed}, {tag}: error {rm(p):.4f}, criterion {J:.3f}, start {info['start']}, capped {info['capped']}, evaluations {info['steps']}, smoothing {info['smoothing']}, slope of the criterion in each log smoothing parameter {[round(x, 3) for x in g]}, {time.time() - t0:.0f} s", flush=True)
    return st, crit
st, crit = run("as registered")
np.linalg.pinv = lambda a, *x, **k: tpinv(a) if a.shape == (q, q) else pinv0(a, *x, **k)
st2, crit2 = run("pseudo-inverse of rank q - 2^d")
np.linalg.pinv = pinv0

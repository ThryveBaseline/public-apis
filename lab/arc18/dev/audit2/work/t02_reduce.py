"""fleet18.reduce: does the reduced design span the same model as a full-rank parametrisation built by hand?
For the additive kind the hand-built form keeps the first block whole and takes the constant out of every other block; for a curve of a
linear combined argument it drops one straight-line column. Compared at random parameter values: the restricted criterion (difference must be
one constant per design), the fitted values at training and test rows, and a dense restricted likelihood written apart (penalised
coefficients integrated under their penalty, everything else flat). Then: designs that are nearly, not exactly, redundant."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wl import *


def dense(Z, Oms, A, Gs, y, st):
    S, s2, ts, c2 = st; n, N, k = A.shape; q = Z.shape[-1]; V = np.zeros((n * N, n * N)); Zs = Z.reshape(n * N, q); X = []
    for i in range(n):
        C = A[i] @ S @ A[i].T + s2 * np.eye(N)
        for G, t in zip(Gs, ts):
            C = C + t * G[i]
        V[i * N:(i + 1) * N, i * N:(i + 1) * N] = C
    if Oms:
        P = sum(Om / c for Om, c in zip(Oms, c2)); w, U = np.linalg.eigh(P); pos = w > 1e-9 * w.max(); V = V + Zs @ (U[:, pos] / w[pos]) @ U[:, pos].T @ Zs.T; Xf = Zs @ U[:, ~pos]
    else:
        Xf = Zs
    u, sv, _ = np.linalg.svd(Xf, full_matrices=False); Xf = u[:, sv > 1e-9 * sv.max()]; Vi = np.linalg.inv(V); M = Xf.T @ Vi @ Xf; b = np.linalg.solve(M, Xf.T @ Vi @ y.reshape(-1)); r = y.reshape(-1) - Xf @ b
    return float(-0.5 * (np.linalg.slogdet(V)[1] + np.linalg.slogdet(M)[1] + r @ Vi @ r))


def byhand(name, Z, Ze, blocks, d):
    """a full-rank form of the same column space, without any eigen-decomposition of the design"""
    q = Z.shape[-1]
    if name == "additive":
        K = blocks[0][1] - blocks[0][0]; T = np.linalg.qr(np.concatenate([np.ones((K, 1)), np.eye(K)[:, :K - 1]], 1))[0][:, 1:]; cols = [np.eye(K)] + [T] * (len(blocks) - 1)
        W = np.zeros((q, sum(c.shape[1] for c in cols))); lo = 0; lo2 = 0
        for c in cols:
            W[lo:lo + K, lo2:lo2 + c.shape[1]] = c; lo += K; lo2 += c.shape[1]
    else:
        b = int(re.findall(r"\d+", name)[-1]); K = blocks[0][1]; W = np.delete(np.eye(q), K + b - 1, axis=1)  # drop the straight-line column of the argument's second input
    Oms = []
    for lo, hi, Om in blocks:
        P = np.zeros((q, q)); P[lo:hi, lo:hi] = Om; Oms.append(W.T @ P @ W)
    return Z @ W, Ze @ W, Oms


g = np.random.default_rng(2); worst = {"crit": 0.0, "dense": 0.0, "fit": 0.0, "pred": 0.0}; rows = 0
for which, mode, seed in (("grunfeld", "spread", 1), ("grunfeld", "shared", 1), ("gasoline", "spread", 2)):
    Xtr, otr, ytr, Xte, ote, yte, ok, keep = cellarrays(which, mode, seed); cand, A, Ae, logs = F.kinds(Xtr, Xte); Gs, Ges = F.drift(otr, ote, (1, 2)); n, N, d = Xtr.shape; k = d + 1
    for name, Z, Ze, blocks in cand:
        q = Z.shape[-1]; full = np.concatenate([Z.reshape(-1, q), Ze.reshape(-1, q)]); rank = int(np.linalg.matrix_rank(np.concatenate([full] + [np.pad(Om, ((lo, q - hi), (lo, q - hi))) for lo, hi, Om in blocks]))); Zr, Zer, Oms = F.reduce(Z, Ze, blocks)
        if Zr.shape[-1] != rank:
            print("RANK MISMATCH", which, name, q, Zr.shape[-1], rank)
        if Zr.shape[-1] == q:
            continue  # nothing was removed: the reduced design is a rotation of the full one
        Zh, Zeh, Omh = byhand(name, Z, Ze, blocks, d)
        if Zh.shape[-1] != rank or int(np.linalg.matrix_rank(np.concatenate([Zh.reshape(-1, Zh.shape[-1]), Zeh.reshape(-1, Zh.shape[-1])] + Omh))) != rank:
            print("the hand-built form has not the rank", which, name, Zh.shape[-1], rank); continue
        cr, _, _, _ = closures(Zr, Oms, A, Gs, ytr); ch, _, _, _ = closures(Zh, Omh, A, Gs, ytr); dif, dd, fv, pv = [], [], [], []
        for rep in range(6):
            L = g.normal(0, 0.5, (k, k)); st = (L @ L.T + 0.05 * np.eye(k), float(10 ** g.uniform(-4, 0)), [float(10 ** g.uniform(-4, 0)) for _ in Gs], [float(10 ** g.uniform(-3, 2)) for _ in Oms])
            Jr, ar = cr(st); Jh, ah = ch(st); dif.append(Jr - Jh); dd.append(Jr - dense(Zr, Oms, A, Gs, ytr, st)); pr = {"th": ar[3], "S": st[0], "s2": st[1], "ts": st[2]}; ph = {"th": ah[3], "S": st[0], "s2": st[1], "ts": st[2]}
            fv.append(float(np.abs(Zr @ ar[3] - Zh @ ah[3]).max())); pv.append(float(np.abs(F.evaluate(pr, Zr, A, Gs, ytr, Zer, Ae, Ges)[1] - F.evaluate(ph, Zh, A, Gs, ytr, Zeh, Ae, Ges)[1]).max()))
        rows += 1; worst["crit"] = max(worst["crit"], np.ptp(dif)); worst["dense"] = max(worst["dense"], np.ptp(dd)); worst["fit"] = max(worst["fit"], max(fv)); worst["pred"] = max(worst["pred"], max(pv))
        print(f"{which} {mode} {seed} {name:<16} columns {q} -> {Zr.shape[-1]} (rank {rank}) | criterion, reduced minus hand-built: spread {np.ptp(dif):.1e} | reduced minus dense: spread {np.ptp(dd):.1e} | fitted values differ by {max(fv):.1e}, predictions by {max(pv):.1e}", flush=True)
print(f"{rows} designs with removed directions; worst spread of the criterion difference {worst['crit']:.1e} (hand-built) {worst['dense']:.1e} (dense); worst difference of fitted values {worst['fit']:.1e}, of predictions {worst['pred']:.1e}")

print("\nnearly redundant designs: two positive inputs over a narrow range, so log(x1/x2) and log(x1*x2) are straight lines of the inputs up to a small curve")
for width in (0.5, 0.1, 0.03, 0.01, 0.003, 0.001):
    g = np.random.default_rng(5); n, N, M = 20, 8, 12; X = 100.0 * (1 + width * g.uniform(0, 1, (n, N + M, 2))); o = np.tile(np.arange(N + M, dtype=float), (n, 1)); y = g.normal(0, 1, (n, 1)) + 0.5 * (X[..., 0] - 100) / (100 * width) + g.normal(0, 0.2, (n, N + M)); y = (y - y[:, :N].mean()) / y[:, :N].std()
    cand, A, Ae, logs = F.kinds(X[:, :N], X[:, N:]); out = []
    for name, Z, Ze, blocks in cand:
        if "log" not in name:
            continue
        q = Z.shape[-1]; Mx = Z.reshape(-1, q).T @ Z.reshape(-1, q) + Ze.reshape(-1, q).T @ Ze.reshape(-1, q) + np.pad(blocks[0][2], ((0, q - 16), (0, q - 16))); w = np.linalg.eigvalsh(Mx); Zr, Zer, Oms = F.reduce(Z, Ze, blocks); tr = []; p = F.fit(Zr, Oms, A, [], y[:, :N], trace=tr)
        th = p["th"]; out.append(f"{name}: smallest eigenvalue {w[0] / w[-1]:.1e} of the largest, kept {Zr.shape[-1]} of {q}, fit J {p['J']:.3f} in {p['iters']} evaluations, lowest cycle gain {min(t[2] for t in tr):+.1e}, max |th| {np.abs(th).max():.1e}")
    pred, info = F.tool(X[:, :N], y[:, :N], X[:, N:], o[:, :N], o[:, N:], 1); print(f"width {width}: " + " ; ".join(out) + f" | T18 took {info['kind']}, failed {info['failed']}, evidence {info['evidence']}", flush=True)

"""real18.gamm and real18.rc against longer and wider fitting of the same code.
(1) the drift real18.gamm builds against the learner's, array for array.
(2) GAMM, the learner's line (T18l) and RC, each as coded; with every fit continued by PLAIN plain steps after the driver stops; and with every
    fit also tried from four more starts, the highest criterion kept. Held-out error of each; the criterion gained.
(3) RC against the expectation-maximisation version of the first audit's code run to 40,000 steps (copied here)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wl import *
PLAIN = 1500; log = []


def longer(crit, step, pack, unpack, state, cycles=F.CYCLES, tol=F.TOL_LL, trace=None):
    best, evals, gain, capped = ORIG_CLIMB(crit, step, pack, unpack, state, cycles, tol, trace); b2, hist = plain(crit, step, best[1], PLAIN); log.append(("longer", best[0], b2[0], min(np.diff(hist)), capped))
    return (b2 if b2[0] > best[0] else best), evals, gain, capped


def wider(crit, step, pack, unpack, state, cycles=F.CYCLES, tol=F.TOL_LL, trace=None):
    out = ORIG_CLIMB(crit, step, pack, unpack, state, cycles, tol, trace); k = state[0].shape[0]; nt = len(state[2]); J0 = out[0][0]
    for s in STARTS(k):
        try:
            o2 = ORIG_CLIMB(crit, step, pack, unpack, (s["S"], s["s2"], list(s["ts"][:nt]), list(state[3])), cycles, tol)
            if o2[0][0] > out[0][0]:
                out = o2
        except (np.linalg.LinAlgError, FloatingPointError):
            pass
    log.append(("wider", J0, out[0][0], 0.0, out[3]))
    return out


def old_rc(Z, y, Ze, iters=40000):
    n, N, d = Z.shape; A = np.concatenate([np.ones((n, N, 1)), Z], -1); Ae = np.concatenate([np.ones((n, Ze.shape[1], 1)), Ze], -1); k = d + 1; S = np.eye(k); s2 = 0.1; m = np.zeros(k); AtA = A.transpose(0, 2, 1) @ A; Aty = np.einsum("nik,ni->nk", A, y)
    for it in range(iters):
        Si = np.linalg.inv(S + 1e-10 * np.eye(k)); V = np.linalg.inv(Si[None] + AtA / s2); beta = np.einsum("nkl,nl->nk", V, (Si @ m)[None] + Aty / s2); m1 = beta.mean(0); dv = beta - m1
        S1 = (V.sum(0) + dv.T @ dv) / n; r = y - np.einsum("nik,nk->ni", A, beta); s1 = float(((r * r).sum() + np.einsum("nik,nkl,nil->", A, V, A)) / (n * N))
        done = abs(s1 - s2) / s2 + float(np.abs(m1 - m).max()) < 1e-7; m, S, s2 = m1, S1, max(s1, 1e-10)
        if done:
            break
    return np.einsum("ntk,nk->nt", Ae, beta), it + 1


cells = [("grunfeld", "shared", 1), ("grunfeld", "spread", 1), ("grunfeld", "spread", 2), ("grunfeld", "spread", 3), ("gasoline", "shared", 1), ("gasoline", "spread", 1)] if len(sys.argv) < 2 else [tuple(a.split(":")[:2]) + (int(a.split(":")[2]),) for a in sys.argv[1:]]
Xtr, otr, ytr, Xte, ote, yte, ok, keep = cellarrays("grunfeld", "spread", 1); got = []; od = F.drift
F.drift = lambda *a, **k: (got.append((a, od(*a, **k))) or got[-1][1])
R.run("GAMM", Xtr, otr, ytr, Xte, ote, 1); R.run("T18l", Xtr, otr, ytr, Xte, ote, 1); F.drift = od; (a1, (g1, ge1)), (a2, (g2, ge2)) = got[0], got[1]
print("(1) drift of GAMM against the learner's: parts", a1[2], a2[2], "| largest difference in G", max(float(np.abs(x - y_).max()) for x, y_ in zip(g1, g2)), "in G at the held-out points", max(float(np.abs(x - y_).max()) for x, y_ in zip(ge1, ge2)), "| parts in each:", len(g1), len(g2))
print(f"(2) held-out error: coded | every fit continued by {PLAIN} plain steps | best of the coded starts and four more")
tot = {f: [] for f in ("GAMM", "T18l", "RC")}
for which, mode, seed in cells:
    Xtr, otr, ytr, Xte, ote, yte, ok, keep = cellarrays(which, mode, seed); line = f"{which} {mode} {seed}:"
    for form in ("GAMM", "T18l", "RC"):
        t0 = time.time(); e = []; gains = {}
        for drv in (ORIG_CLIMB, longer, wider):
            del log[:]; F.climb = drv
            try:
                p, info = R.run(form, Xtr, otr, ytr, Xte, ote, seed); e.append(rmse(p, yte, ok))
            finally:
                F.climb = ORIG_CLIMB
            if log:
                gains[log[0][0]] = (max(b - a for _, a, b, _, _ in log), min(m for _, _, _, m, _ in log))
            if drv is ORIG_CLIMB:
                cap = info.get("capped"); st = info.get("start")
        tot[form].append(e); line += f" | {form} {e[0]:.4f} {e[1]:.4f} {e[2]:.4f} (criterion gained: longer {gains['longer'][0]:+.3f}, lowest plain step {gains['longer'][1]:+.1e}; wider {gains['wider'][0]:+.2f}){' capped' if cap else ''} {time.time() - t0:.0f}s"
    pr, steps = old_rc(*F.coords(Xtr, Xte)[:1], ytr, F.coords(Xtr, Xte)[1]); pn, _ = R.run("RC", Xtr, otr, ytr, Xte, ote, seed); line += f" | RC by the old expectation-maximisation, {steps} steps: {rmse(pr, yte, ok):.4f}, largest difference of a prediction from the coded RC {float(np.abs(np.where(ok, pr - pn, 0)).max()):.4f}"
    print(line, flush=True)
for form, v in tot.items():
    v = np.array(v); print(f"{form}: mean log(coded error / longer) {np.mean(np.log(v[:, 0] / v[:, 1])):+.4f}, largest |log| {np.abs(np.log(v[:, 0] / v[:, 1])).max():.4f}; mean log(coded / wider) {np.mean(np.log(v[:, 0] / v[:, 2])):+.4f}, largest |log| {np.abs(np.log(v[:, 0] / v[:, 2])).max():.4f}")
g = np.array(tot["GAMM"]); l = np.array(tot["T18l"]); print(f"advantage of T18l over GAMM, mean of log(GAMM / T18l) over these cells: coded {np.mean(np.log(g[:, 0] / l[:, 0])):+.4f}, longer {np.mean(np.log(g[:, 1] / l[:, 1])):+.4f}, wider {np.mean(np.log(g[:, 2] / l[:, 2])):+.4f}")

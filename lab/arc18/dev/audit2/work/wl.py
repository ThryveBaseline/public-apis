"""second audit, shared helpers. Loads the code under test from ../arc18 (asserted), never from ../before."""
import math, os, sys, time
sys.dont_write_bytecode = True
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); ARC = os.path.join(ROOT, "arc18")
sys.path.insert(0, ARC); sys.path.insert(1, os.path.join(ROOT, "arc17"))
import fleet18 as F  # noqa: E402
import real18 as R  # noqa: E402
assert os.path.dirname(os.path.abspath(F.__file__)) == ARC and os.path.dirname(os.path.abspath(R.__file__)) == ARC and hasattr(F, "climb") and hasattr(F, "MODE")
DATA = os.path.join(ROOT, "data")
SETS = {"grunfeld": ("plm__Grunfeld.csv", "firm", "year", "value+capital", "inv"), "gasoline": ("plm__Gasoline.csv", "country", "year", "lincomep+lrpmg+lcarpcap", "lgaspcar")}
ORIG_CLIMB = F.climb; ORIG_FIT = F.fit; ORIG_EVAL = F.evaluate


def cellarrays(which, mode, seed):
    f, idc, oc, xcs, yc = SETS[which]; subj = R.load(os.path.join(DATA, f), idc, oc, xcs, yc); d = len(xcs.split("+")); N, keep = R.plan(subj, d)
    return R.fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"])) + (keep,)


def control(Xtr, Xte, seed):
    """the inputs the control T18n is given, as real18.run builds them; also who (the subject whose inputs each subject gets)"""
    g = np.random.default_rng([seed, 181]); ring = g.permutation(len(Xtr)); who = np.empty(len(Xtr), int); who[ring] = np.roll(ring, 1); perm = np.argsort(g.random(Xtr.shape[:2]), 1)
    return np.take_along_axis(Xtr[who], perm[:, :, None], 1), Xte[who], who


def plain(crit, step, state, steps, tol=0.0, every=None):
    """plain steps only, keep the best; stops when a step gains less than tol (tol 0: never on gain)"""
    J, aux = crit(state); best = (J, state, aux); hist = [J]
    for it in range(steps):
        state = step(state, aux); J2, aux = crit(state); hist.append(J2)
        if J2 > best[0]:
            best = (J2, state, aux)
        if tol and abs(J2 - J) < tol:
            J = J2; break
        J = J2
    return best, hist


class Capture:
    """replaces fleet18.climb so that the closures of a fit (crit, step, pack, unpack, start) are kept; the real driver still runs"""
    def __init__(self):
        self.calls = []

    def __call__(self, crit, step, pack, unpack, state, cycles=F.CYCLES, tol=F.TOL_LL, trace=None):
        tr = [] if trace is None else trace; out = ORIG_CLIMB(crit, step, pack, unpack, state, cycles, tol, tr); self.calls.append(dict(crit=crit, step=step, pack=pack, unpack=unpack, start=state, out=out, trace=list(tr)))
        return out

    def __enter__(self):
        F.climb = self; return self

    def __exit__(self, *a):
        F.climb = ORIG_CLIMB


def null_fleet(g, n, T=20, N=8, d=2, inputs="smooth", levels="normal", rw=0.3, noise=0.1):
    """a fleet whose inputs carry no information about the outcome: y = own level + own random walk in time + noise.
    inputs: 'smooth' each input its own random walk in time about a common level; 'level' white in time about a level that differs between subjects;
    'smoothlevel' both (a random walk about the subject's own level), all positive (exponentiated). levels: 'normal', or 'outlier' (one subject 6 sd out)."""
    t = np.tile(np.arange(T, dtype=float), (n, 1)); lev = g.normal(0, 1, (n, 1))
    if levels == "outlier":
        lev[g.integers(n)] = 6.0
    y = lev + rw * np.cumsum(g.normal(0, 1, (n, T)), 1) + g.normal(0, noise, (n, T))
    if inputs == "smooth":
        X = np.exp(0.15 * np.cumsum(g.normal(0, 1, (n, T, d)), 1))
    elif inputs == "level":
        X = np.exp(g.normal(0, 0.7, (n, 1, d)) + 0.15 * g.normal(0, 1, (n, T, d)))
    elif inputs == "smoothlevel":
        X = np.exp(g.normal(0, 0.7, (n, 1, d)) + 0.15 * np.cumsum(g.normal(0, 1, (n, T, d)), 1))
    else:
        raise ValueError(inputs)
    s = g.integers(0, T - N + 1, n); tr = (np.arange(T)[None] >= s[:, None]) & (np.arange(T)[None] < s[:, None] + N); pick = lambda a, m: a[m].reshape((n, -1) + a.shape[2:])  # noqa: E731
    Xtr, Xte, otr, ote = pick(X, tr), pick(X, ~tr), pick(t, tr), pick(t, ~tr); mu, sd = pick(y, tr).mean(), pick(y, tr).std()
    return Xtr, otr, (pick(y, tr) - mu) / sd, Xte, ote, (pick(y, ~tr) - mu) / sd


def rmse(p, yte, ok=None):
    e = p - yte
    return float(np.sqrt(np.nanmean(np.where(ok, e, np.nan) ** 2))) if ok is not None else float(np.sqrt((e ** 2).mean()))


def closures(Z, Oms, A, Gs, y):
    """the criterion, step, pack and unpack of fleet18.fit for one design (captured from a fit of no cycles)"""
    with Capture() as cap:
        ORIG_FIT(Z, Oms, A, Gs, y, cycles=0)
    c = cap.calls[0]
    return c["crit"], c["step"], c["pack"], c["unpack"]


def state_of(p):
    return (np.array(p["S"]), float(p["s2"]), list(p["ts"]), list(p["c2"]))


def as_fit(best, like=None):
    J, (S, s2, ts, c2), aux = best
    return {"th": aux[3], "S": S, "s2": s2, "ts": list(ts), "c2": list(c2), "J": J}


def polish(p, Z, Oms, A, Gs, y, steps=3000):
    """plain steps from the exact state a fit returned (no lifting of variances, smoothness kept); the best state met"""
    crit, step, _, _ = closures(Z, Oms, A, Gs, y); best, hist = plain(crit, step, state_of(p), steps)
    return as_fit(best), hist


def levelfree(p, Z, A, Gs, y):
    """evidence of a window with the subject's own level given a flat prior: the density of its N - 1 contrasts"""
    n, N, _ = A.shape; C = A @ p["S"] @ A.transpose(0, 2, 1) + p["s2"] * np.eye(N)
    for G, t in zip(Gs, p["ts"]):
        C = C + t * G
    Ci = np.linalg.inv(C); r = y - Z @ p["th"]; a = np.einsum("nij,nj->ni", Ci, r); w = Ci.sum(-1); den = w.sum(-1); q = (r * a).sum(-1) - (w * r).sum(-1) ** 2 / den
    return F.mixk(q[:, None], (np.linalg.slogdet(C)[1] + np.log(den))[:, None], N - 1)[:, 0]


def tool_x(X, y, Xte, order, order_te, seed=0, combined=True, additive=True, curves=True, parts=(1, 2), folds=F.FOLDS, fit=None):
    """an instrumented copy of the choice in fleet18.tool (same order of fits, same rules). Returns the candidates, the folds and, for
    every fold, the line's fit, every candidate's kept fit and both of its starts, and whether the line moved."""
    fit = fit or F.fit; n, N, d = X.shape; cand, A, Ae, logs = F.kinds(X, Xte, combined, additive, curves); fold = np.random.default_rng([seed, 18]).permutation(n) % min(folds, n); Gs, Ges = F.drift(order, order_te, parts); line = F.reduce(*cand[0][1:])
    cand = [(name,) + F.reduce(Z, Ze, blocks) for name, Z, Ze, blocks in cand]; rec = []
    for f in range(int(fold.max()) + 1):
        te = fold == f; tr = ~te if te.sum() < n else te; G = [g[tr] for g in Gs]; pl = fit(line[0][tr], [], A[tr], G, y[tr]); pl0 = pl; got = {}; both = {}; moved = False; tried = {}
        for name, Z, Ze, Oms in cand[1:]:
            a, b = fit(Z[tr], Oms, A[tr], G, y[tr]), fit(Z[tr], Oms, A[tr], G, y[tr], start=pl); got[name] = a if a["J"] > b["J"] else b; both[name] = (a, b)
            if a["J"] > b["J"] + F.MODE:
                p2 = fit(line[0][tr], [], A[tr], G, y[tr], start=got[name]); tried[name] = p2
                if p2["J"] > pl["J"] + F.MODE:
                    pl = p2; moved = True
        if moved:
            for name, Z, Ze, Oms in cand[1:]:
                p3 = fit(Z[tr], Oms, A[tr], G, y[tr], start=pl); both[name] = both[name] + (p3,); got[name] = p3 if p3["J"] > got[name]["J"] else got[name]
        rec.append(dict(te=te, tr=tr, pl=pl, pl0=pl0, got=got, both=both, moved=moved, tried=tried))
    return dict(cand=cand, line=line, A=A, Ae=Ae, Gs=Gs, Ges=Ges, fold=fold, rec=rec, margin=math.log(max(len(cand) - 1, 1) / F.PRIOR), n=n)


def evidence(tx, y, ev=None, change=None):
    """per-subject evidence of every kind from tool_x's record. ev: the density (default fleet18.evaluate's); change(name, p, fold record) -> p replaces a fit"""
    ev = ev or (lambda p, Z, A, G, yy: F.evaluate(p, Z, A, G, yy)[0]); lm = {c[0]: np.zeros(tx["n"]) for c in tx["cand"]}
    for r in tx["rec"]:
        te = r["te"]; Ge = [g[te] for g in tx["Gs"]]
        for name, Z, Ze, Oms in [("line",) + tuple(tx["line"])] + list(tx["cand"][1:]):
            p = r["pl"] if name == "line" else r["got"][name]
            if change is not None:
                p = change(name, p, r, Z, Oms)
            lm[name][te] = ev(p, Z[te], tx["A"][te], Ge, y[te])
    return lm


def decide(lm, margin):
    tot = {k: float(v.sum()) for k, v in lm.items()}; best = max(tot, key=tot.get); pick = best if best != "line" and tot[best] - tot["line"] > margin else "line"
    return pick, {k: round(v - tot["line"], 2) for k, v in tot.items()}


class Hook:
    """stands in for fleet18.evaluate while the tool runs: keeps, for every evidence call, the evidence and its level-free version"""
    def __init__(self):
        self.rows = []

    def __call__(self, p, Z, A, Gs, y, Ze=None, Ae=None, Ges=None):
        out = ORIG_EVAL(p, Z, A, Gs, y, Ze, Ae, Ges)
        if Ze is None:
            self.rows.append((float(out[0].sum()), float(levelfree(p, Z, A, Gs, y).sum())))
        return out


def hooked(call):
    """runs call() (fleet18.tool or real18.run) and returns its result and the level-free evidence of every kind against the line
    (None if a kind failed); the hook's own sums are checked against the tool's evidence"""
    h = Hook(); F.evaluate = h
    try:
        p, info = call()
    finally:
        F.evaluate = ORIG_EVAL
    names = list(info["evidence"]); m = len(names); rows = np.array(h.rows)
    if info["failed"] or m == 0 or len(rows) % m:
        return p, info, None
    tot = rows.reshape(-1, m, 2).sum(0); assert max(abs(tot[i, 0] - tot[0, 0] - info["evidence"][nm]) for i, nm in enumerate(names)) < 0.0051
    return p, info, {nm: round(float(tot[i, 1] - tot[0, 1]), 2) for i, nm in enumerate(names)}


STARTS = lambda k: [dict(S=0.3 * np.eye(k), s2=F.FLOOR, ts=[0.1, 1e-6]), dict(S=0.3 * np.eye(k), s2=4e-4, ts=[0.01, 1e-6]), dict(S=0.3 * np.eye(k), s2=0.05, ts=[1e-6, 0.05]), dict(S=2.0 * np.eye(k), s2=0.5, ts=[1e-6, 1e-6])]  # noqa: E731


def recheck(tx, y, kind, tight=True):
    """the evidence of one kind against the line, three ways: coded (tool_x's fits); best (line and kind each at the highest criterion among
    the coded fit and four more starts); tight (the coded rule with fits driven to a gain under 1e-6 a cycle). Also per-subject coded differences
    and the number of fold fits where another start ended more than MODE above the coded one."""
    A = tx["A"]; k = A.shape[-1]; c = next(c for c in tx["cand"] if c[0] == kind); des = {"line": (tx["line"][0], []), kind: (c[1], c[3])}; out = {"coded": 0.0, "best": 0.0, "tight": 0.0, "missed": 0}; per = np.zeros(tx["n"]); nd = len(tx["Gs"])
    for r in tx["rec"]:
        tr, te = r["tr"], r["te"]; G = [g[tr] for g in tx["Gs"]]; Ge = [g[te] for g in tx["Gs"]]; e = {}
        for name, (Z, Oms) in des.items():
            p0 = r["pl"] if name == "line" else r["got"][kind]; alts = []
            for s in STARTS(k):
                try:
                    alts.append(F.fit(Z[tr], Oms, A[tr], G, y[tr], start=dict(s, ts=s["ts"][:nd])))
                except (np.linalg.LinAlgError, FloatingPointError):
                    pass
            pb = max([p0] + alts, key=lambda p: p["J"]); out["missed"] += pb["J"] > p0["J"] + F.MODE; e[name] = (F.evaluate(p0, Z[te], A[te], Ge, y[te])[0], float(F.evaluate(pb, Z[te], A[te], Ge, y[te])[0].sum()))
        per[te] = e[kind][0] - e["line"][0]; out["coded"] += float(per[te].sum()); out["best"] += e[kind][1] - e["line"][1]
        if tight:
            kw = dict(cycles=3000, tol=1e-6); pl = F.fit(des["line"][0][tr], [], A[tr], G, y[tr], **kw); a = F.fit(des[kind][0][tr], des[kind][1], A[tr], G, y[tr], **kw); b = F.fit(des[kind][0][tr], des[kind][1], A[tr], G, y[tr], start=pl, **kw); pk = a if a["J"] > b["J"] else b
            out["tight"] += float(F.evaluate(pk, des[kind][0][te], A[te], Ge, y[te])[0].sum() - F.evaluate(pl, des["line"][0][te], A[te], Ge, y[te])[0].sum())
    return {k_: (round(v, 2) if isinstance(v, float) else int(v)) for k_, v in out.items()}, per

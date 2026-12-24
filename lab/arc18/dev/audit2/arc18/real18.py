"""ARC-18, part B: real fleets with several inputs, through one harness.

  python3 -s -B real18.py <csv> <subject column(s)> <order column> <input columns joined with +> <outcome column> <out.json> [name]

Every subject is a system. Its observations are sorted by the order column; N neighbouring ones are its window (what the
methods see) and all its other observations are held out. shared: every window is the subject's first N observations.
spread: each window starts at a random place (three draws). The outcome is scaled by the mean and spread of the fleet's
window values; errors are in units of that spread.

Forms
  OWN      each subject's own least-squares plane through its window
  WITHIN   common slopes and a level for each subject (the fixed-effects regression)
  RC       levels and slopes drawn from a distribution fitted to the fleet (the random-coefficient model), by restricted
           maximum likelihood
  ADD      a level for each subject and a penalised curve of every input, one penalty weight by generalised cross-validation
  GAMM     the additive mixed model an outside lab named as the rival: a tensor-product smooth of the inputs, pooled
           levels and slopes, a deviation for each subject along the order value (the same two parts as the learner's
           drift), by restricted maximum likelihood
  CV       for each cell, the one of the five forms above that best predicts the held-back ends of the windows
  T18      the rebuilt learner (fleet18.py): kind of mean and argument chosen by cross-fitted evidence
  T18s     the same without combined arguments (curves of single inputs and the additive kind only)
  T18a     the same with the additive kind only, no choice
  T18l     the same with the straight line only, no choice: the classical base the learner is built on
  T18d0    T18 without the drift along the order value
  T18n     T18 where every subject is given another subject's inputs in a shuffled order (a control: nothing to find in
           inputs that are not smooth in time). Only the kinds it takes are registered: its errors are scored at the
           other subject's held-out inputs and mean little
  OLD      the ARC-17 learner as frozen (curves only), the inputs on its box

OWN, WITHIN, ADD and GAMM are written here, apart from the learner; they share with it the piecewise-linear basis, the
standardising of the inputs and, for GAMM, the construction of the drift and the driver of the fit (fleet18.hat, pen,
coords, drift, climb). RC is fitted with the learner's routine (fleet18.fit with a straight-line mean and no drift): an
expectation-maximisation version written apart did not converge within its cap, and where it converged the two agreed."""
import csv
import json
import math
import os
import sys
import time

sys.dont_write_bytecode = True
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(1, os.path.join(HERE, "..", "arc17"))
import fleet18 as F  # noqa: E402

SEEDS = (1, 2, 3); MINSUBJ, MAXSUBJ, MAXOBS, TOL = 8, 300, 60, 0.25
CLASSIC = ["OWN", "WITHIN", "RC", "ADD", "GAMM"]; FORMS = CLASSIC + ["T18l", "T18a", "T18s", "T18", "T18d0", "T18n", "OLD"]


def load(path, idc, oc, xcs, yc):
    """rows with a plain number in the order, every input and the outcome, by subject (the subject may be named by several
    columns joined with +), sorted by the order value; a subject with more than MAXOBS rows is thinned evenly"""
    subj = {}; ids = idc.split("+"); xs = xcs.split("+")

    def num(t):
        if "_" in t or not t.isascii():
            raise ValueError(t)
        return float(t)
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        for r in csv.DictReader(f):
            try:
                row = [num(r[oc])] + [num(r[c]) for c in xs] + [num(r[yc])]
            except (ValueError, TypeError, KeyError):
                continue
            if all(math.isfinite(v) for v in row) and all(r.get(c) not in (None, "", "NA") for c in ids):
                subj.setdefault("+".join(str(r[c]) for c in ids), []).append(row)
    out = {}
    for k in sorted(subj):
        v = np.array(sorted(subj[k], key=lambda p: p[0]))
        out[k] = v[np.round(np.linspace(0, len(v) - 1, MAXOBS)).astype(int)] if len(v) > MAXOBS else v
    return out


def plan(subj, d):
    """the window length and the subjects kept, by rule: N is 8 where the median number of observations (among subjects with
    at least d + 5) is 16 or more, else d + 3; a subject is kept with at least N + 2 observations and an outcome that varies"""
    big = [len(v) for v in subj.values() if len(v) >= d + 5]; N = 8 if big and float(np.median(big)) >= 16 else d + 3
    keep = sorted(k for k, v in subj.items() if len(v) >= N + 2 and np.ptp(v[:, -1]) > 0)
    if len(keep) > MAXSUBJ:
        keep = sorted(np.random.default_rng(18).permutation(keep)[:MAXSUBJ].tolist())
    return N, keep


def fleet(subj, keep, N, mode, rng):
    """windows and held-out observations as arrays; a subject with fewer held-out observations than the longest is padded
    with its first window point, and ok marks the real ones"""
    n = len(keep); d = subj[keep[0]].shape[1] - 2; M = max(len(subj[k]) for k in keep) - N
    Xtr = np.zeros((n, N, d)); otr = np.zeros((n, N)); ytr = np.zeros((n, N)); Xte = np.zeros((n, M, d)); ote = np.zeros((n, M)); yte = np.full((n, M), np.nan)
    for i, k in enumerate(keep):
        v = subj[k]; s = 0 if mode == "shared" else int(rng.integers(0, len(v) - N + 1)); tr = np.zeros(len(v), bool); tr[s:s + N] = True; m = int((~tr).sum())
        Xtr[i] = v[tr, 1:-1]; otr[i] = v[tr, 0]; ytr[i] = v[tr, -1]; Xte[i] = v[tr, 1:-1][0]; ote[i] = v[tr, 0][0]; Xte[i, :m] = v[~tr, 1:-1]; ote[i, :m] = v[~tr, 0]; yte[i, :m] = v[~tr, -1]
    mu, sd = float(ytr.mean()), float(ytr.std())
    if not (np.ptp(ytr) > 0 and sd > 0):
        raise ValueError("the outcome does not vary in the windows")
    return Xtr, otr, (ytr - mu) / sd, Xte, ote, (yte - mu) / sd, np.isfinite(yte)


def own(Z, y, Ze):
    out = np.zeros(Ze.shape[:2])
    for i in range(len(Z)):
        A = np.concatenate([np.ones((Z.shape[1], 1)), Z[i]], 1); out[i] = np.concatenate([np.ones((Ze.shape[1], 1)), Ze[i]], 1) @ np.linalg.lstsq(A, y[i], rcond=None)[0]
    return out


def within(Z, y, Ze):
    zc = Z - Z.mean(1, keepdims=True); yc = y - y.mean(1, keepdims=True); b = np.linalg.lstsq(zc.reshape(-1, Z.shape[-1]), yc.reshape(-1), rcond=None)[0]
    return (y - Z @ b).mean(1)[:, None] + Ze @ b


def rc(Z, y, Ze, info=None):
    """y_i = A_i (m + b_i) + e, b_i ~ N(0, S): the random-coefficient model by restricted maximum likelihood, fitted with
    the learner's routine (a straight-line mean, no curve, no drift)"""
    n, N, d = Z.shape; A = np.concatenate([np.ones((n, N, 1)), Z], -1); Ae = np.concatenate([np.ones((n, Ze.shape[1], 1)), Ze], -1); Zr, Zer, _ = F.reduce(A, Ae, []); p = F.fit(Zr, [], A, [], y)
    if info is not None:
        info.update(steps=p["iters"], capped=p["capped"], noise=round(math.sqrt(p["s2"]), 4), spread=np.round(np.sqrt(np.diag(p["S"])), 4).tolist())
    return F.evaluate(p, Zr, A, [], y, Zer, Ae, [])[1]


def add(Z, y, Ze, K=12, grid=(1e-3, 1e-2, 1e-1, 1.0, 10.0, 100.0, 1e3, 1e4)):
    """a level for each subject and a penalised curve of every input; one penalty weight for all curves, by generalised cross-validation"""
    n, N, d = Z.shape; Bs, Bes = [], []
    for j in range(d):
        lo, hi = min(float(Z[..., j].min()), float(Ze[..., j].min())), max(float(Z[..., j].max()), float(Ze[..., j].max())); kn = np.linspace(lo, hi if hi > lo else lo + 1.0, K); Bs.append(F.hat(Z[..., j], kn)); Bes.append(F.hat(Ze[..., j], kn))
    B = np.concatenate(Bs, -1); Be = np.concatenate(Bes, -1); Bc = (B - B.mean(1, keepdims=True)).reshape(n * N, -1); yc = (y - y.mean(1, keepdims=True)).reshape(-1); Om = np.zeros((d * K, d * K))
    for j in range(d):
        Om[j * K:(j + 1) * K, j * K:(j + 1) * K] = F.pen(K)
    best = None
    for lam in grid:
        H = np.linalg.solve(Bc.T @ Bc + lam * Om + 1e-8 * np.eye(d * K), Bc.T); c = H @ yc; df = float(np.trace(Bc @ H)) + n; rss = float(((yc - Bc @ c) ** 2).sum()); g = rss / max(n * N - df, 1e-9) ** 2
        if best is None or g < best[0]:
            best = (g, c)
    c = best[1]
    return (y - B @ c).mean(1)[:, None] + Be @ c


GK = {1: 12, 2: 7, 3: 5}  # knots for each input in the tensor-product smooth, by the number of inputs


def gamm(Z, o, y, Ze, oe, info=None):
    """The additive mixed model named by an outside lab as the rival: a tensor-product smooth of the inputs (one smoothing
    parameter for each input), a level and slopes for each subject drawn from a fitted distribution, and a deviation for
    each subject along the order value with the same two parts as the learner's drift (fleet18.drift: an outside audit
    showed that with one part only the rival was behind the learner for that reason alone), all variances and smoothing
    parameters by restricted maximum likelihood. The criterion and the steps are written apart from the learner's:
    smoothing parameters by the generalised Fellner-Schall step, variances by the restricted minorise-maximise and
    expectation-maximisation steps. They are driven by the learner's own driver (fleet18.climb), with its stopping rule,
    and from the same two starts as a kind of the learner: the plain one, and the variances of the learner's straight line
    with the same drift; the fit with the higher criterion is kept."""
    n, N, d = Z.shape; K = GK[d]; M = Ze.shape[1]

    def tens(U):
        B = np.ones(U.shape[:2] + (1,))
        for j in range(d):
            lo, hi = min(float(Z[..., j].min()), float(Ze[..., j].min())), max(float(Z[..., j].max()), float(Ze[..., j].max())); H = F.hat(U[..., j], np.linspace(lo, hi if hi > lo else lo + 1.0, K)); B = (B[..., :, None] * H[..., None, :]).reshape(U.shape[:2] + (-1,))
        return B
    X, Xe = tens(Z), tens(Ze); q = X.shape[-1]; D = np.diff(np.eye(K), 2, axis=0); P1 = D.T @ D; Ss = []
    for j in range(d):
        m = np.ones((1, 1))
        for i in range(d):
            m = np.kron(m, P1 if i == j else np.eye(K))
        Ss.append(m)
    Gs, Ges = F.drift(o, oe, (1, 2)); A = np.concatenate([np.ones((n, N, 1)), Z], -1); Ae = np.concatenate([np.ones((n, M, 1)), Ze], -1); At = A.transpose(0, 2, 1); k = d + 1; I = np.eye(N); rank = q - 2 ** d; nt = len(Gs); iu = np.triu_indices(k)

    def crit(st):
        S, s2, ts, lam = st; C = A @ S @ At + s2 * I
        for G, t in zip(Gs, ts):
            C = C + t * G
        Ci = np.linalg.inv(C); XtCi = np.einsum("niq,nij->nqj", X, Ci); Sl = sum(l * m for l, m in zip(lam, Ss)); H = np.einsum("nqj,njr->qr", XtCi, X) + Sl
        V = np.linalg.inv(H + 1e-8 * np.eye(q)); beta = V @ np.einsum("nqj,nj->q", XtCi, y); r = y - X @ beta; a = np.einsum("nij,nj->ni", Ci, r); ev = np.linalg.eigvalsh(Sl)[::-1][:rank]
        ll = float(-0.5 * ((r * a).sum() + beta @ Sl @ beta + np.linalg.slogdet(C)[1].sum() + np.linalg.slogdet(H + 1e-8 * np.eye(q))[1] - np.log(np.maximum(ev, 1e-300)).sum()))
        if not math.isfinite(ll):
            raise FloatingPointError("the criterion is not a number")
        return ll, (Ci, XtCi, Sl, V, beta, a)

    def step(st, aux):
        S, s2, ts, lam = st; Ci, XtCi, Sl, V, beta, a = aux; Slp = np.linalg.pinv(Sl)
        lamn = [float(min(max(l * max(np.trace(Slp @ m) - np.trace(V @ m), 1e-8) / max(float(beta @ m @ beta), 1e-12), 1e-6), 1e8)) for l, m in zip(lam, Ss)]
        W = XtCi @ A; b = np.einsum("nki,ni->nk", S @ At, a); S1 = (np.einsum("nk,nl->kl", b, b) + n * S - S @ (At @ Ci @ A).sum(0) @ S + S @ np.einsum("nqk,nql->kl", W, V @ W) @ S) / n
        trP = float(np.trace(Ci, axis1=1, axis2=2).sum() - (V * np.einsum("nqj,nrj->qr", XtCi, XtCi)).sum())
        tsn = [float(t * math.sqrt(max(float(np.einsum("ni,nij,nj->", a, G, a)), 0.0) / max(float(np.einsum("nij,nji->", Ci, G) - (V * np.einsum("nqj,nrj->qr", XtCi @ G, XtCi)).sum()), 1e-12))) for G, t in zip(Gs, ts)]
        return (S1 + S1.T) / 2 + 1e-10 * np.eye(k), max(float(s2 * math.sqrt((a * a).sum() / max(trP, 1e-12))), F.FLOOR), [t if t > F.TINY else 0.0 for t in tsn], lamn

    def pack(st):
        S, s2, ts, lam = st; w, U = np.linalg.eigh(S); L = (U * np.log(np.maximum(w, 1e-30))) @ U.T
        return np.concatenate([L[iu], np.log([s2] + [max(t, 1e-30) for t in ts] + list(lam))])

    def unpack(u):
        L = np.zeros((k, k)); L[iu] = u[:len(iu[0])]; L = L + L.T - np.diag(np.diag(L)); w, U = np.linalg.eigh(L); S = (U * np.exp(np.clip(w, -60.0, 30.0))) @ U.T; e = np.exp(np.clip(u[len(iu[0]):], -70.0, 30.0))
        return (S + S.T) / 2 + 1e-10 * np.eye(k), max(float(e[0]), F.FLOOR), [float(t) if t > F.TINY else 0.0 for t in e[1:1 + nt]], [float(min(max(l, 1e-6), 1e8)) for l in e[1 + nt:]]

    best, evals, gain, capped = F.climb(crit, step, pack, unpack, (np.eye(k), 0.1, [0.01] * nt, [1.0] * d)); start = "plain"
    try:  # the second start; if it cannot be made or fails, the first fit stands
        pl = F.fit(F.reduce(A, Ae, [])[0], [], A, Gs, y); b2, e2, g2, c2 = F.climb(crit, step, pack, unpack, (np.array(pl["S"]), max(float(pl["s2"]), F.FLOOR), [max(float(t), 1e-6) for t in pl["ts"]], [1.0] * d)); evals += pl["iters"] + e2
        if b2[0] > best[0]:
            best, gain, capped, start = b2, g2, c2, "the line's variances"
    except (np.linalg.LinAlgError, FloatingPointError):
        pass
    (ll, (S, s2, ts, lam), aux) = best; beta, a = aux[4], aux[5]; Kc = Ae @ S @ At
    for Ge, t in zip(Ges, ts):
        Kc = Kc + t * Ge
    if info is not None:
        info.update(steps=evals, capped=capped, start=start, noise=round(math.sqrt(s2), 4), drift=[round(math.sqrt(t), 5) for t in ts], spread=np.round(np.sqrt(np.diag(S)), 4).tolist(), smoothing=[float(f"{l:.3g}") for l in lam])
    return Xe @ beta + np.einsum("nti,ni->nt", Kc, a)


def old(Xtr, ytr, Xte, seed):
    """the ARC-17 learner as frozen, called as its own harness calls TOOLC"""
    import fleet17 as FL
    import real17 as R17
    d = Xtr.shape[-1]; allx = np.concatenate([Xtr.reshape(-1, d), Xte.reshape(-1, d)]); A, Ae = np.zeros_like(Xtr), np.zeros_like(Xte)
    for j in range(d):
        lg = bool(allx[:, j].min() > 0 and allx[:, j].max() / allx[:, j].min() >= 50); t = np.log if lg else (lambda x: x); lo, hi = float(t(allx[:, j]).min()), float(t(allx[:, j]).max()); hi = hi if hi > lo else lo + 1.0
        A[..., j] = FL.BOX[0] + (FL.BOX[1] - FL.BOX[0]) * (t(Xtr[..., j]) - lo) / (hi - lo); Ae[..., j] = FL.BOX[0] + (FL.BOX[1] - FL.BOX[0]) * (t(Xte[..., j]) - lo) / (hi - lo)
    sig = R17.noise_floor(A, ytr); FL.USAGE = FL.MEANSTART = True; T = math.log((1 + 2 * len(FL.Space(d).ARGS)) * 4 / 0.01); fl = FL.Fleet(A, ytr, sig, Ae, seed=[seed, 17], T=T, folds=min(4, len(A))); fl.grow(("curve",))
    return fl.predict()[0], {"kind": " ; ".join(t["name"] for t in fl.terms) or "none"}


def run(form, Xtr, otr, ytr, Xte, ote, seed):
    if form in CLASSIC:
        Z, Ze, _, _ = F.coords(Xtr, Xte)
        info = {}
        if form == "GAMM":
            return gamm(Z, otr, ytr, Ze, ote, info=info), info
        if form == "RC":
            return rc(Z, ytr, Ze, info=info), info
        return {"OWN": own, "WITHIN": within, "ADD": add}[form](Z, ytr, Ze), info
    if form == "OLD":
        return old(Xtr, ytr, Xte, seed)
    if form == "T18n":  # the control: every subject is given another subject's inputs (never its own), in a shuffled order within the window
        g = np.random.default_rng([seed, 181]); ring = g.permutation(len(Xtr)); who = np.empty(len(Xtr), int); who[ring] = np.roll(ring, 1); perm = np.argsort(g.random(Xtr.shape[:2]), 1); Xtr = np.take_along_axis(Xtr[who], perm[:, :, None], 1); Xte = Xte[who]
    return F.tool(Xtr, ytr, Xte, otr, ote, seed, **{"T18": {}, "T18n": {}, "T18s": {"combined": False}, "T18l": {"only": "line"}, "T18a": {"only": "additive"}, "T18d0": {"parts": ()}}[form])


def held(a, j):
    keep = np.ones(a.shape[1], bool); keep[j] = False
    return a[:, keep], a[:, j:j + 1]


def cell(subj, keep, N, mode, seed, forms=FORMS):
    Xtr, otr, ytr, Xte, ote, yte, ok = fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"])); res = {}; cv = {}; t0 = time.time(); ends = []
    for j in (0, N - 1):  # the held-back ends: a refit sees the outcomes of the other N - 1 points only, rescaled by themselves
        (xa, xb), (oa, ob), (ya, yb) = held(Xtr, j), held(otr, j), held(ytr, j); mj, sj = float(ya.mean()), float(ya.std())
        if np.ptp(ya) > 0 and sj > 0:
            ends.append((xa, oa, (ya - mj) / sj, xb, ob, yb, mj, sj))
    for f in forms:
        t1 = time.time()
        try:
            p, info = run(f, Xtr, otr, ytr, Xte, ote, seed)
            if not np.isfinite(p[ok]).all():
                raise FloatingPointError("a prediction is not a number")
        except Exception as ex:  # a form that fails is recorded, not repaired
            res[f] = {"error": repr(ex)[:200], "rmse": None, "info": {}}
            continue
        e = np.where(ok, p - yte, np.nan)
        with np.errstate(invalid="ignore"):
            per = np.sqrt(np.nanmean(e ** 2, 1))
        res[f] = {"rmse": float(np.sqrt(np.nanmean(e ** 2))), "median": float(np.nanmedian(np.abs(e))), "hit": float(np.nanmean(np.where(ok, np.abs(e) <= TOL, np.nan))),
                  "per_subject": [None if not math.isfinite(v) else round(float(v), 4) for v in per], "info": info, "sec": round(time.time() - t1, 1)}
        if f in CLASSIC and len(ends) == 2:
            try:
                # the refit is given the held-out inputs too, so that its log scales and knots are those of the fit that is scored
                sq = [(mj + sj * run(f, xa, oa, za, np.concatenate([xb, Xte], 1), np.concatenate([ob, ote], 1), seed)[0][:, :1] - yb) ** 2 for xa, oa, za, xb, ob, yb, mj, sj in ends]; cv[f] = float(np.sqrt(np.concatenate(sq).mean()))
                if not math.isfinite(cv[f]):
                    del cv[f]
            except Exception:  # a form that cannot be refitted without the ends cannot be chosen
                pass
    if cv:
        pick = min(cv, key=cv.get); res["CV"] = dict(res[pick], picked=pick, ends=cv)
    else:  # no form could be refitted without the ends: the chooser fails in this cell
        res["CV"] = {"error": "no form could be chosen", "rmse": None, "info": {}, "picked": None, "ends": {}}
    return {"mode": mode, "seed": seed, "N": N, "subjects": len(keep), "held_out": int(ok.sum()), "forms": res, "sec": round(time.time() - t0, 1)}


def main(path, idc, oc, xcs, yc, out, name=None, forms=FORMS):
    subj = load(path, idc, oc, xcs, yc); d = len(xcs.split("+")); N, keep = plan(subj, d); name = name or os.path.basename(path)[:-4]
    rec = {"dataset": name, "columns": [idc, oc, xcs, yc], "inputs": d, "subjects_read": len(subj), "observations_read": int(sum(len(v) for v in subj.values())), "N": N, "subjects_kept": len(keep),
           "obs_median": float(np.median([len(subj[k]) for k in keep])) if keep else None, "cells": []}
    if len(keep) < MINSUBJ:
        rec["not_eligible"] = f"{len(keep)} subjects with at least {N + 2} observations and an outcome that varies; {MINSUBJ} are needed"
    else:
        for mode, seed in [("shared", 1)] + [("spread", s) for s in SEEDS]:
            try:
                c = cell(subj, keep, N, mode, seed, forms)
            except Exception as ex:  # outside the per-form guards: this cell is lost and recorded, the others are still run
                rec.setdefault("cells_failed", []).append([mode, seed, repr(ex)[:200]]); print(f"{name} {mode} {seed}: the cell failed, {ex!r}", flush=True)
                continue
            rec["cells"].append(c)
            print(f"{name} {mode} {seed}: N {N}, {len(keep)} subjects, {c['held_out']} held out, {c['sec']} s | " + "  ".join(f"{f} " + ("failed" if c["forms"][f]["rmse"] is None else f"{c['forms'][f]['rmse']:.3f}") for f in c["forms"])
                  + " | " + "  ".join(f"{f} took {c['forms'][f]['info'].get('kind')}" for f in ("T18", "T18s", "T18d0", "T18n", "OLD") if f in c["forms"]) + f"  CV took {c['forms']['CV'].get('picked')}", flush=True)
    json.dump(rec, open(out, "w"), indent=1)
    return rec


if __name__ == "__main__":
    if not 7 <= len(sys.argv) <= 8:
        sys.exit(__doc__)
    main(*sys.argv[1:8])

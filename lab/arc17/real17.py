"""ARC-17, real fleets: forms of pooling on a repeated-measures dataset, scored on held-out observations outside each
subject's window.

  python3 -s -B real17.py <csv> <id column> <x column> <y column> <out.json>

Every subject is a system. Its observations are sorted by x; N neighbouring ones are its window (what the methods see) and
the rest are held out. shared: every window is the subject's first N observations. spread: each window starts at a random
place (three draws). x is put on the tool's box (on a log scale if it is positive and spans a factor of 50 or more); y is
scaled by the mean and spread of the fleet's window values. Errors are in units of that spread, on held-out observations
whose x lies outside the subject's own window.

Forms
  ALONE       each subject by itself: the tool's per-system model with nothing learned from the fleet
  LINE        each subject's own straight line
  MEAN        one penalised curve for the fleet and a free level for each subject, fitted jointly and exactly (continued
              as a straight line beyond the range the windows cover); MEANF: the same held flat beyond that range
  SCALE       the same with a size for each subject as well (drawn towards one), the two blocks solved in turn until the
              fitted values stop moving; SCALEF: held flat beyond the range
  SMOOTH      partially pooled subject-specific smooths, the rival an outside review asked for: one penalised curve for the
              fleet and, for each subject, a level, a slope and a penalised smooth deviation in shape, the three drawn
              from distributions whose spreads are all chosen by the fleet's likelihood (a mixed-model fit in the manner
              of factor-smooth terms)
  CV          for each cell, the one of the seven forms above that best predicts the held-back ends of the windows (each
              window's first point, then its last, held back in turn; every form refitted on the other points alone,
              rescaled by themselves and with a noise floor chosen from them)
  CVALL       the same choice among the seven forms above and OLD, TOOLC and TOOL: an outside chooser that may also take the
              tool, set against the tool's own choice by evidence
  OLD         the fleet learner as in ARC-16, in one batch: a curve of x, each subject's coefficient drawn around zero
  TOOL        the ARC-17 learner: the coefficient's own distribution learned from the fleet, the classical mean curve among
              the starting points, and a choice by cross-fitted evidence between one curve and a family of two or three
  TOOLC       TOOL restricted to one curve
  NULLT       TOOL on a fleet whose candidate terms are shuffled within each subject (a control: it should adopt nothing)"""
import csv
import json
import math
import os
import sys
import time

sys.dont_write_bytecode = True
import numpy as np  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fleet17 as FL  # noqa: E402

CLASSIC = ["ALONE", "LINE", "MEAN", "MEANF", "SCALE", "SCALEF", "SMOOTH"]; RGRID = (0.0, 0.01, 0.1, 1.0, 10.0, 100.0, 1e3, 1e4, 1e6)
FORMS = CLASSIC + ["OLD", "TOOLC", "TOOL", "NULLT"]; CHOICE = CLASSIC + ["OLD", "TOOLC", "TOOL"]
SEEDS = (1, 2, 3); MINSUBJ, MAXSUBJ, MAXOBS, SIGS, TOL = 8, 300, 60, (0.03, 0.1, 0.3), 0.25


def load(path, idc, xc, yc):
    """rows with a number in both columns, by subject; the subject may be named by several columns joined with +"""
    subj = {}; ids = idc.split("+")

    def num(t):  # a plain number: no digit-group underscores and no digits of other scripts, which float() would accept
        if "_" in t or not t.isascii():
            raise ValueError(t)
        return float(t)
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        for r in csv.DictReader(f):
            try:
                x, y = num(r[xc]), num(r[yc])
            except (ValueError, TypeError, KeyError):
                continue
            if math.isfinite(x) and math.isfinite(y) and all(r.get(c) not in (None, "", "NA") for c in ids):
                subj.setdefault("+".join(str(r[c]) for c in ids), []).append((x, y))
    out = {}
    for k in sorted(subj):
        v = np.array(sorted(subj[k], key=lambda p: p[0]))
        out[k] = v[np.round(np.linspace(0, len(v) - 1, MAXOBS)).astype(int)] if len(v) > MAXOBS else v
    return out


def plan(subj):
    """the window length and the subjects kept, by rule"""
    big = [len(v) for v in subj.values() if len(v) >= 6]; N = 5 if big and float(np.median(big)) >= 10 else 4
    keep = sorted(k for k, v in subj.items() if len(v) >= N + 2 and len(np.unique(v[:, 0])) >= N + 2 and np.ptp(v[:, 1]) > 0)
    if len(keep) > MAXSUBJ:
        keep = sorted(np.random.default_rng(17).permutation(keep)[:MAXSUBJ].tolist())
    return N, keep


def fleet(subj, keep, N, mode, rng):
    allx = np.concatenate([subj[k][:, 0] for k in keep]); logx = bool(allx.min() > 0 and allx.max() / allx.min() >= 50); tx = np.log if logx else (lambda x: x)
    lo, hi = float(tx(allx).min()), float(tx(allx).max()); sx = lambda x: FL.BOX[0] + (FL.BOX[1] - FL.BOX[0]) * (tx(x) - lo) / (hi - lo)  # noqa: E731
    n = len(keep); M = max(len(subj[k]) for k in keep) - N
    Xtr = np.zeros((n, N, 1)); ytr = np.zeros((n, N)); Xte = np.zeros((n, M, 1)); yte = np.full((n, M), np.nan); out = np.zeros((n, M), bool)
    for i, k in enumerate(keep):
        v = subj[k]; s = 0 if mode == "shared" else int(rng.integers(0, len(v) - N + 1)); tr = np.zeros(len(v), bool); tr[s:s + N] = True; x = sx(v[:, 0]); m = int((~tr).sum())
        Xtr[i, :, 0] = x[tr]; ytr[i] = v[tr, 1]; Xte[i, :, 0] = x[tr][0]; Xte[i, :m, 0] = x[~tr]; yte[i, :m] = v[~tr, 1]; out[i, :m] = (x[~tr] < x[tr].min()) | (x[~tr] > x[tr].max())
    mu, sd = float(ytr.mean()), float(ytr.std())
    if not (np.ptp(ytr) > 0 and sd > 0):  # the range is exact for a constant; the spread of a constant can come out as 1e-17
        raise ValueError("the outcome does not vary in the windows")
    return Xtr, (ytr - mu) / sd, Xte, (yte - mu) / sd, out & np.isfinite(yte), logx


def pooled_curve(Xtr, ytr, Xte, scale, flat, K=12, lam=1.0, sweeps=20000, tol=1e-9, info=None):
    """one penalised curve for the fleet with a free level for each subject, fitted jointly: solved exactly. With scale, a size
    for each subject as well, drawn towards one: curve and (level, size) are solved in turn from level 0 and size 1 until no
    fitted value moves by more than tol (or sweeps are used up)"""
    n, N, _ = Xtr.shape; knots = np.linspace(FL.BOX[0], FL.BOX[1], K); B = FL.hat(Xtr[..., 0], knots); Om = FL._pen(K) + 1e-6 * np.eye(K)
    Be = FL.hat(np.clip(Xte[..., 0], Xtr.min(), Xtr.max()) if flat else Xte[..., 0], knots)
    if not scale:  # the levels leave the problem when every subject's rows are centred
        Bc = B - B.mean(1, keepdims=True); yc = ytr - ytr.mean(1, keepdims=True); c = np.linalg.solve(np.einsum("nik,nil->kl", Bc, Bc) + lam * Om, np.einsum("nik,ni->k", Bc, yc))
        return (ytr - B @ c).mean(1)[:, None] + Be @ c
    a = np.zeros(n); b = np.ones(n); fit = np.zeros((n, N)); p = N + 1e-6
    for it in range(sweeps):
        W = (B * b[:, None, None]).reshape(-1, K); c = np.linalg.solve(W.T @ W + lam * Om, W.T @ (ytr - a[:, None]).reshape(-1)); m = B @ c
        s1, s2, t0, t1 = m.sum(1), (m * m).sum(1) + 0.3, ytr.sum(1), (m * ytr).sum(1) + 0.3; det = p * s2 - s1 * s1
        a, b = (s2 * t0 - s1 * t1) / det, (p * t1 - s1 * t0) / det; new = a[:, None] + b[:, None] * m; moved = float(np.abs(new - fit).max()); fit = new
        if moved < tol:
            break
    if info is not None:  # how the loop ended: a fit that stops at the cap is used as it stands and is counted in the results
        info.update(sweeps=it + 1, moved=moved, capped=bool(moved >= tol))
    return a[:, None] + b[:, None] * (Be @ c)


def smooths(Xtr, ytr, Xte, K=12, lam=1.0):
    """y = level_i + c(x) + slope_i (x - x0) + d_i(x) + noise. c and d_i are hat-basis curves with a second-difference
    penalty; level_i, slope_i and d_i are random with spreads s, r1 and r2 (in units of the noise), all three taken from a
    grid by the fleet's profile likelihood. Predictions are the best linear unbiased ones."""
    n, N, _ = Xtr.shape; knots = np.linspace(FL.BOX[0], FL.BOX[1], K); B = FL.hat(Xtr[..., 0], knots); Be = FL.hat(Xte[..., 0], knots); Om = FL._pen(K); Q = np.linalg.pinv(Om); x0 = 0.5 * (FL.BOX[0] + FL.BOX[1])
    u = Xtr[..., 0] - x0; ue = Xte[..., 0] - x0; J = np.ones((N, N)); uu = u[:, :, None] * u[:, None, :]; G = B @ Q @ B.transpose(0, 2, 1); best = None
    for s in RGRID:
        for r1 in RGRID:
            for r2 in RGRID:
                V = np.eye(N) + s * J + r1 * uu + r2 * G; Vi = np.linalg.inv(V)
                c = np.linalg.solve(np.einsum("nik,nij,njl->kl", B, Vi, B) + lam * Om + 1e-6 * np.eye(K), np.einsum("nik,nij,nj->k", B, Vi, ytr)); e = ytr - B @ c; a = np.einsum("nij,nj->ni", Vi, e)
                ll = -0.5 * (n * N * math.log(max(float((e * a).sum()) / (n * N), 1e-12)) + float(np.linalg.slogdet(V)[1].sum()))
                if best is None or ll > best[0]:
                    best = (ll, s, r1, r2, c, a)
    _, s, r1, r2, c, a = best
    return Be @ c + s * a.sum(1)[:, None] + r1 * ue * (u * a).sum(1)[:, None] + r2 * np.einsum("nmk,kl,nl->nm", Be, Q, np.einsum("nik,ni->nk", B, a)), (s, r1, r2)


def straight(Xtr, ytr, Xte):
    out = np.zeros(Xte.shape[:2])
    for i in range(len(Xtr)):
        A = np.stack([np.ones(Xtr.shape[1]), Xtr[i, :, 0]], 1); out[i] = np.stack([np.ones(Xte.shape[1]), Xte[i, :, 0]], 1) @ np.linalg.lstsq(A, ytr[i], rcond=None)[0]
    return out


def noise_floor(Xtr, ytr):
    ev = {}
    for s in SIGS:
        FL.USAGE = FL.MEANSTART = False; fl = FL.Fleet(Xtr, ytr, s); ev[s] = float(fl.refit(fl.classes()).sum())
    return max(ev, key=ev.get)


def run(form, Xtr, ytr, Xte, sig, seed):
    """predictions at Xte, and what the learner adopted"""
    if form == "LINE":
        return straight(Xtr, ytr, Xte), []
    if form == "SMOOTH":
        p, r = smooths(Xtr, ytr, Xte)
        return p, [{"name": "spreads of level, slope and shape deviation", "kind": "classical", "around": None, "spread": list(r)}]
    if form in ("MEAN", "MEANF", "SCALE", "SCALEF"):
        info = {}; p = pooled_curve(Xtr, ytr, Xte, form.startswith("SCALE"), form.endswith("F"), info=info)
        return p, ([dict(name="sweeps", kind="classical", around=None, spread=None, **info)] if info else [])
    FL.USAGE = FL.MEANSTART = form in ("TOOL", "TOOLC", "NULLT"); T = math.log((1 + 2 * len(FL.Space(Xtr.shape[2]).ARGS)) * 4 / 0.01)
    fl = FL.Fleet(Xtr, ytr, sig, Xte, seed=[seed, 17], T=T, folds=min(4, len(Xtr)), null=(form == "NULLT"))  # the tool's own generator, not the one that drew the windows
    if form == "ALONE":
        fl.refit(fl.classes())  # the one further step on the shares that a search which adopts nothing also takes: then "adopted nothing" is ALONE exactly
    else:
        fl.grow(("curve", "family") if form in ("TOOL", "NULLT") else ("curve",))
    terms = [{"name": t["name"], "kind": t["kind"], "share": round(float(fl.cls[2 + j] / fl.cls.sum()), 3), "evidence": round(float(t["ev"]), 1),
              "around": None if t.get("use") is None else np.round(t["use"][0], 3).tolist(), "spread": None if t.get("use") is None else np.round(np.sqrt(np.diag(t["use"][1])), 3).tolist()} for j, t in enumerate(fl.terms)]
    return fl.predict()[0], terms


def held(Xtr, ytr, j):
    n, N, _ = Xtr.shape; keep = np.ones((n, N), bool); keep[:, j] = False
    return Xtr[keep].reshape(n, N - 1, -1), ytr[keep].reshape(n, N - 1), Xtr[:, j][:, None], ytr[:, j][:, None]


def cell(subj, keep, N, mode, seed):
    Xtr, ytr, Xte, yte, ok, logx = fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"])); sig = noise_floor(Xtr, ytr); res = {}; cv = {}; t0 = time.time(); ends = []; capped = []
    for j in (0, N - 1):  # the held-back ends: a refit sees only the other N - 1 points, rescaled by themselves, with a noise floor chosen from them
        xa, ya, xb, yb = held(Xtr, ytr, j); mj, sj = float(ya.mean()), float(ya.std())
        if np.ptp(ya) > 0 and sj > 0:
            za = (ya - mj) / sj; ends.append((xa, za, xb, yb, mj, sj, noise_floor(xa, za)))
    for f in FORMS:
        try:
            p, terms = run(f, Xtr, ytr, Xte, sig, seed)
            if not np.isfinite(p[ok]).all():
                raise FloatingPointError("a prediction is not a number")
        except Exception as ex:  # a form that fails is recorded, not repaired
            res[f] = {"error": repr(ex)[:200], "rmse": None, "terms": []}
            continue
        e = np.where(ok, p - yte, np.nan)
        with np.errstate(invalid="ignore"):
            per = np.sqrt(np.nanmean(e ** 2, 1)) if ok.any() else np.full(len(e), np.nan)
        res[f] = {"rmse": float(np.sqrt(np.nanmean(e ** 2))), "median": float(np.nanmedian(np.abs(e))), "hit": float(np.nanmean(np.where(ok, np.abs(e) <= TOL, np.nan))),
                  "per_subject": [None if not math.isfinite(v) else round(float(v), 4) for v in per], "terms": terms}
        if f in CHOICE and len(ends) == 2:
            try:
                sq = []
                for xa, za, xb, yb, mj, sj, sgj in ends:
                    pj, tj = run(f, xa, za, xb, sgj, seed); sq.append((mj + sj * pj - yb) ** 2); capped += [f] if any(t.get("capped") for t in tj) else []
                cv[f] = float(np.sqrt(np.concatenate(sq).mean()))
                if not math.isfinite(cv[f]):
                    del cv[f]
            except Exception:  # a form that cannot be refitted without the ends cannot be chosen
                pass
    for name, pool in (("CV", CLASSIC), ("CVALL", CHOICE)):
        pool = [f for f in pool if f in cv]
        if pool:
            pick = min(pool, key=lambda f: cv[f]); res[name] = dict(res[pick], picked=pick, ends={f: cv[f] for f in pool})
        else:  # no form could be refitted without the ends: the chooser fails in this cell
            res[name] = {"error": "no form could be chosen", "rmse": None, "terms": [], "picked": None, "ends": {}}
    return {"mode": mode, "seed": seed, "N": N, "subjects": len(keep), "held_out_outside": int(ok.sum()), "noise_floor": sig, "noise_floor_ends": [e[6] for e in ends], "capped_refits": capped, "log_x": logx, "forms": res, "sec": round(time.time() - t0, 1)}


def main(path, idc, xc, yc, out, name=None):
    subj = load(path, idc, xc, yc); N, keep = plan(subj); name = name or os.path.basename(path)[:-4]
    rec = {"dataset": name, "columns": [idc, xc, yc], "subjects_read": len(subj), "observations_read": int(sum(len(v) for v in subj.values())), "N": N, "subjects_kept": len(keep), "obs_median": float(np.median([len(subj[k]) for k in keep])) if keep else None, "cells": []}
    if len(keep) < MINSUBJ:
        rec["not_eligible"] = f"{len(keep)} subjects with at least {N + 2} observations at {N + 2} distinct x; {MINSUBJ} are needed"
    else:
        for mode, seed in [("shared", 1)] + [("spread", s) for s in SEEDS]:
            try:
                c = cell(subj, keep, N, mode, seed)
            except Exception as ex:  # outside the per-form guards: this cell is lost and recorded, the others are still run
                rec.setdefault("cells_failed", []).append([mode, seed, repr(ex)[:200]]); print(f"{name} {mode} {seed}: the cell failed, {ex!r}", flush=True)
                continue
            if c["held_out_outside"] >= 2 * len(keep):
                rec["cells"].append(c)
            else:
                rec.setdefault("cells_dropped", []).append([mode, seed, c["held_out_outside"]])
            print(f"{name} {mode} {seed}: N {N}, {len(keep)} subjects, {c['held_out_outside']} held out, {c['sec']} s | " + "  ".join(f"{f} " + ("failed" if c["forms"][f]["rmse"] is None else f"{c['forms'][f]['rmse']:.3f}") for f in FORMS + ["CV", "CVALL"]) + f" | CV took {c['forms']['CV']['picked']}, CVALL took {c['forms']['CVALL']['picked']} | TOOL adopted " + (", ".join(t["name"] for t in c["forms"]["TOOL"]["terms"]) or "nothing") + " | NULLT adopted " + (", ".join(t["name"] for t in c["forms"]["NULLT"]["terms"]) or "nothing"), flush=True)
    json.dump(rec, open(out, "w"), indent=1)
    return rec


if __name__ == "__main__":
    main(*sys.argv[1:7])

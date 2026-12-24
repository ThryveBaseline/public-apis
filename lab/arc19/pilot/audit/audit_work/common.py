"""Auditor's own loader: reads pilot/ceiling/*.json, pilot/posthoc2/forward/*.json and pilot/readers/*/answers.csv.
Fits nothing. Written independently of the pilot's scripts (own parsing), same definitions:
advantage = log(max(SMOOTH rmse, 0.001) / max(shape rmse, 0.001))."""
import csv, glob, json, math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
CEIL = os.path.join(ROOT, "pilot", "ceiling"); FWD = os.path.join(ROOT, "pilot", "posthoc2", "forward"); RD = os.path.join(ROOT, "pilot", "readers")
RES = 0.001; TIE = 1e-6


def L(sm, r):
    return math.log(max(sm, RES) / max(r, RES))


def dkey(dial):
    if dial is None:
        return ""
    if isinstance(dial, list):
        return "/".join("%g" % x for x in dial)
    return "%g" % dial


def slow(fam, dial):
    return fam in ("line", "sat", "mm", "log") or (fam == "pow" and dial < 1)


def load():
    C = {}
    for p in sorted(glob.glob(os.path.join(CEIL, "*.json"))):
        d = json.load(open(p)); k = os.path.basename(p)[:3]; sm = d["saved"]["SMOOTH"]
        laws = {}
        for l in d["laws"]:
            laws[(l["family"], dkey(l["dial"]))] = {"family": l["family"], "dial": l["dial"], "J": l["J"], "rmse": l["rmse"], "adv": L(sm, l["rmse"]), "slow": slow(l["family"], l["dial"])}
        order = sorted(laws.values(), key=lambda l: l["rmse"])
        for i, l in enumerate(order):
            l["rank"] = i + 1
        f = json.load(open(os.path.join(FWD, os.path.basename(p))))
        for r in f["forward"]:
            laws[(r["family"], dkey(r["dial"]))]["fw"] = r.get("fw_rmse")
        C[k] = {"name": d["dataset"], "laws": laws, "smooth": sm, "saved": d["saved"], "N": d["N"], "subjects": d["subjects"], "classical": f["classical"], "raw": d, "fwraw": f}
    return C


def answers(C):
    A = {}
    for p in sorted(glob.glob(os.path.join(RD, "*", "answers.csv"))):
        r = os.path.basename(os.path.dirname(p)); rows = list(csv.DictReader(open(p, newline=""))); a = {}
        for row in rows:
            k = row["key"].strip().zfill(3); fam = row["family"].strip(); dial = row["dial"].strip()
            dk = "/".join("%g" % float(x) for x in dial.split("/")) if dial else ""
            inmenu = (fam, dk) in C[k]["laws"]; law = C[k]["laws"][(fam, dk)] if inmenu else C[k]["laws"][("line", "")]
            a[k] = {"law": law, "inmenu": inmenu, "conf": float(row["confidence"]), "rec": (row["recognised"] or "").strip()}
        A[r] = a
    return A


def boot(v, seed=19, B=2000):
    v = np.asarray(v, float); rng = np.random.default_rng(seed); m = np.array([v[rng.integers(0, len(v), len(v))].mean() for _ in range(B)])
    return v.mean(), float(np.quantile(m, 0.025)), float(np.quantile(m, 0.975))


def fmt(v, seed=19, B=2000):
    v = np.asarray(v, float); m, lo, hi = boot(v, seed, B)
    return f"{m:+.3f} [{lo:+.3f}, {hi:+.3f}] ahead {int((v > TIE).sum())}, behind {int((v < -TIE).sum())}, level {int((abs(v) <= TIE).sum())} of {len(v)}; median {np.median(v):+.3f}"

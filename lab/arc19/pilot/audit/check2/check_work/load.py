"""Loader for the second check. Reads saved files only; fits nothing. Modelled on the scoring rule in PILOT.md:
advantage = log(max(SMOOTH rmse, 0.001) / max(choice rmse, 0.001))."""
import csv, json, math, os, re
import numpy as np
RES = 0.001; TIE = 1e-6
JUDGED = {("015", "N1"), ("015", "N2"), ("015", "N3"), ("028", "N3"), ("031", "N1")}
def dstr(dial):
    if dial is None: return ""
    if isinstance(dial, list): return "/".join(f"{x:g}" for x in dial)
    return f"{dial:g}"
def slow(l): return l["family"] in ("line", "sat", "mm", "log") or (l["family"] == "pow" and l["dial"] < 1)
norm = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
def load(P):
    cases = {}
    for f in sorted(os.listdir(os.path.join(P, "ceiling"))):
        if not f.endswith(".json"): continue
        d = json.load(open(os.path.join(P, "ceiling", f))); sm = d["saved"]["SMOOTH"]
        w = json.load(open(os.path.join(P, "posthoc2", "forward", f)))
        adv = lambda r, sm=sm: math.log(max(sm, RES) / max(r, RES))
        laws = [dict(l, key=(l["family"], dstr(l["dial"])), adv=adv(l["rmse"])) for l in d["laws"]]
        for i, l in enumerate(sorted(laws, key=lambda l: l["rmse"])): l["rank"] = i + 1
        fw = {(r["family"], dstr(r["dial"])): r.get("fw_rmse") for r in w["forward"]}
        for l in laws: l["fw"] = fw[l["key"]]
        cases[f[:3]] = dict(name=d["dataset"], laws={l["key"]: l for l in laws}, list=laws, adv=adv, w=w, saved=d["saved"], held=d["held_out"], subjects=d["subjects"], N=d["N"])
    return cases
def names_it(name, rec):
    item = name.split("/", 1)[1]; a = norm(rec); b = norm(item)
    if not a: return False
    if b.replace(" ", "") in a.replace(" ", ""): return True
    w = [x for x in b.split() if len(x) >= 3]
    return bool(w) and all(x in a.split() or x in a.replace(" ", "") for x in w)
def readers(P, cases):
    out = {}
    for d in sorted(os.listdir(os.path.join(P, "readers"))):
        p = os.path.join(P, "readers", d, "answers.csv")
        if not os.path.isfile(p): continue
        rows = {r["key"].strip().zfill(3): r for r in csv.DictReader(open(p, newline=""))}; a = {}
        for k in sorted(cases):
            r = rows[k]; fam = (r.get("family") or "").strip(); dial = (r.get("dial") or "").strip()
            dial = "/".join(f"{float(x):g}" for x in dial.split("/")) if dial else ""
            l = cases[k]["laws"].get((fam, dial)) or cases[k]["laws"][("line", "")]
            rec = (r.get("recognised") or "").strip(); mech = names_it(cases[k]["name"], rec)
            a[k] = dict(law=l, adv=l["adv"], conf=float(r.get("confidence") or "nan"), rec=rec, named=bool(rec), mech=mech, right=mech or (k, d) in JUDGED)
        out[d] = a
    return out
def ci(v, seed=19, B=2000):
    v = np.asarray(v, float); rng = np.random.default_rng(seed); m = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(B)]
    return f"{v.mean():+.3f} [{np.quantile(m, 0.025):+.3f}, {np.quantile(m, 0.975):+.3f}]"
def abl(v):
    v = np.asarray(v, float); return f"ahead {int((v > TIE).sum())}, behind {int((v < -TIE).sum())}, level {int((abs(v) <= TIE).sum())}"

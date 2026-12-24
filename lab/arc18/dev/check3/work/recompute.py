"""Figures of the last rehearsal recomputed from rehearsal_out/ by code written apart from analyse18.py.
usage: recompute.py <audit folder>"""
import sys, os, json, math
import numpy as np
B = sys.argv[1]; O = os.path.join(B, "rehearsal_out")
def load(part):
    pool = json.load(open(os.path.join(O, part, "pool.json")))["candidates"]
    return pool, [json.load(open(os.path.join(O, part, "real", r["result"]))) for r in pool if r["status"] == "in"]
def err(c, f, what="rmse"):
    r = c["forms"].get(f)
    return None if r is None or r.get("rmse") is None else r[what]
def adv(d, rival, of="T18", mode="spread", what="rmse"):
    cs = [c for c in d["cells"] if c["mode"] == mode]
    if not cs or any(err(c, of, what) is None for c in cs): return None
    v = [(err(c, of, what) - err(c, rival, what)) if what == "hit" else math.log(max(err(c, rival, what), 1e-3) / max(err(c, of, what), 1e-3)) for c in cs if err(c, rival, what) is not None]
    return float(np.mean(v)) if v else None
def summ(ds, rival, **k):
    v = np.array([adv(d, rival, **k) for d in ds], float); rng = np.random.default_rng(18); b = v[rng.integers(0, len(v), (2000, len(v)))].mean(1)
    return f"{v.mean():+.3f} [{np.quantile(b, .025):+.3f}, {np.quantile(b, .975):+.3f}] {(v > 1e-6).sum()}:{(v < -1e-6).sum()} of {len(v)}"
pa, A = load("one"); pb, Bd = load("multi")
print("PART A:", len(pa), "candidates,", len(A), "in; distinct item names", len({r["item"].lower() for r in pa}))
for rv in ("SMOOTH", "MEAN", "CV", "TOOL", "TOOLC", "T18line", "T18d0"): print("  A spread T18 vs", rv, summ(A, rv))
print("  A shared T18 vs SMOOTH", summ(A, "SMOOTH", mode="shared")); print("  A hit T18 - SMOOTH", summ(A, "SMOOTH", what="hit"))
for f in ("T18", "SMOOTH"):
    print("  A mean share within 0.25,", f, round(float(np.mean([np.mean([err(c, f, "hit") for c in d["cells"] if c["mode"] == "spread"]) for d in A])), 3))
for f in ("TOOL", "TOOLC"):
    v = np.array([adv(d, "SMOOTH", of=f) for d in A]); print(f"  A spread {f} vs SMOOTH: mean {v.mean():+.3f}, behind on {(v < -1e-6).sum()} of {len(v)}")
cellsA = [c for d in A for c in d["cells"]]; iA = [c["forms"]["T18"]["info"] for c in cellsA]
print("  A cells", len(cellsA), "| level-free picks another kind in", sum(i["kind_by_level_free"] != i["kind_by_evidence"] for i in iA), "| cross-fits at cap", sum(i["cross_fits_at_cap"] for i in iA), "| final capped", sum(bool(i["capped"]) for i in iA), "| failed kinds", sum(len(i["failed"]) for i in iA), "| line moved", sum(i["line_moved_in_folds"] for i in iA))
print("PART B:", len(pb), "candidates,", len(Bd), "in; inputs per panel", {d["dataset"]: d["inputs"] for d in Bd})
for rv in ("OWN", "WITHIN", "RC", "ADD", "GAMM", "CV", "OLD", "T18l", "T18a", "T18s", "T18f", "T18d0"): print("  B spread T18 vs", rv, summ(Bd, rv), "| by panel", " ".join(f"{adv(d, rv):+.2f}" for d in Bd))
print("  B spread T18s vs T18l", summ(Bd, "T18l", of="T18s")); print("  B shared T18 vs WITHIN", summ(Bd, "WITHIN", mode="shared")); print("  B hit T18 - CV", summ(Bd, "CV", what="hit"))
cells = [(d, c) for d in Bd for c in d["cells"]]; iB = [c["forms"]["T18"]["info"] for _, c in cells]
print("  B cells", len(cells), "| control kept line: T18n", sum(c["forms"]["T18n"]["info"]["kind"] == "line" for _, c in cells), "T18fn", sum(c["forms"]["T18fn"]["info"]["kind"] == "line" for _, c in cells))
print("  B level-free picks another kind in", sum(i["kind_by_level_free"] != i["kind_by_evidence"] for i in iB), "of", len(iB), ":", [(d["dataset"], c["mode"], c["seed"], i["kind_by_evidence"], i["kind_by_level_free"]) for (d, c), i in zip(cells, iB) if i["kind_by_level_free"] != i["kind_by_evidence"]])
kept = {}
for i in iB:
    for k, v in i["cross_fits_kept_from"].items(): kept[k] = kept.get(k, 0) + v
tot = sum(4 * i["candidates"] for i in iB)
print("  B T18 kept cross-fits: candidates' ", sum(kept.values()), kept, "| lines", 4 * len(iB), "| all (4 folds x candidates)", tot, "| at the cap", sum(i["cross_fits_at_cap"] for i in iB), "by cell", [(d["dataset"], c["mode"], c["seed"], i["cross_fits_at_cap"]) for (d, c), i in zip(cells, iB) if i["cross_fits_at_cap"]])
print("  B line moved in folds (T18):", [(d["dataset"], c["mode"], c["seed"], i["line_moved_in_folds"]) for (d, c), i in zip(cells, iB) if i["line_moved_in_folds"]])
print("  B margins:", {d["dataset"]: sorted({c["forms"]["T18"]["info"]["margin"] for c in d["cells"]}) for d in Bd}, "| T18s margins", {d["dataset"]: sorted({c["forms"]["T18s"]["info"]["margin"] for c in d["cells"]}) for d in Bd})
for d, c in cells:
    for f, r in c["forms"].items():
        if r.get("rmse") is not None and r["info"].get("capped"): print("  B at the cap (whole-fleet fit):", d["dataset"], c["mode"], c["seed"], f, "rmse", round(r["rmse"], 4), "start", r["info"].get("start"), "| T18 took", c["forms"]["T18"]["info"]["kind"], "T18 rmse", round(c["forms"]["T18"]["rmse"], 4))
        if r.get("rmse") is None: print("  B failed form:", d["dataset"], c["mode"], c["seed"], f, r.get("error"))
        if r.get("info", {}).get("failed"): print("  B failed kinds:", d["dataset"], c["mode"], c["seed"], f, r["info"]["failed"])
for d, c in cells:
    if d["dataset"] == "plm/Produc":
        e = c["forms"]["T18"]["info"]["evidence"]; top = sorted(e.items(), key=lambda kv: -kv[1])[:2]; print("  Produc", c["mode"], c["seed"], "T18 evidence top", top, "GAMM", round(c["forms"]["GAMM"]["rmse"], 4), "T18", round(c["forms"]["T18"]["rmse"], 4), "log(GAMM/T18)", round(math.log(c["forms"]["GAMM"]["rmse"] / c["forms"]["T18"]["rmse"]), 3))
print("  B shared cells, GAMM error and the chooser's pick:", [(d["dataset"], round(c["forms"]["GAMM"]["rmse"], 3), c["forms"]["CV"]["picked"]) for d, c in cells if c["mode"] == "shared"])
print("  Guns spread:", [(c["seed"], "GAMM", round(c["forms"]["GAMM"]["rmse"], 3), "T18", round(c["forms"]["T18"]["rmse"], 3), c["forms"]["T18"]["info"]["kind"], "T18s", round(c["forms"]["T18s"]["rmse"], 3), c["forms"]["T18s"]["info"]["kind"]) for d, c in cells if d["dataset"] == "AER/Guns" and c["mode"] == "spread"])
print("  Grunfeld spread 1 T18a", [round(c["forms"]["T18a"]["rmse"], 3) for d, c in cells if d["dataset"] == "plm/Grunfeld" and c["mode"] == "spread" and c["seed"] == 1])
print("  T18f == T18 predictions' error where the kinds agree:", all(abs(c["forms"]["T18"]["rmse"] - c["forms"]["T18f"]["rmse"]) == 0 for (d, c), i in zip(cells, iB) if i["kind_by_level_free"] == i["kind_by_evidence"]))
# the mean against GAMM without the one cell where GAMM's fit reached its cap
v = []
for d in Bd:
    cs = [c for c in d["cells"] if c["mode"] == "spread"]; v.append((np.mean([math.log(c["forms"]["GAMM"]["rmse"] / c["forms"]["T18"]["rmse"]) for c in cs]), np.mean([math.log(c["forms"]["GAMM"]["rmse"] / c["forms"]["T18"]["rmse"]) for c in cs if not c["forms"]["GAMM"]["info"].get("capped")])))
print("  B T18 vs GAMM: mean over panels", round(float(np.mean([a for a, _ in v])), 3), "| leaving out the cell(s) where GAMM's fit reached its cap", round(float(np.mean([b for _, b in v])), 3), [round(float(b), 3) for _, b in v])
aj = json.load(open(os.path.join(O, "analysis18.json"))); print("analysis18.json: A vs_SMOOTH", round(aj["A"]["vs_SMOOTH"]["mean"], 4), "B vs_GAMM", round(aj["B"]["vs_GAMM"]["mean"], 4), "main", round(aj["B"]["main_figure"], 4), "control", aj["B"]["control_kept"], aj["B"]["control_kept_level_free"])
for n in range(20, 161, 20): print("  0.95 *", n, "=", repr(0.95 * n), "kept", int(round(0.95 * n)), ">= ?", int(round(0.95 * n)) >= 0.95 * n)

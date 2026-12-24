"""ARC-20: the rules that use no reader, for one season.
  python3 -s -B rules20.py <season dir> [out json] [the rules json of the season one year earlier]
Reads <season dir>/pool.json, data/, ceiling/ and forward/. Advantage = log(SMOOTH's RMSE beyond the window / the rule's),
errors floored at 0.001. The rules are those of the ARC-19 pilot's post-hoc 2 with the same definitions, and two more:
  SEASONAL    each subject repeats its own course of the year before, brought to this year's level by its first five weeks
              (the `prev` column of the panel file); a subject without last year's values keeps its last known value.
  FORWARDread the forward error among the shapes that the pilot's readers gave more often than a blind draw would
              (more than 324/35 of their 324 answers): READ below.
  FIXED       one shape for every panel: the shape with the highest mean on the 2024 development season (logis 0.1/0.1).
  WINSEAS     SEASONAL where last year's course, at this year's level, lies nearer the five known weeks than a level line
              through each subject's own mean of them does (root mean square over the subjects that have last year's
              values and the five weeks); NAIVE otherwise.
  LASTWIN     whichever of NAIVE, SEASONAL and FIXED was best on the same panel one season earlier (NAIVE for a panel that
              season lacks, and NAIVE before the others on a tie). Needs that season's rules json; for a season after 2024
              the script stops without it.
  ROLL        a chooser over the reader's whole menu from the known weeks alone (asked for by the outside review): each
              of the 37 answers forecasts known weeks 4 and 5 from known weeks 1 to 3, and the answer with the lowest
              error there is taken and used as fitted on all five. One origin, a horizon of two weeks, pooled
              root-mean-squared error. For a shape the error is the forward tool's; for `persist`, week 3's value; for
              `seasonal`, last year's course brought to the level of weeks 1 to 3 (a subject without it: week 3's
              value). Ties go to persist, then seasonal, then the menu's order; a shape without a forward error is
              not a candidate.
  LASTALL     LASTWIN over the reader's whole menu: the answer of the 37 that was best on the same panel one season
              earlier (ties as for ROLL; persist for a panel that season lacks).
  BESTALL     the best of NAIVE, SEASONAL and every shape, in hindsight: the ceiling of what a reader can choose.
A shape that the tool could not fit on a panel scores as NAIVE there, and is listed ("failed").
Fits nothing."""
import csv
import json
import math
import os
import sys

import numpy as np

RES = 0.001; NWIN = 5; N0 = 3
READ = {("line", ""), ("sat", "0.03"), ("sat", "0.06"), ("sat", "0.1"), ("sat", "0.2"), ("pow", "0.75"), ("logis", "0.5/0.2"), ("mm", "0.8")}
SLOW = lambda l: l["family"] in ("line", "sat", "mm", "log") or (l["family"] == "pow" and l["dial"] < 1)  # noqa: E731
dstr = lambda dial: "" if dial is None else ("/".join(f"{x:g}" for x in dial) if isinstance(dial, list) else f"{dial:g}")  # noqa: E731
FIXED = ("logis", "0.1/0.1")
RULES = ("NAIVE", "SEASONAL", "FIXED", "WINSEAS", "LASTWIN", "LASTALL", "ROLL", "DAMPED", "DAMPEDP", "FORWARDslow", "FORWARDls", "FORWARDread", "CRITslow", "DRIFT", "LINE", "FORWARD", "CRIT", "BEST", "BESTALL")
LASTSET = ("NAIVE", "SEASONAL", "FIXED")


def seasonal(path, unit):
    """RMSE of SEASONAL and of NAIVE beyond the window, in the harness's unit (the spread of all window values); and the
    errors of persist and of seasonal on known weeks 4 and 5 when made from known weeks 1 to 3 (for ROLL)"""
    subj = {}
    for r in csv.DictReader(open(path, newline="")):
        subj.setdefault(r["id"], []).append((float(r["x"]), float(r["y"]), None if r["prev"] == "" else float(r["prev"])))
    win = []; es = []; en = []; nprev = 0; ws = []; wf = []; used = 0; per = []; pes = []; vp = []; vs = []
    for k in sorted(subj):
        v = sorted(subj[k])
        if max(y for _, y, _ in v) == min(y for _, y, _ in v):
            continue  # the harness leaves out a subject whose outcome never changes
        used += 1; win += [y for _, y, _ in v[:NWIN]]; last = v[NWIN - 1][1]; has = all(p is not None for _, _, p in v); nprev += has
        per.append(sum((last - y) ** 2 for _, y, _ in v[NWIN:])); y3 = v[N0 - 1][1]; m3 = float(np.mean([y for _, y, _ in v[:N0]])); p3 = float(np.mean([p for _, _, p in v[:N0]])) if has else None
        for _, y, p in v[N0:NWIN]:
            vp.append((y3 - y) ** 2); vs.append(((y3 if not has or (unit == "index" and not p3 > 0) else (p * m3 / p3 if unit == "index" else p + m3 - p3)) - y) ** 2)
        for _, y, p in v[NWIN:]:
            es.append(((p if has else last) - y) ** 2); en.append((last - y) ** 2)
        pes.append(sum(((p if has else last) - y) ** 2 for _, y, p in v[NWIN:]))
        if has:
            m = float(np.mean([y for _, y, _ in v[:NWIN]])); ws += [(p - y) ** 2 for _, y, p in v[:NWIN]]; wf += [(m - y) ** 2 for _, y, _ in v[:NWIN]]
    sd = float(np.std(win)); fit = (math.sqrt(float(np.mean(ws))) / sd, math.sqrt(float(np.mean(wf))) / sd) if ws else (None, None)
    share = tuple(max(q) / sum(q) if sum(q) > 0 else float("nan") for q in (per, pes))  # the largest part of NAIVE's, and of SEASONAL's, squared error that one subject carries
    return math.sqrt(float(np.mean(es))) / sd, math.sqrt(float(np.mean(en))) / sd, nprev, used, fit, share, (math.sqrt(float(np.mean(vp))) / sd, math.sqrt(float(np.mean(vs))) / sd)


def season(d, last=None):
    pool = json.load(open(os.path.join(d, "pool.json"))); out = []
    if pool["season"] > 2024 and not last:
        sys.exit("LASTWIN needs the rules json of the season one year earlier: give it as the third argument")
    if last:
        tab = json.load(open(last))
        if {r.get("season") for r in tab} != {pool["season"] - 1}:
            sys.exit(f"the table given as the earlier season is of {sorted({str(r.get('season')) for r in tab})}, not of {pool['season'] - 1}")
    lastlaws = {r["panel"]: r["laws"] for r in tab} if last else None; last = {r["panel"]: r["adv"] for r in tab} if last else None
    for c in pool["candidates"]:
        ce = json.load(open(os.path.join(d, "ceiling", c["result"]))); fw = json.load(open(os.path.join(d, "forward", c["result"]))); sm = ce["saved"]["SMOOTH"]
        L = lambda r, sm=sm: math.log(max(sm, RES) / max(r, RES))  # noqa: E731
        fwd = {(r["family"], dstr(r["dial"])): r.get("fw_rmse") for r in fw["forward"]}
        fine = lambda l: isinstance(l.get("rmse"), float) and math.isfinite(l["rmse"])  # noqa: E731
        failed = ["/".join(x for x in (l["family"], dstr(l["dial"])) if x) for l in ce["laws"] if not fine(l)]
        laws = [dict(l, key=(l["family"], dstr(l["dial"])), fw=fwd[(l["family"], dstr(l["dial"]))]) for l in ce["laws"] if fine(l)]
        pick = lambda test, by: (max if by == "J" else min)((l for l in laws if test(l) and l[by] is not None), key=lambda l: l[by])  # noqa: E731
        srm, nrm, nprev, nsub, (ws, wf), share, (valp, vals) = seasonal(os.path.join(d, "data", f"{c['package']}__{c['item']}.csv"), c["unit"]); best = min(laws, key=lambda l: l["rmse"])
        ch = {"CRIT": pick(lambda l: True, "J"), "CRITslow": pick(SLOW, "J"), "FORWARD": pick(lambda l: True, "fw"), "FORWARDslow": pick(SLOW, "fw"),
              "FORWARDls": pick(lambda l: l["family"] in ("line", "sat"), "fw"), "FORWARDread": pick(lambda l: l["key"] in READ, "fw"), "BEST": best}
        ch.update({"FIXED": l for l in laws if l["key"] == FIXED})
        adv = {k: L(fw["classical"][k]) for k in ("NAIVE", "DRIFT", "DAMPED", "DAMPEDP")}; adv.update({k: L(v["rmse"]) for k, v in ch.items()}); adv["SEASONAL"] = L(srm) if nprev else adv["NAIVE"]; adv["LINE"] = L(ce["saved"]["LINE"]); adv.setdefault("FIXED", adv["NAIVE"])  # with no subject that has last year's values, SEASONAL is NAIVE, exactly
        took = {"WINSEAS": "SEASONAL" if ws is not None and ws < wf else "NAIVE"}; adv["WINSEAS"] = adv[took["WINSEAS"]]; adv["BESTALL"] = max(adv["BEST"], adv["NAIVE"], adv["SEASONAL"])
        if last is not None:
            took["LASTWIN"] = max(LASTSET, key=lambda k: last[c["package"]][k]) if c["package"] in last else "NAIVE"; adv["LASTWIN"] = adv[took["LASTWIN"]]
        opts = {"/".join(x for x in l["key"] if x): L(l["rmse"]) for l in laws}; opts.update({k: adv["NAIVE"] for k in failed}); opts["persist"] = adv["NAIVE"]; opts["seasonal"] = adv["SEASONAL"]
        assert len(opts) == 37 and all(math.isfinite(v) for v in opts.values()), (c["package"], len(opts))
        menu = ["persist", "seasonal"] + ["/".join(x for x in (l["family"], dstr(l["dial"])) if x) for l in ce["laws"]]  # the order for ties
        val = {"persist": valp, "seasonal": vals}; val.update({"/".join(x for x in l["key"] if x): l["fw"] for l in laws if l["fw"] is not None and math.isfinite(l["fw"])})
        took["ROLL"] = min((k for k in menu if k in val), key=lambda k: val[k]); adv["ROLL"] = opts[took["ROLL"]]
        if last is not None:
            took["LASTALL"] = max(menu, key=lambda k: lastlaws[c["package"]][k]) if c["package"] in lastlaws else "persist"; adv["LASTALL"] = opts[took["LASTALL"]]
        out.append({"season": pool["season"], "panel": c["package"], "cluster": c["cluster"], "subjects": ce["subjects"], "N": ce["N"], "held_out": ce["held_out"], "u_window_max": ce["u_window_max"], "smooth": sm, "adv": adv,
                    "shape": {k: "/".join(x for x in v["key"] if x) for k, v in ch.items()}, "took": took, "laws": opts, "validation": val, "failed": failed, "largest_share": share[0], "largest_share_seasonal": share[1], "window_fit": {"seasonal": ws, "level": wf},
                    "checks": {"naive_diff": abs(nrm - fw["classical"]["NAIVE"]), "held_equal": fw["held_out"] == ce["held_out"], "with_prev": nprev, "subjects_file": nsub,
                               "line_diff": max([abs(r["rmse_check"] - l["rmse"]) for r in fw["forward"] for l in laws if r["family"] == "line" == l["family"] and "rmse_check" in r], default=0.0)}})
    return out


def cluster_boot(v, cl, seed=20, B=4000):
    """mean with a 95% interval from resampling clusters (each cluster's panels kept together)"""
    v = np.asarray(v, float); names = sorted(set(cl)); idx = {n: [i for i, c in enumerate(cl) if c == n] for n in names}; rng = np.random.default_rng(seed); m = []
    for _ in range(B):
        take = [i for n in rng.choice(names, len(names)) for i in idx[n]]; m.append(v[take].mean())
    return float(v.mean()), float(np.quantile(m, 0.025)), float(np.quantile(m, 0.975))


if __name__ == "__main__":
    rows = season(sys.argv[1], sys.argv[3] if len(sys.argv) > 3 else None); cl = [r["cluster"] for r in rows]; RULES = tuple(k for k in RULES if k in rows[0]["adv"])
    bad = [r["panel"] for r in rows if r["checks"]["naive_diff"] > 1e-9 or not r["checks"]["held_equal"] or r["checks"]["line_diff"] > 1e-9 or r["checks"]["subjects_file"] != r["subjects"]]
    print("CHECK FAILED for: " + ", ".join(bad) if bad else "all checks hold")
    print("shapes the tool could not fit (scored as NAIVE): " + ("; ".join(f"{r['panel']}: {', '.join(r['failed'])}" for r in rows if r["failed"]) or "none"))
    print(f"{len(rows)} panels in {len(set(cl))} clusters; checks: NAIVE recomputed from the panel file against the forward tool's, largest difference {max(r['checks']['naive_diff'] for r in rows):.2e}; "
          f"held-out counts equal in {sum(r['checks']['held_equal'] for r in rows)}; the line fitted again, largest difference {max(r['checks']['line_diff'] for r in rows):.2e}")
    print("\nEach rule against SMOOTH: mean over panels [interval from resampling clusters]; ahead : behind; median; mean of cluster means")
    for k in RULES:
        v = np.array([r["adv"][k] for r in rows]); m, lo, hi = cluster_boot(v, cl); cm = np.mean([v[[i for i, c in enumerate(cl) if c == n]].mean() for n in sorted(set(cl))])
        print(f"   {k:<12} {m:+.3f} [{lo:+.3f}, {hi:+.3f}]  {int((v > 1e-6).sum()):>2} : {int((v < -1e-6).sum()):<2}  median {np.median(v):+.3f}  by cluster {cm:+.3f}")
    print("\nPanel by panel (SMOOTH is 0)")
    print("   " + f"{'panel':<14}{'cluster':<9}{'subj':>4} " + " ".join(f"{k[:8]:>8}" for k in RULES) + "   shapes: FORWARDslow, FORWARDread, BEST; WINSEAS took; ROLL took" + ("; LASTWIN took; LASTALL took" if "LASTWIN" in RULES else ""))
    for r in rows:
        print("   " + f"{r['panel']:<14}{r['cluster']:<9}{r['subjects']:>4} " + " ".join(f"{r['adv'][k]:>+8.2f}" for k in RULES) + f"   {r['shape']['FORWARDslow']}, {r['shape']['FORWARDread']}, {r['shape']['BEST']}; {r['took']['WINSEAS']}; {r['took']['ROLL']}" + (f"; {r['took']['LASTWIN']}; {r['took']['LASTALL']}" if "LASTWIN" in r["took"] else ""))
    print("\nThe largest part of NAIVE's squared error beyond the window that one subject carries: " + ", ".join(f"{r['panel']} {r['largest_share']:.2f}" for r in rows))
    print("The same for SEASONAL's squared error: " + ", ".join(f"{r['panel']} {r['largest_share_seasonal']:.2f}" for r in rows))
    tab = sorted(((float(np.mean([r["laws"][k] for r in rows])), k) for k in rows[0]["laws"] if k not in ("persist", "seasonal")), reverse=True)
    print("\nSingle shapes for every panel, the five highest means: " + ", ".join(f"{k} {m:+.3f}" for m, k in tab[:5]))
    if len(sys.argv) > 2:
        json.dump(rows, open(sys.argv[2], "w"), indent=1)

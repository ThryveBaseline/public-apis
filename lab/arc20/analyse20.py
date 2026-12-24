"""ARC-20: the registered analysis.   python3 -s -B analyse20.py <season dir> [<season dir> ...]
Each season dir holds rules.json (written by rules20.py: every rule and every answer of the menu against SMOOTH, panel by
panel) and readers/<arm><r>/answers.csv (arm K: description and numbers; arm N: numbers only). A reader's answer is scored
by looking it up in rules.json (no new fit): `persist` is NAIVE, `seasonal` is SEASONAL, a shape is that shape; an answer
that is not in the menu counts as `persist`. Advantage = log(SMOOTH's RMSE beyond the window / the answer's), errors floored
at 0.001. A panel's value for an arm is the mean over the arm's readers. Intervals resample clusters of panels (4,000
draws, seed 20); the plain resampling of panels (2,000 draws, seed 19) is printed beside them. Fits nothing.
The verdict lines apply the rules of PREREG.md mechanically; the registered verdicts are those of the latest season."""
import csv
import json
import os
import re
import sys

import numpy as np

SIMPLE = ("NAIVE", "SEASONAL", "FIXED", "WINSEAS", "LASTWIN", "LASTALL", "ROLL", "DAMPEDP", "FORWARDslow"); OTHERS = ("DAMPED", "FORWARDls", "FORWARDread", "CRITslow", "LINE", "DRIFT", "FORWARD", "CRIT")
TIE = 1e-6; LINE5 = 0.05; MARGIN = 0.10
# Left out on request, for the cases of PREREG.md section 10: ARC20_DROP_READERS="2026:K2,2025:N1"  ARC20_DROP_PANELS="2026:fx"
def wanted(var):
    """the entries of one of the two variables, as (year, name); a malformed entry stops the script"""
    out = set()
    for x in (x.strip() for x in os.environ.get(var, "").split(",")):
        if x:
            if not re.fullmatch(r"\d{4}:[A-Za-z0-9_]+", x):
                sys.exit(f"{var}: cannot read the entry '{x}' (write year:name, entries separated by commas)")
            out.add(tuple(x.split(":")))
    return out


DROP_READERS = wanted("ARC20_DROP_READERS"); DROP_PANELS = wanted("ARC20_DROP_PANELS"); USED = set()


def cluster_boot(v, cl, seed=20, B=4000):
    v = np.asarray(v, float); names = sorted(set(cl)); idx = {n: [i for i, c in enumerate(cl) if c == n] for n in names}; rng = np.random.default_rng(seed); m = []
    for _ in range(B):
        take = [i for n in rng.choice(names, len(names)) for i in idx[n]]; m.append(v[take].mean())
    return float(v.mean()), float(np.quantile(m, 0.025)), float(np.quantile(m, 0.975))


def stat(v, cl):
    v = np.asarray(v, float); m, lo, hi = cluster_boot(v, cl); rng = np.random.default_rng(19); pm = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(2000)]
    cms = [float(v[[i for i, c in enumerate(cl) if c == n]].mean()) for n in sorted(set(cl))]; cm = float(np.mean(cms))
    loo = [float(v[[i for i, c in enumerate(cl) if c != n]].mean()) for n in sorted(set(cl))] if len(set(cl)) > 1 else [m]
    return {"cl_ahead": sum(x > TIE for x in cms), "cl_behind": sum(x < -TIE for x in cms), "cl_n": len(cms), "loo_lo": min(loo), "loo_hi": max(loo), "mean": m, "lo": lo, "hi": hi, "plo": float(np.quantile(pm, 0.025)), "phi": float(np.quantile(pm, 0.975)), "ahead": int((v > TIE).sum()), "behind": int((v < -TIE).sum()), "n": len(v), "median": float(np.median(v)), "by_cluster": cm}


def show(s):
    return (f"{s['mean']:+.3f} [{s['lo']:+.3f}, {s['hi']:+.3f}] (panels resampled [{s['plo']:+.3f}, {s['phi']:+.3f}]) ahead {s['ahead']}, behind {s['behind']} of {s['n']}; "
            f"median {s['median']:+.3f}; by cluster: mean of cluster means {s['by_cluster']:+.3f}, clusters ahead {s['cl_ahead']}, behind {s['cl_behind']} of {s['cl_n']}, the mean with one cluster left out from {s['loo_lo']:+.3f} to {s['loo_hi']:+.3f}")


def side(s):
    return "ahead (interval above 0)" if s["lo"] > 0 else "behind (interval below 0)" if s["hi"] < 0 else "not separated (interval holds 0)"


def read(d, rows, year):
    """{reader: {panel: {adv, answer, kind, conf, rec, ok}}}"""
    out = {}; rd = os.path.join(d, "readers"); keys = {f"{i + 1:03d}": r for i, r in enumerate(rows)}
    for name in sorted(os.listdir(rd)) if os.path.isdir(rd) else []:
        p = os.path.join(rd, name, "answers.csv")
        if not re.fullmatch(r"[KN]\d+", name) or not os.path.isfile(p):
            continue
        if (str(year), name) in DROP_READERS:
            USED.add(("reader", str(year), name)); continue
        lines = [{(k or "").strip().lower(): v for k, v in r.items()} for r in csv.DictReader(open(p, newline="", encoding="utf-8-sig"))]
        got = {r["key"].strip().zfill(3): r for r in lines if r.get("key")}; a = {}
        for k, row in keys.items():
            r = got.get(k, {}); fam = (r.get("family") or "").strip().lower(); dial = (r.get("dial") or "").strip()
            try:
                dial = "/".join(f"{float(x):g}" for x in dial.split("/")) if dial else ""
            except ValueError:
                dial = "?"
            key = fam if fam in ("persist", "seasonal") else fam + ("/" + dial if dial else ""); ok = key in row["laws"]; key = key if ok else "persist"; unfit = key in row.get("failed", [])
            try:
                conf = float(r.get("confidence") or "nan")
            except ValueError:
                conf = float("nan")
            a[row["panel"]] = {"adv": row["laws"][key], "answer": key, "kind": key if key in ("persist", "seasonal") else "shape", "conf": conf, "rec": (r.get("recognised") or "").strip(), "ok": ok, "unfit": unfit}
        out[name] = a
    return out


def one(d):
    year = json.load(open(os.path.join(d, "pool.json")))["season"]; rows = json.load(open(os.path.join(d, "rules.json")))
    if year > 2024 and "LASTWIN" not in rows[0]["adv"]:
        sys.exit(f"season {year}: LASTWIN is missing from rules.json (the rules stage was run without the earlier season's table)")
    readers = read(d, rows, year); gone = [r["panel"] for r in rows if (str(year), r["panel"]) in DROP_PANELS]; rows = [r for r in rows if r["panel"] not in gone]; USED.update(("panel", str(year), p) for p in gone)
    out = sorted(n for k, y, n in USED if k == "reader" and y == str(year))
    cl = [r["cluster"] for r in rows]; names = [r["panel"] for r in rows]
    simple = tuple(k for k in SIMPLE if k in rows[0]["adv"]); res = {"season": year, "panels": names, "clusters": cl, "rules": {}, "arms": {}, "diff": {}, "verdicts": {}}
    print(f"\n==================== season {year}: {len(rows)} panels in {len(set(cl))} clusters ====================")
    if gone or out:
        print("LEFT OUT ON REQUEST: panels " + (", ".join(gone) or "none") + "; readers " + (", ".join(out) or "none"))
    print("shapes the tool could not fit (an answer naming one scores as persist): " + ("; ".join(f"{r['panel']}: {', '.join(r['failed'])}" for r in rows if r.get("failed")) or "none"))
    print(f"checks carried in rules.json: NAIVE recomputed against the forward tool's, largest difference {max(r['checks']['naive_diff'] for r in rows):.2e}; held-out counts equal in {sum(r['checks']['held_equal'] for r in rows)} of {len(rows)}; "
          f"the line fitted again, largest difference {max(r['checks']['line_diff'] for r in rows):.2e}; subjects with last year's values {sum(r['checks']['with_prev'] for r in rows)} of {sum(r['checks']['subjects_file'] for r in rows)}")
    bad = [r["panel"] for r in rows if r["checks"]["naive_diff"] > 1e-9 or not r["checks"]["held_equal"] or r["checks"]["line_diff"] > 1e-9 or r["checks"]["subjects_file"] != r["subjects"]]
    print("CHECK FAILED for: " + ", ".join(bad) if bad else "all checks hold (the same subjects and held-out values in the panel file, the forward tool and the fits)")
    print("\nA. The rules against SMOOTH")
    for k in simple + OTHERS + ("BEST", "BESTALL"):
        res["rules"][k] = np.array([r["adv"][k] for r in rows]); print(f"   {k:<12} {show(stat(res['rules'][k], cl))}")
    top = max(simple, key=lambda k: res["rules"][k].mean()); res["top"] = top; ceil = res["rules"]["BESTALL"]; nv, se = res["rules"]["NAIVE"], res["rules"]["SEASONAL"]
    print(f"   the rule with the highest mean this season (of {', '.join(simple)}): {top}")
    sb = [i for i in range(len(rows)) if se[i] - nv[i] > MARGIN]; pb = [i for i in range(len(rows)) if nv[i] - se[i] > MARGIN]
    print(f"   panels where SEASONAL is ahead of NAIVE by more than {MARGIN}: {len(sb)}; where NAIVE is ahead of SEASONAL by more than {MARGIN}: {len(pb)}; within {MARGIN}: {len(rows) - len(sb) - len(pb)}")
    print("\nB. The readers against SMOOTH")
    for name, a in readers.items():
        v = [a[p]["adv"] for p in names]; kd = [a[p]["kind"] for p in names]
        print(f"   {name}: {np.mean(v):+.3f}; answers: persist {kd.count('persist')}, seasonal {kd.count('seasonal')}, a shape {kd.count('shape')}; not in the menu (counted as persist) {sum(not a[p]['ok'] for p in names)}; a shape the tool could not fit {sum(a[p]['unfit'] for p in names)}; "
              f"wrote something under 'recognised' in {sum(bool(a[p]['rec']) for p in names)}")
    for arm in sorted({n[0] for n in readers}):
        rs = [readers[n] for n in sorted(readers) if n[0] == arm]; res["arms"][arm] = np.array([np.mean([a[p]["adv"] for a in rs]) for p in names])
        sw = np.array([np.mean([a[p]["adv"] if (a[p]["kind"] == "persist" or not a[p]["conf"] < 0.5) else nv[i] for a in rs]) for i, p in enumerate(names)])
        share = lambda ix, kind: float(np.mean([[a[names[i]]["kind"] == kind for i in ix] for a in rs])) if ix else float("nan")  # noqa: E731
        print(f"   arm {arm} ({len(rs)} readers): {show(stat(res['arms'][arm], cl))}")
        print(f"      as a share of the best answer in hindsight (ratio of means): {res['arms'][arm].mean() / ceil.mean():.2f}; with the switch (persist wherever the stated confidence is under 0.5): {sw.mean():+.3f}")
        print(f"      share of answers: persist {share(range(len(rows)), 'persist'):.2f}, seasonal {share(range(len(rows)), 'seasonal'):.2f}, a shape {share(range(len(rows)), 'shape'):.2f}; all readers gave the same answer in {sum(len({a[p]['answer'] for a in rs}) == 1 for p in names)} of {len(names)}; "
              f"something under 'recognised' in {np.mean([[bool(a[p]['rec']) for p in names] for a in rs]):.2f} of answers")
        dis = share(sb, "seasonal") - share(pb, "seasonal"); res["diff"][f"{arm}-discrimination"] = dis
        print(f"      'seasonal' answered where SEASONAL is ahead by more than {MARGIN}: {share(sb, 'seasonal'):.2f}; where NAIVE is: {share(pb, 'seasonal'):.2f}; the difference (discrimination): {dis:+.2f}")
    print("\nC. Differences")
    if "K" in res["arms"] and "N" in res["arms"]:
        res["diff"]["K-N"] = res["arms"]["K"] - res["arms"]["N"]; print(f"   arm K minus arm N: {show(stat(res['diff']['K-N'], cl))}")
    for arm in res["arms"]:
        for k in simple + OTHERS:
            res["diff"][f"{arm}-{k}"] = res["arms"][arm] - res["rules"][k]; print(f"   arm {arm} minus {k:<12} {show(stat(res['diff'][f'{arm}-{k}'], cl))}" + ("   <- the season's top rule" if k == top else ""))
    print("\nD. Panel by panel (SMOOTH is 0)")
    cols = [(a, res["arms"][a]) for a in ("K", "N") if a in res["arms"]] + [(k, res["rules"][k]) for k in simple[:5] + ("BESTALL",) if k in res["rules"]]
    print("   " + f"{'panel':<14}{'cluster':<9}" + " ".join(f"{k[:9]:>9}" for k, v in cols) + "   readers' answers (K | N)")
    for i, p in enumerate(names):
        sh = " | ".join(", ".join(readers[n][p]["answer"] for n in sorted(readers) if n[0] == arm) for arm in ("K", "N") if arm in res["arms"])
        print("   " + f"{p:<14}{cl[i]:<9}" + " ".join(f"{v[i]:>+9.2f}" for k, v in cols) + "   " + sh)
    print("\nE. Verdict lines, by the rules of PREREG.md (registered for the latest season; printed for every season)")
    if "K-N" in res["diff"]:
        s = stat(res["diff"]["K-N"], cl); v = "knowing the quantity helps (at least +0.05 and interval above 0)" if s["mean"] >= LINE5 and s["lo"] > 0 else "no sign that it helps (interval below +0.05)" if s["hi"] < LINE5 else "not settled"
        res["verdicts"]["K-N"] = v; print(f"   V1. K minus N: {s['mean']:+.3f} [{s['lo']:+.3f}, {s['hi']:+.3f}]: {v}")
    for arm in res["arms"]:
        for k in dict.fromkeys(("NAIVE", "ROLL", top)):
            s = stat(res["diff"][f"{arm}-{k}"], cl); res["verdicts"][f"{arm}-{k}"] = side(s); print(f"   V2. arm {arm} against {k}{' (the top rule, picked after the fact)' if k == top else ''}: {s['mean']:+.3f} [{s['lo']:+.3f}, {s['hi']:+.3f}]: {side(s)}")
        above = [k for k in simple if res["diff"][f"{arm}-{k}"].mean() > 0]; print(f"       arm {arm} is above {len(above)} of the {len(simple)} rules by the mean" + (": " + ", ".join(above) if above else ""))
    return res


if __name__ == "__main__":
    allres = sorted((one(d) for d in sys.argv[1:]), key=lambda r: r["season"])
    never = sorted(({("reader",) + x for x in DROP_READERS} | {("panel",) + x for x in DROP_PANELS}) - USED)
    if never:
        sys.exit("asked to leave out, but not found in the seasons given: " + ", ".join(f"{k} {n} of {y}" for k, y, n in never))
    if len(allres) >= 2:
        last = allres[-1]; early = allres[:-1]; common = [p for p in last["panels"] if all(p in r["panels"] for r in early)]; ix = lambda r: [r["panels"].index(p) for p in common]; cl = [last["clusters"][i] for i in ix(last)]  # noqa: E731
        print(f"\n==================== across seasons: {len(common)} panels present in all of {', '.join(str(r['season']) for r in allres)} ====================")
        print(f"The contrast is the mean over the earlier seasons ({', '.join(str(r['season']) for r in early)}) minus season {last['season']}, panel by panel; 'pooled' is the mean over all the seasons, panel by panel.")
        for key in ("K-N", "K-NAIVE", "N-NAIVE", "K-ROLL", "N-ROLL", "K-WINSEAS", "K-SEASONAL", "K-FIXED"):
            if all(key in r["diff"] for r in allres):
                per = [r["diff"][key][ix(r)] for r in allres]; con = np.mean(per[:-1], axis=0) - per[-1]; s = stat(con, cl); pl = stat(np.mean(per, axis=0), cl)
                print(f"   {key:<11} " + "  ".join(f"{r['season']}: {v.mean():+.3f}" for r, v in zip(allres, per)) + f"\n   {'':<11} contrast {show(s)}\n   {'':<11} pooled   {show(pl)}")
                if key == "K-N":
                    print(f"   {'':<11} V3. the contrast between seasons, by the rule of PREREG.md: " + ("the description was worth more in the earlier seasons (interval above 0)" if s["lo"] > 0 else "the description was worth more in the latest season (interval below 0)" if s["hi"] < 0 else "not separated (interval holds 0)")
                          + "; a difference between seasons does not by itself show memory")
        for a, b in zip(allres[:-1], allres[1:]):
            both = [p for p in b["panels"] if p in a["panels"]]; sg = lambda r, p: r["rules"]["SEASONAL"][r["panels"].index(p)] - r["rules"]["NAIVE"][r["panels"].index(p)]  # noqa: E731
            real = [p for p in both if abs(sg(a, p)) > TIE and abs(sg(b, p)) > TIE]
            print(f"   SEASONAL minus NAIVE has the same sign in {a['season']} and {b['season']} on {sum((sg(a, p) > 0) == (sg(b, p) > 0) for p in real)} of the {len(both)} panels in both"
                  f" ({len(both) - len(real)} not counted as the same: the difference is zero in one of the two seasons)")
        for arm in ("K", "N"):
            if all(arm in r["arms"] for r in allres):
                print(f"   arm {arm} against SMOOTH on these panels: " + "  ".join(f"{r['season']}: {r['arms'][arm][ix(r)].mean():+.3f} (best answer in hindsight {r['rules']['BESTALL'][ix(r)].mean():+.3f})" for r in allres)
                      + "; discrimination " + "  ".join(f"{r['season']}: {r['diff'][arm + '-discrimination']:+.2f}" for r in allres))
    conv = lambda v: v.tolist() if isinstance(v, np.ndarray) else ({k: conv(x) for k, x in v.items()} if isinstance(v, dict) else v)  # noqa: E731
    if os.environ.get("ARC20_JSON"):
        json.dump([conv(r) for r in allres], open(os.environ["ARC20_JSON"], "w"), indent=1)

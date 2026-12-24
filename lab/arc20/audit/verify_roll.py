"""Check of the rule ROLL (added before the freeze at the outside review's request), on the development season only.
 (1) Unit: persist's error on known weeks 4 and 5 from week 3, recomputed from the harness's own arrays (the arrays the
     forward tool fits the shapes on), against the value rules20.py stored. The two must agree, or the shapes' forward
     errors and persist's would not be comparable.
 (2) seasonal's validation error recomputed from the panel file by a second route (pandas), against the stored value.
 (3) ROLL's choice is the first lowest validation error in the menu's order, and its score is that answer's score.
  python3 -s -B verify_roll.py <repo lab dir> <season dir> <rules json>"""
import json, math, os, sys
import numpy as np, pandas as pd
lab, d, rj = sys.argv[1:4]
sys.path.insert(0, os.path.join(lab, "arc19", "pilot", "tools"))
import law_ceiling as LC
R = LC.R
rows = {r["panel"]: r for r in json.load(open(rj))}; pool = json.load(open(os.path.join(d, "pool.json"))); worst = [0.0, 0.0]; bad = 0
def label(f, dial):
    """the answer's label as a reader writes it: family, then its dial or dials, joined by '/'"""
    parts = [] if dial is None else list(dial) if isinstance(dial, (tuple, list)) else str(dial).split("/")
    return "/".join([f] + [format(float(x), "g") for x in parts])


menu = ["persist", "seasonal"] + [label(f, dial) for f, dial, g in LC.fams()]
for c in pool["candidates"]:
    path = os.path.join(d, "data", f"{c['package']}__{c['item']}.csv"); r = rows[c["package"]]; val = r["validation"]
    subj = R.load(path, c["id"], c["x"], c["y"]); N, keep = R.plan(subj); Xtr, ytr, Xte, yte, ok, logx = R.fleet(subj, keep, N, "shared", np.random.default_rng([1, False]))
    p1 = float(np.sqrt(np.mean((ytr[:, 2:3] - ytr[:, 3:]) ** 2))); worst[0] = max(worst[0], abs(p1 - val["persist"]))
    t = pd.read_csv(path).sort_values(["id", "x"]); sd = None; num = []; win = []
    for k, g in t.groupby("id"):
        y = g["y"].to_numpy(); p = g["prev"].to_numpy(); win += list(y[:5])
        if np.ptp(y) == 0:
            raise SystemExit("a constant subject in " + path)
        if np.isnan(p).any():
            f = np.repeat(y[2], 2)
        elif c["unit"] == "index":
            f = p[3:5] * y[:3].mean() / p[:3].mean() if p[:3].mean() > 0 else np.repeat(y[2], 2)
        else:
            f = p[3:5] + y[:3].mean() - p[:3].mean()
        num += list((f - y[3:5]) ** 2)
    s1 = math.sqrt(float(np.mean(num))) / float(np.std(win)); worst[1] = max(worst[1], abs(s1 - val["seasonal"]))
    cands = [k for k in menu if k in val]; first = min(cands, key=lambda k: val[k]); ties = sum(val[k] == val[first] for k in cands)
    okc = first == r["took"]["ROLL"] and r["adv"]["ROLL"] == r["laws"][r["took"]["ROLL"]] and set(val) == set(menu) == set(r["laws"]) and len(menu) == 37; bad += not okc
    print(f"{c['package']:<14} persist {p1:.6f} (stored {val['persist']:.6f})  seasonal {s1:.6f} (stored {val['seasonal']:.6f})  candidates {len(cands)}  lowest {first} ({ties} at the lowest)  ROLL took {r['took']['ROLL']}  {'ok' if okc else 'MISMATCH'}")
print(f"largest difference: persist {worst[0]:.2e}, seasonal {worst[1]:.2e}; panels where the choice or its score does not follow the rule: {bad}")
print("all checks hold" if max(worst) < 1e-9 and bad == 0 else "A CHECK FAILED")

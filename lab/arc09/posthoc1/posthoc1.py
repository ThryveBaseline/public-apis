"""ARC-09 post-hoc check 1 (EXPECT.md). python3 -s posthoc1.py <scratch dir with arc09/models> <out.json>"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import eval9 as E  # noqa: E402
import model9      # noqa: E402

SCR, OUT = sys.argv[1], sys.argv[2]
assert model9.CNAMES[0] == "plain" and model9.CNAMES[2] == "tool", model9.CNAMES
sets = E.make_sets(); res = {}
for k in (0, 1, 2):
    meta, P, base, _ = E.load(os.path.join(SCR, f"arc09/models/S_s{k}.npz"))
    ok = {n: [] for n in ("plain", "tool", "mix", "oracle")}; ex = {n: [] for n in ("plain", "tool", "mix")}; per = {}
    for sn, ds in sets.items():
        pp = E.predict(meta, P, base, ds, 0)[0]; pt = E.predict(meta, P, base, ds, 2)[0]
        pm, _ = E.lazy(pt, [pp, pt], ds)
        xs = ds["xs"]; d = {"plain": pp, "tool": pt, "mix": pm, "oracle": ds["orc"]}
        o = {n: (p.argmax(-1) == xs)[:, 3:] for n, p in d.items()}
        per[sn] = {n: float(v.mean()) for n, v in o.items()}
        per[sn]["plain_right_given_tool_wrong"] = float(o["plain"][~o["tool"]].mean())
        for n in ok:
            ok[n].append(o[n])
        for n in ex:
            ex[n].append(float((E.nll(d[n], xs) - E.nll(ds["orc"], xs)).mean()))
    o = {n: np.concatenate([v.ravel() for v in ok[n]]) for n in ok}
    res[k] = {"accuracy": {n: float(v.mean()) for n, v in o.items()},
              "plain_right_given_tool_wrong": float(o["plain"][~o["tool"]].mean()), "n_tool_wrong": int((~o["tool"]).sum()),
              "tool_right_given_plain_wrong": float(o["tool"][~o["plain"]].mean()),
              "oracle_right_given_tool_wrong": float(o["oracle"][~o["tool"]].mean()),
              "either_right": float((o["plain"] | o["tool"]).mean()),
              "combined4_excess": {n: float(np.mean([v[i] for i in (0, 1, 2, 4)])) for n, v in ex.items()}, "by_set": per}
    print(k, json.dumps({a: b for a, b in res[k].items() if a != "by_set"}), flush=True)
K = sorted(res)
v = {"E1": all(res[k]["plain_right_given_tool_wrong"] <= 0.17 for k in K),
     "E2": all(abs(res[k]["accuracy"]["mix"] - res[k]["accuracy"]["tool"]) <= 0.01 for k in K),
     "E3": all(res[k]["combined4_excess"]["tool"] - res[k]["combined4_excess"]["mix"] >= 0.15 for k in K)}
print(v); json.dump({"seeds": res, "verdicts": v}, open(OUT, "w"), indent=1)

"""ARC-18 post-hoc 1, planted check: the frozen rival and its two cubic variants on the registration's own planted worlds.
The surfaces are mine and were seen in development; this checks the instrument, it tests nothing.

  python3 -s -B planted_ph1.py <out.json>
"""
import json
import math
import os
import sys
import time

sys.dont_write_bytecode = True
import numpy as np  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gammc18 as G  # noqa: E402  (puts the folder of the frozen files on the path)
import fleet18 as F  # noqa: E402
import planted18 as P  # noqa: E402
import real18 as R  # noqa: E402

FORMS = {"GAMM": R.gamm, **G.FORMS}


def one(world):
    Xtr, otr, ytr, Xte, ote, yte = world; Z, Ze, _, _ = F.coords(Xtr, Xte); out = {}
    for f, fn in FORMS.items():
        t0 = time.time(); info = {}; p = fn(Z, otr, ytr, Ze, ote, info=info); out[f] = {"rmse": float(np.sqrt(((p - yte) ** 2).mean())), "sec": round(time.time() - t0, 1), "smoothing": info.get("smoothing"), "start": info.get("start")}
    return out


res = {}
worlds = [(f"{k} draw {s}", lambda k=k, s=s: P.world(k, s)) for k in P.SURF for s in (1, 2)] + [("walk", lambda: P.walk(1)), ("additive3", P.additive3)]
for name, make in worlds:
    res[name] = r = one(make())
    print(f"{name:<16}" + "  ".join(f"{f} {v['rmse']:.3f} ({v['sec']} s)" for f, v in r.items()) + "  | log(GAMM/GAMMC) " + f"{math.log(r['GAMM']['rmse'] / r['GAMMC']['rmse']):+.3f}" + "  log(GAMM/GAMMQ) " + f"{math.log(r['GAMM']['rmse'] / r['GAMMQ']['rmse']):+.3f}", flush=True)
json.dump(res, open(sys.argv[1], "w"), indent=1)

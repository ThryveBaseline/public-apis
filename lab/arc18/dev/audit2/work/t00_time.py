"""timing only: how long the forms take on the development cells and on null fleets of 10, 20, 50 subjects"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wl import *
Xtr, otr, ytr, Xte, ote, yte, ok, keep = cellarrays("grunfeld", "spread", 3)
for form in ("T18", "T18n", "GAMM", "RC"):
    t0 = time.time(); p, info = R.run(form, Xtr, otr, ytr, Xte, ote, 3); print("grunfeld spread 3", form, round(rmse(p, yte, ok), 4), info.get("kind"), {k: v for k, v in info.get("evidence", {}).items()}, f"{time.time() - t0:.1f}s", flush=True)
for n in (10, 20, 50):
    g = np.random.default_rng([n, 0]); a = null_fleet(g, n); t0 = time.time(); p, info = F.tool(a[0], a[2], a[3], a[1], a[4], 1); print("null", n, info["kind"], info["candidates"], f"{time.time() - t0:.1f}s", flush=True)

"""Check 5: if a panel had no `prev` at all (as flusight and covidhub will in 2025, by the NOPREV rule), SEASONAL is NAIVE
recomputed by rules20.seasonal from the panel file, while NAIVE is the forward tool's. Are the two advantages bit-equal?
Uses the 2024 files only: for each 2024 panel, NAIVE as rules20 recomputes it (this is what SEASONAL would be with every
prev blank) against the forward tool's NAIVE."""
import json, math, os, sys
sys.path.insert(0, "lab/arc20"); sys.argv = ["x"]
import rules20 as R
d = "lab/arc20/dev2024"; pool = json.load(open(d + "/pool.json")); n = {"equal": 0, "SEASONAL above": 0, "NAIVE above": 0}; rows = []
for c in pool["candidates"]:
    ce = json.load(open(os.path.join(d, "ceiling", c["result"]))); fw = json.load(open(os.path.join(d, "forward", c["result"]))); sm = ce["saved"]["SMOOTH"]
    L = lambda r: math.log(max(sm, R.RES) / max(r, R.RES))
    srm, nrm, nprev, used, fit, share = R.seasonal(os.path.join(d, "data", f"{c['package']}__{c['item']}.csv"))
    a_naive = L(fw["classical"]["NAIVE"]); a_seas_noprev = L(nrm); diff = a_seas_noprev - a_naive
    k = "equal" if diff == 0 else "SEASONAL above" if diff > 0 else "NAIVE above"; n[k] += 1
    took = max(("NAIVE", "SEASONAL"), key=lambda q: {"NAIVE": a_naive, "SEASONAL": a_seas_noprev}[q])
    rows.append((c["package"], repr(a_naive), repr(a_seas_noprev), diff, took))
for r in rows:
    print(f"   {r[0]:<14} NAIVE(forward tool) {r[1]:<22} SEASONAL-with-no-prev {r[2]:<22} diff {r[3]:+.1e}  max(NAIVE, SEASONAL) takes {r[4]};  sign test (diff > 0): {r[3] > 0}")
print(n)

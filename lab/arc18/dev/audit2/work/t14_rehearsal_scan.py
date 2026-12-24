"""what the rehearsal's result files say about the rival's bounds and caps and the learner's starts (no fitting)"""
import json, glob, os
HERE = os.path.dirname(os.path.abspath(__file__)); lam = []; cap = {"GAMM": 0, "RC": 0, "T18": 0}; start = {}; cells = 0; near = []
for f in sorted(glob.glob(os.path.join(HERE, "..", "rehearsal", "multi_out", "real", "*.json"))):
    d = json.load(open(f))
    for c in d["cells"]:
        cells += 1; g = c["forms"]["GAMM"]["info"]; lam += g["smoothing"]; start[g["start"]] = start.get(g["start"], 0) + 1
        for k in cap:
            cap[k] += bool(c["forms"][k]["info"].get("capped"))
        for k in ("T18", "T18s", "T18n", "T18d0"):
            i = c["forms"][k]["info"]; b = max(v for kk, v in i["evidence"].items() if kk != "line")
            if abs(b - i["margin"]) < 1.0:
                near.append((d["dataset"], c["mode"], c["seed"], k, i["kind"], round(b - i["margin"], 2)))
print(f"{cells} cells; GAMM smoothing parameters: {len(lam)}, at the lower bound 1e-6: {sum(l <= 1e-6 for l in lam)}, at the upper bound 1e8: {sum(l >= 1e8 for l in lam)}, smallest {min(lam)}")
print("GAMM kept the start:", start, "| fits at the cap:", cap)
print("choices within 1 log unit of the margin (best evidence minus margin):", near)

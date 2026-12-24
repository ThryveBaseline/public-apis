"""The chooser's refits without the ends: what a result file shows of one that failed, and whether pool18.kept reads such a file.
usage: fin_ends.py <audit folder>"""
import sys, os, json, glob, copy
sys.dont_write_bytecode = True
B = sys.argv[1]; L = os.path.join(B, "final", "reh_last"); C = os.path.join(B, "work", "fin_code", "arc18"); W = os.path.join(B, "work", "fin_tmp"); os.makedirs(W, exist_ok=True)
sys.path.insert(0, C); import pool18, real18
print("CLASSIC in real18.py:", real18.CLASSIC)
for part in ("multi", "one"):
    n = miss = nocv = 0; shapes = set()
    for p in sorted(glob.glob(os.path.join(L, part, "real", "*.json"))):
        for c in json.load(open(p))["cells"]:
            cv = c["forms"].get("CV")
            if cv is None: nocv += 1; continue
            n += 1; ends = cv.get("ends"); shapes.add(type(ends).__name__ + ":" + str(len(ends)) if ends is not None else "none")
            if part == "multi": miss += any(f not in ends for f in real18.CLASSIC if c["forms"].get(f, {}).get("rmse") is not None)
    print(f"part {part}: cells with a CV record {n}, without {nocv}; shapes of its 'ends' entry {sorted(shapes)[:6]}" + (f"; cells where a classical form has a figure and no entry in 'ends': {miss}" if part == "multi" else ""))
p = sorted(glob.glob(os.path.join(L, "multi", "real", "*Grunfeld.json")))[0]; rec = json.load(open(p)); row = [r for r in json.load(open(os.path.join(L, "multi", "pool.json")))["candidates"] if r.get("result") == os.path.basename(p)][0]
print("the candidate's row:", {k: row[k] for k in row if k not in ("result",)})
c = {"id": rec["columns"][0], "t": rec["columns"][1], "inputs": rec["columns"][2], "y": rec["columns"][3]}
def t(r):
    q = os.path.join(W, "k.json"); json.dump(r, open(q, "w")); out = pool18.kept("multi", c, q, rec["dataset"]); os.remove(q); return "read" if out is not None else "not read (fitted again)"
print("Grunfeld's file of the last rehearsal as it is:", t(rec))
x = copy.deepcopy(rec); cv = x["cells"][1]["forms"]["CV"]; gone = cv["picked"]; left = {k: v for k, v in cv["ends"].items() if k != gone}; pick = min(left, key=left.get)
x["cells"][1]["forms"]["CV"] = dict(x["cells"][1]["forms"][pick], picked=pick, ends=left)
print(f"the same file as it would be written had the refit of {gone} without the ends failed in one cell (the chooser then picks {pick}: error {rec['cells'][1]['forms']['CV']['rmse']:.4f} becomes {x['cells'][1]['forms']['CV']['rmse']:.4f}):", t(x))
os.rmdir(W)

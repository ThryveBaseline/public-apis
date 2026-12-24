"""analyse18.py on fabricated sets built from the rehearsal's own records: B8, B16, B17 and a control that failed. usage: fab_analyse.py <audit folder>"""
import sys, os, json, shutil, subprocess, copy
B = sys.argv[1]; O = os.path.join(B, "rehearsal_out"); W = os.path.join(B, "work", "fab")
def build(tag, edit):
    out = os.path.join(W, tag); shutil.rmtree(out, ignore_errors=True); os.makedirs(os.path.join(out, "multi", "real")); shutil.copytree(os.path.join(O, "one"), os.path.join(out, "one"))
    pool = json.load(open(os.path.join(O, "multi", "pool.json"))); rows = []
    for rep in range(2):  # the five panels twice: ten datasets, so that part B is scored
        for r in pool["candidates"]:
            d = json.load(open(os.path.join(O, "multi", "real", r["result"]))); r2 = dict(r, order=str(len(rows) + 1), result=f"{len(rows) + 1:03d}.json"); edit(len(rows), d); json.dump(d, open(os.path.join(out, "multi", "real", r2["result"]), "w")); rows.append(r2)
    json.dump(dict(pool, candidates=rows), open(os.path.join(out, "multi", "pool.json"), "w"))
    txt = subprocess.run([sys.executable, "-s", "-B", os.path.join(B, "work", "arc18", "analyse18.py"), out], capture_output=True, text=True).stdout
    print(f"--- {tag}"); [print("   " + l.strip()[:230]) for l in txt.splitlines() if l.strip().startswith(("B8", "B16", "B17", "B10")) or "with the level left free (T18f)" in l or "the control kept the line" in l]
def plain(k, d): pass
def case1(k, d):  # two cells where T18fn takes a curve, one where T18fn failed, one where T18n failed
    if k == 0:
        d["cells"][0]["forms"]["T18fn"]["info"]["kind"] = "f(x1)"; d["cells"][1]["forms"]["T18fn"]["info"]["kind"] = "additive"
        d["cells"][2]["forms"]["T18fn"] = {"error": "x", "rmse": None, "info": {}}; d["cells"][3]["forms"]["T18n"] = {"error": "x", "rmse": None, "info": {}}
def case2(k, d):  # three T18fn cells leave the line: 37 of 40 is under 95%
    if k == 0:
        for j in range(3): d["cells"][j]["forms"]["T18fn"]["info"]["kind"] = "f(x1)"
def case3(k, d):  # T18f given T18's own record everywhere: the advantage is exactly 0
    for c in d["cells"]: c["forms"]["T18f"] = copy.deepcopy(c["forms"]["T18"])
def case4(k, d):  # a control whose evidence took a curve, whose whole-fleet fit failed and fell back to the line (the record fleet18.both writes then)
    if k == 0:
        i = d["cells"][0]["forms"]["T18n"]["info"]; i["kind_by_evidence"] = "f(x1)"; i["failed"] = ["f(x1) (on the whole fleet)"]; i["evidence"]["f(x1)"] = 9.9
        for j in (1, 2): d["cells"][j]["forms"]["T18n"]["info"]["kind"] = "f(x1)"
for tag, e in (("unchanged, ten datasets", plain), ("case 1", case1), ("case 2", case2), ("case 3", case3), ("case 4", case4)): build(tag.replace(" ", "_").replace(",", ""), e)
shutil.rmtree(W, ignore_errors=True)

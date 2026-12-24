"""build_pool18.py and pool18.py on odd answers and odd candidate lines. Nothing is fetched: the data folder is filled with local files, curl is
replaced by a stub that fails for any file not there, and the harness is real18.main / one18.main restricted to its fastest forms."""
import sys, os, io, csv, json, shutil, contextlib, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wl import *
import build_pool18 as B
import pool18 as P
assert os.path.dirname(os.path.abspath(P.__file__)) == ARC and os.path.dirname(os.path.abspath(B.__file__)) == ARC
SIM = os.path.join(HERE, "sim"); shutil.rmtree(SIM, ignore_errors=True); os.makedirs(os.path.join(SIM, "ans")); os.makedirs(os.path.join(SIM, "data"))
w = lambda name, text, enc="utf-8": open(os.path.join(SIM, "ans", name), "w", encoding=enc, newline="").write(text)  # noqa: E731
good = [f"pk,Item{i},id,t,x1+x2,y" for i in range(1, 16)]
w("a_preamble.txt", "Here are my choices, in order of preference:\n\n1. `pk,Alpha,id,t,x1+x2,y`\n2. pk,Beta,id,t,x1+x2+x3,y\n- pk,Gamma,firm+plant,year,a+b,out\n\nAlpha is a panel of firms, with x1 and x2 the inputs.\nBeta, as asked, is ordered by t.\n")
w("b_fifteen.txt", "\n".join(good[:5] + [good[2]] + good[5:]) + "\n")
w("c_malformed.txt", "\ufeffpk,Bom,id,t,x1+x2,y\nPackage,Item,subject,order,inputs,outcome\npk,Comment,id,t,x1+x2,y - a panel of firms\n**pk,Bold,id,t,x1+x2,y**\n\"pk\",\"Quoted\",\"id\",\"t\",\"x1+x2\",\"y\"\npk,Period,id,t,x1+x2,y.\npk,Five,id,t,y\npk,Seven,id,t,x1+x2,y,extra\npk,Spaces,id,t,x1 + x2,y\n1.pk,NoSpace,id,t,x1+x2,y\n(1) pk,Paren,id,t,x1+x2,y\n\u2022 pk,Bullet,id,t,x1+x2,y\n| pk | Table | id | t | x1+x2 | y |\npk,Tab,id,t,x1+x2,y\t\npk,Fine,id,t,x1+x2,y\r\n")
w("d_empty.txt", "I could not find any dataset that meets the conditions.\n")
out = os.path.join(SIM, "pool_built.csv"); buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    B.main(["multi", out, "A=" + os.path.join(SIM, "ans", "a_preamble.txt"), "B=" + os.path.join(SIM, "ans", "b_fifteen.txt"), "C=" + os.path.join(SIM, "ans", "c_malformed.txt"), "D=" + os.path.join(SIM, "ans", "d_empty.txt")])
print("build_pool18, four answers:", buf.getvalue().strip().replace("\n", "; ")); rows = list(csv.DictReader(open(out)))
for lab in "ABCD":
    print(f"   {lab}: " + " | ".join(f"{r['order']}:{r['package']},{r['item']},{r['id']},{r['t']},{r['inputs']},{r['y']}" for r in rows if r["chooser"] == lab))
print("   answer B (fifteen lines, its third repeated as the sixth): items kept", [r["item"] for r in rows if r["chooser"] == "B"])
w("e_latin1.txt", "pk,Caf\u00e9,id,t,x1+x2,y\n", "latin-1")
try:
    B.main(["multi", out + ".2", "E=" + os.path.join(SIM, "ans", "e_latin1.txt")])
except Exception as ex:
    print("   an answer that is not UTF-8 stops the build:", repr(ex)[:90])

# pool18: local panels
g = np.random.default_rng(10)
def panel(name, n=10, T=12, cols=("id", "t", "x1", "x2", "z", "w", "y")):  # noqa: E302
    with open(os.path.join(SIM, "data", f"zz__{name}.csv"), "w", newline="") as f:
        wr = csv.writer(f); wr.writerow(cols)
        for i in range(n):
            lev = g.normal()
            for t in range(T):
                x1, x2, z, w_ = g.normal(size=4); wr.writerow([f"s{i}", t, round(x1, 4), round(x2, 4), round(z, 4), round(w_, 4), round(lev + 0.5 * x1 + 0.1 * g.normal(), 4)])
for nm in ("PanelA", "PanelC", "PanelD", "PanelF", "PanelH"):
    panel(nm)
panel("PanelE", n=5); shutil.copy(os.path.join(SIM, "data", "zz__PanelA.csv"), os.path.join(SIM, "data", "zz__PanelB.csv")); shutil.copy(os.path.join(DATA, "plm__Grunfeld.csv"), os.path.join(SIM, "data", "zz__GrunCopy.csv")); shutil.copy(os.path.join(DATA, "plm__Grunfeld.csv"), os.path.join(SIM, "data", "plm__Grunfeld.csv"))
calls = []
def nocurl(cmd, **kw):  # noqa: E302
    calls.append(cmd[-1]); return subprocess.CompletedProcess(cmd, 22, "", "curl: (22) The requested URL returned error: 404")
P.subprocess.run = nocurl; orig_multi, orig_one = P.real18.main, P.one18.main
P.real18.main = lambda *a, **k: orig_multi(*a, forms=["OWN", "WITHIN"], **k)
cands = [("zz", "PanelA", "id", "t", "x1+x2", "y", "a sound line"), ("zz", "PanelA", "id", "t", "x1+z", "y", "the same item again, other inputs"), ("zz", "panela", "id", "t", "x1+z", "y", "the same item in lower case"), ("zz", "PanelB", "id", "t", "x1+z", "y", "the same content under another name"),
         ("zz", "PanelC", "id", "t", "x1+y", "y", "the outcome among the inputs"), ("zz", "PanelC", "id", "y", "x1+x2", "y", "the order column is the outcome"), ("zz", "PanelC", "id", "t", "x1+x1", "y", "one input twice"), ("zz", "PanelC", "id+t", "t", "x1+x2", "y", "the order column among the subject columns"),
         ("zz", "PanelC", "id", "t", "x1+t", "y", "the order column among the inputs"), ("zz", "PanelC", "id", "t", "x1+x2", "y", "a sound line for the item of the five clashing ones"), ("zz", "PanelD", "id", "t", "x1", "y", "one input"), ("zz", "PanelD", "id", "t", "x1+x2+z+w", "y", "four inputs"),
         ("plm", "Grunfeld", "firm", "year", "value+capital", "inv", "excluded by name"), ("zz", "GrunCopy", "firm", "year", "value+capital", "inv", "excluded content under a new name"), ("zz", "Missing", "id", "t", "x1+x2", "y", "no such file"), ("zz", "PanelE", "id", "t", "x1+x2", "y", "five subjects"),
         ("zz", "PanelF", "id", "t", "x1+nosuch", "y", "an input column that is not in the file"), ("zz/..", "PanelH", "id", "t", "x1+x2", "y", "a package that is a path"), ("zz", "PanelH", "id", "t", "x1+ x2", "y", "a blank inside the inputs"), ("zz", "PanelH", "id", "t", "x1+x2", "y", "a sound line after it")]
pool = os.path.join(SIM, "pool_multi.csv")
with open(pool, "w", newline="") as f:
    wr = csv.writer(f, lineterminator="\n"); wr.writerow(P.COLS["multi"])
    for i, c in enumerate(cands, 1):
        wr.writerow([i, "r"] + list(c[:6]))
res = os.path.join(SIM, "res_multi"); buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    P.main("multi", pool, os.path.join(SIM, "data"), res, 2)
print("\npool18 multi:", buf.getvalue().strip().splitlines()[-1]); log = json.load(open(os.path.join(res, "pool.json")))["candidates"]
for c, r in zip(cands, log):
    print(f"   {r['order']:>2} {c[0]},{c[1]},{c[2]},{c[3]},{c[4]},{c[5]:<4} [{c[6]}] -> {r['status']}" + (f": {r.get('detail', '')[:95]}" if r["status"] != "in" else f" ({r['subjects']} subjects, {r['spread_cells']} spread cells)"))
print("   files asked of the stubbed curl:", [u.rsplit("/", 2)[-2] + "/" + u.rsplit("/", 1)[-1] for u in calls])
# part one: the input column equal to the outcome column, and a sound line after it
P.one18.main = lambda path, idc, xc, yc, out_, name=None: (json.dump({"dataset": name, "cells": [{"mode": "spread"}] * 3, "subjects_kept": 10, "N": 5}, open(out_, "w")), {"cells": [{"mode": "spread"}] * 3, "subjects_kept": 10, "N": 5})[1]
pool1 = os.path.join(SIM, "pool_one.csv"); open(pool1, "w").write("order,chooser,package,item,id,x,y\n1,r,zz,PanelA,id,y,y\n2,r,zz,PanelA,id+x1,x1,y\n3,r,zz,PanelA,id,x1,y\n"); buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    P.main("one", pool1, os.path.join(SIM, "data"), os.path.join(SIM, "res_one"), 1)
print("pool18 one (harness stubbed):", [(r["x"], r["y"], r["id"], r["status"], r.get("detail", "")[:60]) for r in json.load(open(os.path.join(SIM, "res_one", "pool.json")))["candidates"]])
# the pool file's own checks
for lab, text in (("an extra cell in a row", "order,chooser,package,item,id,t,inputs,y\n1,r,zz,PanelA,id,t,x1+x2,y,extra\n"), ("an empty cell", "order,chooser,package,item,id,t,inputs,y\n1,r,zz,PanelA,,t,x1+x2,y\n"), ("the order 1 twice, as 1 and 01", "order,chooser,package,item,id,t,inputs,y\n1,r,zz,PanelA,id,t,x1+x2,y\n01,r,zz,PanelC,id,t,x1+x2,y\n"),
                  ("an order that is not a whole number", "order,chooser,package,item,id,t,inputs,y\n1.5,r,zz,PanelA,id,t,x1+x2,y\n"), ("a header in another order", "order,chooser,item,package,id,t,inputs,y\n1,r,PanelA,zz,id,t,x1+x2,y\n"), ("no candidate", "order,chooser,package,item,id,t,inputs,y\n")):
    pth = os.path.join(SIM, "bad.csv"); open(pth, "w").write(text)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            P.main("multi", pth, os.path.join(SIM, "data"), os.path.join(SIM, "res_bad"), 1)
        print(f"   pool file with {lab}: ACCEPTED")
    except SystemExit as ex:
        print(f"   pool file with {lab}: stops, '{str(ex)[:70]}'")

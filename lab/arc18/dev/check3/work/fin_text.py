"""Checks of the changed text against the files in final/. usage: fin_text.py <audit folder>"""
import sys, os, json, re, importlib.util
sys.dont_write_bytecode = True
B = sys.argv[1]; F = os.path.join(B, "final", "arc18"); C = os.path.join(B, "work", "fin_code", "arc18"); W = os.path.join(B, "work", "fin_tmp"); os.makedirs(W, exist_ok=True)
def load(tag, path):
    s = importlib.util.spec_from_file_location(tag, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
print("1. pool18.kept as frozen, on records made by hand (candidate plm/X, columns id, t, a+b, y)")
sys.path.insert(0, C); import pool18
c = {"id": "id", "t": "t", "inputs": "a+b", "y": "y", "x": "t"}; good = {"dataset": "plm/X", "columns": ["id", "t", "a+b", "y"], "N": 5, "subjects_kept": 9, "cells": [{"mode": "spread", "seed": 1, "forms": {"T18": {"rmse": 0.5, "info": {}}, "GAMM": {"rmse": 0.6, "info": {}}}}]}
def t(rec, part="multi"):
    p = os.path.join(W, "k.json"); json.dump(rec, open(p, "w")); r = pool18.kept(part, c, p, "plm/X"); os.remove(p); return "read" if r is not None else "not read (fitted again)"
import copy
v = {"whole, no failure": good}
x = copy.deepcopy(good); x["cells_failed"] = [["spread", 2, "MemoryError()"]]; v["a lost cell (cells_failed)"] = x
x = copy.deepcopy(good); x["cells"][0]["forms"]["T18"] = {"error": "MemoryError()", "rmse": None, "info": {}}; v["a form with an error and no figure"] = x
x = copy.deepcopy(good); x["cells"][0]["forms"]["GAMM"]["rmse"] = None; v["a form with no figure"] = x
x = copy.deepcopy(good); x["cells"] = []; x["not_eligible"] = "5 subjects"; v["not eligible, no cells"] = x
x = copy.deepcopy(good); x["cells_dropped"] = [["spread", 2, 3]]; v["a cell dropped by rule (part one's cells_dropped)"] = x
x = copy.deepcopy(good); x["cells"][0]["forms"]["T18"]["info"] = {"failed": ["f(x1)"], "kind": "line"}; v["a candidate kind left out after a failed fit (info.failed), the form itself ran"] = x
x = copy.deepcopy(good); x["cells"] = [1, 2]; v["cells that are not records"] = x
for k, r in v.items(): print(f"   {k}: {t(r)}")
print("\n2. build_pool18.candidates as frozen (final) beside the file the addendum saw (after), each line alone, six fields")
OLD = load("after_pool", os.path.join(B, "after", "arc18", "build_pool18.py")); NEW = load("final_pool", os.path.join(C, "build_pool18.py"))
def one(mod, line, width=6):
    p = os.path.join(W, "a.txt"); open(p, "w", encoding="utf-8").write(line + "\n"); got, passed = mod.candidates(p, width); os.remove(p); return ("CANDIDATE " + ",".join(got[0])) if got else "passed over, printed" if passed else "passed over, silent"
add = load("add_pool_lines", os.path.join(B, "work", "add_pool.py")) if False else None
src = open(os.path.join(B, "work", "add_pool.py"), encoding="utf-8").read(); ns = {}; exec(src[src.index("SIX = ["):src.index("for width, lines in")], ns)
extra = ["plm,It's,id,year,a+b,y", "plm,In`side,id,year,a+b,y", "plm,Grunfeld,firm,year,value+capital,inv.", "\"plm,Grunfeld,firm,year,value+capital,inv.\"", "\u2014 plm,EmDash,id,year,a+b,y", "\u2018plm\u2019,\u2018Single\u2019,id,year,a+b,y", "plm,Half,id,year,a+,y", "plm,Glob,id,year,a*b+c,y", "plm , Grunfeld , firm , year , value + capital , inv"]
same = 0
for line in ns["SIX"] + extra:
    a, b = one(OLD, line), one(NEW, line)
    if a == b: same += 1
    else: print(f"   {line!r}\n        after: {a}\n        final: {b}")
print(f"   the other {same} of {len(ns['SIX']) + len(extra)} lines come out the same; among them:"); [print(f"   {l!r}: {one(NEW, l)}") for l in extra if one(OLD, l) == one(NEW, l)]
print("   five fields:", [one(NEW, l, 5) for l in ("nlme,Orthodont,Subject,age,distance", "`nlme`,`Orthodont`,`Subject`+`Sex`,`age`,`distance`", "| nlme | Orthodont | Subject | age | distance |")])
print("\n3. PROB in analyse18.py as frozen against the two tables of section 6")
A = load("final_analyse", os.path.join(C, "analyse18.py")); text = open(os.path.join(F, "PREREG.md"), encoding="utf-8").read(); s6 = text[text.index("## 6."):text.index("## 7.")]
rows = dict((k, float(p)) for k, p in re.findall(r"^\| (A\d+|B\d+) \|.*\| ([0-9.]+) \|\s*$", s6, re.M))
print(f"   rows in the tables {len(rows)}, entries of PROB {len(A.PROB)}; equal: {rows == A.PROB}; sums {sum(v for k, v in rows.items() if k[0] == 'A'):.2f} and {sum(v for k, v in rows.items() if k[0] == 'B'):.2f}; the text says: " + re.search(r"The probabilities sum to [^.]*\.[0-9]+ over part A and [0-9.]+[0-9]", s6).group(0))
lab = {k: re.search(r"^\| " + k + r" \| (.*?) \|", s6, re.M).group(1) for k in ("B8", "B16", "B10")}; print("   labels in section 6:", lab)

import sys, os, re, json
B = sys.argv[1]; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(B, "work", "arc18"))
import analyse18 as A
t = open(os.path.join(B, "arc18", "PREREG.md")).read(); tab = {k: float(p) for k, p in re.findall(r"^\| ([AB]\d+) \| .*? \| (0\.\d+) \|$", t, re.M)}
print("section 6 rows", len(tab), "| equal to PROB:", tab == A.PROB, "| sums", round(sum(v for k, v in tab.items() if k[0] == "A"), 2), round(sum(v for k, v in tab.items() if k[0] == "B"), 2))
ex = json.load(open(os.path.join(B, "arc18", "excluded.json"))); print("excluded.json:", len(ex["names"]), "names,", len(ex["signatures"]), "signatures,", len(set(ex["signatures"])), "distinct")
for f in ("CHOOSER_BRIEF_ONE.md", "CHOOSER_BRIEF_MULTI.md"):
    s = open(os.path.join(B, "arc18", f)).read(); line = [l for l in s.splitlines() if l.startswith("These have been used before")][0]; names = [x.strip().rstrip(".") for x in line.split(":", 1)[1].split(",")]; print(f, "lists", len(names), "names; the same set as excluded.json:", set(names) == set(ex["names"]))

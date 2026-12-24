"""Synthetic seasons 9002 and 9003 made from the 2024 table (NOT 2025/2026 data), to exercise the cross-season code of analyse20.py."""
import json, os, random
base = "audit_work/an"; pool = json.load(open("lab/arc20/dev2024/pool.json")); rb = json.load(open(os.path.join(base, "sB", "rules.json")))
def write(d, name, lines):
    os.makedirs(os.path.join(d, "readers", name), exist_ok=True); open(os.path.join(d, "readers", name, "answers.csv"), "w").write("key,family,dial,confidence,recognised\n" + "\n".join(lines) + "\n")
random.seed(3)
for lab, season, drop, nread in (("sB", 9002, None, 2), ("sC", 9003, "respicast_cov", 3)):
    d = os.path.join(base, lab); rows = [r for r in rb if r["panel"] != drop]; p = dict(pool, season=season, candidates=[c for c in pool["candidates"] if c["package"] != drop])
    json.dump(rows, open(os.path.join(d, "rules.json"), "w")); json.dump(p, open(os.path.join(d, "pool.json"), "w"))
    for arm in "KN":
        for r in range(1, nread + 1):
            write(d, f"{arm}{r}", [f"{i + 1:03d},{random.choice(['seasonal', 'persist', 'persist', 'sat'])},," .replace("sat,,", "sat,0.2,") for i in range(len(rows))])
    print(lab, season, len(rows), "panels")

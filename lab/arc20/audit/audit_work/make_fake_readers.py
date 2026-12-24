"""Synthetic readers on 2024 data only, to exercise analyse20.py. Seasons 'B' and 'C' are the 2024 table relabelled (NOT 2025/2026 data)."""
import json, os, sys, shutil, csv
src = "lab/arc20/dev2024"; base = "audit_work/an"
rows = json.load(open(os.path.join(src, "rules.json"))); pool = json.load(open(os.path.join(src, "pool.json")))
def write(d, name, lines, header="key,family,dial,confidence,recognised"):
    os.makedirs(os.path.join(d, "readers", name), exist_ok=True); open(os.path.join(d, "readers", name, "answers.csv"), "w").write(header + "\n" + "\n".join(lines) + "\n")
n = len(rows)
# season A = 2024 as is
dA = os.path.join(base, "s2024"); json.dump(rows, open(os.path.join(dA, "rules.json"), "w")); json.dump(pool, open(os.path.join(dA, "pool.json"), "w"))
write(dA, "K1", [f"{i + 1:03d},seasonal,,0.7," for i in range(n)]); write(dA, "K2", [f"{i + 1:03d},persist,,," for i in range(n)])
odd = ["001,sat,0.2,0.6,", "2,SAT ,0.20,0.6,", "003,logis,0.25/0.1,0.4,flu", "004,pow,2.0,0.9,", "005,exp,1.0,0.2,", "006,line,,0.5,", "007,foo,,0.5,", "008,line,0,0.5,", "009,sat,0.5,0.5,", "010,logis,0.25,0.5,", "011,Seasonal,,0.9,", "012,persist,0.3,,", "013,log,.01,0.5,", "014,mm,0.80,0.3,"]
write(dA, "N1", odd); write(dA, "N2", [f"{i + 1:03d},persist,,," for i in range(n)])

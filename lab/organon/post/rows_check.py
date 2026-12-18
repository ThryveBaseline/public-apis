"""Recount section 9.1's shared and union figures from the per-seed rows.
    python3 -s -P rows_check.py <seed_sweep_rows dir>"""
import json, os, sys
d = sys.argv[1]
def rows(name):
    out = {}
    for line in open(os.path.join(d, name)):
        x = json.loads(line)
        if "seed" in x and x["seed"] < 2000 and x["seed"] not in out:
            out[x["seed"]] = x
    return out
a, b = rows("w12_a1_seeds0-1999.jsonl"), rows("w12_a2_seeds0-1999.jsonl")
for name, r in (("run 1", a), ("run 2", b)):
    print(name, "seeds", len(r),
          "inside not solved", sum(v["inside"] > 0.10 for v in r.values()),
          "outside not solved", sum(v["outside"] > 0.10 for v in r.values()),
          "either", sum(v["inside"] > 0.10 or v["outside"] > 0.10 for v in r.values()))
s = sorted(set(a) & set(b))
print("both not solved inside", sum(a[k]["inside"] > 0.10 and b[k]["inside"] > 0.10 for k in s),
      "both not solved outside", sum(a[k]["outside"] > 0.10 and b[k]["outside"] > 0.10 for k in s))

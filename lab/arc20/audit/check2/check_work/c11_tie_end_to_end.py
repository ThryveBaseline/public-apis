"""Check 11: the tie of LASTWIN end to end, on MADE-UP relabelled copies of the 2024 season (labels 9025, 9026: NOT data of 2025
or 2026). In copy 9025 the `prev` column of one panel (fx) is blanked, as the NOPREV rule will blank flusight and covidhub in
2025. Copy 9026 is the 2024 season unchanged and takes 9025's table as 'the season before'."""
import csv, json, os, shutil, subprocess, sys
W = "check_work/tie"; shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
def copy(label):
    d = f"{W}/s{label}_COPY_OF_2024_NOT_REAL"; shutil.copytree("lab/arc20/dev2024", d); os.remove(d + "/rules.json"); os.remove(d + "/rules_out.txt")
    p = json.load(open(d + "/pool.json")); p["season"] = label; json.dump(p, open(d + "/pool.json", "w"), indent=1); return d
a = copy(9025); f = a + "/data/fx__s2024.csv"; R = list(csv.reader(open(f)))
with open(f, "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(R[0]); [w.writerow(r[:3] + [""]) for r in R[1:]]
run = lambda *c: subprocess.run(["python3", "-s", "-B", *c], capture_output=True, text=True, env=dict(os.environ, OPENBLAS_NUM_THREADS="1"))
p = run("lab/arc20/rules20.py", a, a + "/rules.json", "lab/arc20/dev2024/rules.json"); print("9025 exit", p.returncode, p.stdout.splitlines()[0])
ra = {r["panel"]: r for r in json.load(open(a + "/rules.json"))}["fx"]
print("copy 9025, fx with every prev blank: with_prev", ra["checks"]["with_prev"], "| NAIVE", repr(ra["adv"]["NAIVE"]), "| SEASONAL", repr(ra["adv"]["SEASONAL"]), "| FIXED", round(ra["adv"]["FIXED"], 3), "| SEASONAL - NAIVE", ra["adv"]["SEASONAL"] - ra["adv"]["NAIVE"])
b = copy(9026); p = run("lab/arc20/rules20.py", b, b + "/rules.json", a + "/rules.json"); print("9026 exit", p.returncode)
rb = {r["panel"]: r for r in json.load(open(b + "/rules.json"))}["fx"]
print("copy 9026, fx: LASTWIN took", rb["took"]["LASTWIN"], "| scores there: NAIVE", round(rb["adv"]["NAIVE"], 3), "SEASONAL", round(rb["adv"]["SEASONAL"], 3), "LASTWIN", round(rb["adv"]["LASTWIN"], 3), "| the registered rule (NAIVE on a tie) would give", round(rb["adv"]["NAIVE"], 3))
for d in (a, b):
    os.makedirs(d + "/readers/K1"); os.makedirs(d + "/readers/N1")
    for n in ("K1", "N1"):
        open(f"{d}/readers/{n}/answers.csv", "w").write("key,family,dial,confidence,recognised\n" + "".join(f"{i + 1:03d},persist,,,\n" for i in range(20)))
p = run("lab/arc20/analyse20.py", a, b); print("\n".join(l for l in p.stdout.splitlines() if "same sign" in l), p.stderr[-200:])

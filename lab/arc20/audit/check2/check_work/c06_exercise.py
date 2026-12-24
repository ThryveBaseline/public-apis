"""Check 6: exercise rules20.py and analyse20.py with MADE-UP readers on the 2024 table and on two RELABELLED COPIES of the
2024 season (labelled seasons 9025 and 9026: they are the 2024 files, NOT data of 2025 or 2026)."""
import csv, json, os, shutil, subprocess, sys, math
W = "check_work/ex"; shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
ENV = dict(os.environ, OPENBLAS_NUM_THREADS="1")
def run(cmd, env=None, show=True):
    p = subprocess.run(cmd, capture_output=True, text=True, env=dict(ENV, **(env or {})))
    return p.returncode, p.stdout, p.stderr
def copy_season(label):
    d = f"{W}/s{label}_COPY_OF_2024_NOT_REAL"; shutil.copytree("lab/arc20/dev2024", d); os.remove(d + "/rules.json"); os.remove(d + "/rules_out.txt")
    pool = json.load(open(d + "/pool.json")); pool["season"] = label; json.dump(pool, open(d + "/pool.json", "w"), indent=1); return d
pool = json.load(open("lab/arc20/dev2024/pool.json")); names = [c["package"] for c in pool["candidates"]]
SEAS = {"ghcn", "cabi", "citibike_jc", "divvy", "baywheels", "bluebikes", "rki_are", "rki_flu", "respicast_ili", "respicast_ari", "rki_rsv"}
def write(d, reader, answers, header="key,family,dial,confidence,recognised", bom=False, nl="\n"):
    f = f"{d}/readers/{reader}"; os.makedirs(f, exist_ok=True)
    with open(f + "/answers.csv", "w", newline="", encoding="utf-8-sig" if bom else "utf-8") as fh:
        fh.write(header + nl)
        for i, a in enumerate(answers): fh.write(f"{i + 1:03d},{a[0]},{a[1]},{a[2]}," + nl)
made = [("seasonal", "", "0.7") if n in SEAS else ("persist", "", "") for n in names]; allp = [("persist", "", "")] * len(names)

print("=== A. rules20 on a relabelled copy without the earlier table (season 9025 > 2024) ===")
d25 = copy_season(9025); rc, out, err = run(["python3", "-s", "-B", "lab/arc20/rules20.py", d25, d25 + "/rules.json"]); print("exit", rc, "| stderr:", err.strip()[:200], "| rules.json written:", os.path.exists(d25 + "/rules.json"))
print("=== B. the same with a failed shape: fx has FIXED (logis 0.1/0.1) as an error entry, ghcn has sat 0.2 with rmse NaN, cabi has line as an error ===")
for pn, fam, dial, how in (("fx", "logis", [0.1, 0.1], "error"), ("ghcn", "sat", 0.2, "nan")):
    p = f"{d25}/ceiling/{pn}__s2024.json"; j = json.load(open(p))
    for l in j["laws"]:
        if l["family"] == fam and l["dial"] == dial:
            if how == "error": l.pop("rmse"); l.pop("J", None); l["error"] = "made up"
            else: l["rmse"] = float("nan")
    json.dump(j, open(p, "w"), indent=1)
rc, out, err = run(["python3", "-s", "-B", "lab/arc20/rules20.py", d25, d25 + "/rules.json", "lab/arc20/dev2024/rules.json"]); print("exit", rc, err.strip()[-300:]); print("\n".join(out.splitlines()[:3]))
r25 = json.load(open(d25 + "/rules.json")); by = {r["panel"]: r for r in r25}
print("fx: FIXED", by["fx"]["adv"]["FIXED"], "NAIVE", by["fx"]["adv"]["NAIVE"], "failed", by["fx"]["failed"], "laws", len(by["fx"]["laws"]), "| ghcn failed", by["ghcn"]["failed"], "sat/0.2 scored", by["ghcn"]["laws"]["sat/0.2"], "NAIVE", by["ghcn"]["adv"]["NAIVE"])
r24 = {r["panel"]: r for r in json.load(open("lab/arc20/dev2024/rules.json"))}
want = {p: max(("NAIVE", "SEASONAL", "FIXED"), key=lambda k: r24[p]["adv"][k]) for p in names}
print("LASTWIN took, against the best of three in the 2024 table: mismatches", [(p, by[p]["took"]["LASTWIN"], want[p]) for p in names if by[p]["took"]["LASTWIN"] != want[p]], "; rki_rsv took", by["rki_rsv"]["took"]["LASTWIN"])
# line failing
d26 = copy_season(9026); p = f"{d26}/ceiling/cabi__s2024.json"; j = json.load(open(p))
for l in j["laws"]:
    if l["family"] == "line": l.pop("rmse"); l["error"] = "made up"
json.dump(j, open(p, "w"), indent=1)
rc, out, err = run(["python3", "-s", "-B", "lab/arc20/rules20.py", d26, d26 + "/rules.json", d25 + "/rules.json"]); print("line failing on one panel: exit", rc, "|", err.strip().splitlines()[-1][:160] if err.strip() else "")
shutil.copy("lab/arc20/dev2024/ceiling/cabi__s2024.json", p)
rc, out, err = run(["python3", "-s", "-B", "lab/arc20/rules20.py", d26, d26 + "/rules.json", d25 + "/rules.json"]); print("restored: exit", rc)
# a wrong earlier table is accepted without a word (the table of 2024 given for 'season 9026')
dX = copy_season(9027); rc, out, err = run(["python3", "-s", "-B", "lab/arc20/rules20.py", dX, dX + "/rules.json", "lab/arc20/dev2024/rules.json"]); print("an earlier table that is not of the season before (2024's for 9027): exit", rc, "| any warning:", bool(err.strip()))
shutil.rmtree(dX)

print("\n=== C. analyse20 on the real 2024 table with made-up readers ===")
d24 = f"{W}/s2024_real_table_madeup_readers"; os.makedirs(d24); [shutil.copy(f"lab/arc20/dev2024/{f}", d24) for f in ("rules.json", "pool.json")]
write(d24, "K1", made); write(d24, "N1", allp)
rc, out, err = run(["python3", "-s", "-B", "lab/arc20/analyse20.py", d24]); open(f"{W}/C_out.txt", "w").write(out + err)
print("exit", rc); print("\n".join(l for l in out.splitlines() if l.strip().startswith(("K1", "N1", "arm K (", "arm N (", "arm K minus NAIVE", "arm K minus WINSEAS", "V1", "V2", "arm K is above", "arm N is above", "'seasonal' answered")) or "arm K minus arm N" in l))
print("\n=== D. loose files: K2 with a byte-order mark, blanks and capitals in the header, CRLF; folders K2_old, Kx, N1.bak, k3 that must not count ===")
write(d24, "K2", made, header=" Key , Family ,DIAL, Confidence ,Recognised", bom=True, nl="\r\n")
for bad in ("K2_old", "Kx", "N1.bak", "k3"): write(d24, bad, [("exp", "0.3", "0.9")] * len(names))
rc, out, err = run(["python3", "-s", "-B", "lab/arc20/analyse20.py", d24]); print("exit", rc); print("\n".join(l for l in out.splitlines() if l.strip().startswith(("K1", "K2", "N1", "Kx", "k3", "arm K (", "arm N ("))))
print("\n=== E. the two environment variables ===")
for env in ({"ARC20_DROP_READERS": "2024:K2"}, {"ARC20_DROP_READERS": "2024:K9"}, {"ARC20_DROP_READERS": "2024:K1, 2024:K2"}, {"ARC20_DROP_READERS": "K2"}, {"ARC20_DROP_PANELS": "2024:fx"}, {"ARC20_DROP_PANELS": "2024:fxx"}, {"ARC20_DROP_PANELS": "2024:fx, 2024:ghcn"}, {"ARC20_DROP_PANELS": "fx"}):
    rc, out, err = run(["python3", "-s", "-B", "lab/arc20/analyse20.py", d24], env); ls = out.splitlines()
    print(env, "-> exit", rc, "|", next((l for l in ls if "=====" in l), "").strip("= "), "|", next((l for l in ls if l.startswith("LEFT OUT")), "no LEFT OUT line"), "|", next((l.strip()[:38] for l in ls if l.strip().startswith("arm K (")), ""), "|", (err.strip().splitlines() or [""])[-1][:90])
print("\n=== F. three seasons (2024 real table; 9025 and 9026 are relabelled copies of 2024): the cross-season part and a failed-shape answer ===")
fx_i = names.index("fx"); ghcn_i = names.index("ghcn")
for d in (d25, d26):
    a = list(made); a[fx_i] = ("logis", "0.1/0.1", "0.6"); a[ghcn_i] = ("sat", "0.20", "0.6"); write(d, "K1", a); write(d, "N1", allp)
rc, out, err = run(["python3", "-s", "-B", "lab/arc20/analyse20.py", d24, d25, d26]); open(f"{W}/F_out.txt", "w").write(out + err); print("exit", rc, err.strip()[-200:])
print("\n".join(l for l in out.splitlines() if "could not fit" in l or "same sign" in l or "V3" in l or "across seasons" in l or l.strip().startswith(("K1:", "the rule with the highest")) or "above" in l and "rules by the mean" in l))
# analyse20 without LASTWIN for a season after 2024
dY = copy_season(9028); shutil.copy("lab/arc20/dev2024/rules.json", dY + "/rules.json"); rc, out, err = run(["python3", "-s", "-B", "lab/arc20/analyse20.py", dY]); print("analyse20 on a season after 2024 whose rules.json lacks LASTWIN: exit", rc, "|", err.strip()[:140]); shutil.rmtree(dY)

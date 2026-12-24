"""Dry run material: three copies of the 2024 development season relabelled as seasons 2024, 2025, 2026 (COPIES OF 2024, in a folder named FAKE), with made-up readers. Not data of any other year."""
import csv, json, os, random, shutil, sys
src, dst = sys.argv[1], sys.argv[2]; random.seed(5)
K = {"ghcn", "cabi", "citibike_jc", "divvy", "baywheels", "bluebikes", "rki_flu", "rki_are", "respicast_ili", "respicast_ari", "rki_rsv"}
for tag, year in (("A", 2024), ("B", 2025), ("C", 2026)):
    d = os.path.join(dst, tag); shutil.copytree(src, d, ignore=shutil.ignore_patterns("rules.json", "rules_out.txt", "*_log.txt"))
    pool = json.load(open(os.path.join(d, "pool.json"))); pool["season"] = year; json.dump(pool, open(os.path.join(d, "pool.json"), "w"), indent=1)
    for r, (bom, head) in {"K1": ("", "key,family,dial,confidence,recognised"), "K2": ("\ufeff", "key, family ,dial,confidence,recognised"), "N1": ("", "key,family,dial,confidence,recognised"), "N2": ("", "Key,Family,Dial,Confidence,Recognised"), "Kx": ("", "key,family,dial,confidence,recognised")}.items():
        os.makedirs(os.path.join(d, "readers", r)); lines = [head]
        for c in pool["candidates"]:
            k = f"{c['order']:03d}"
            if r[0] == "K":
                a = ("seasonal", "", "0.7") if c["package"] in K else ("persist", "", "0.6")
                if r == "K2" and c["package"] == "fx": a = ("sat", "0.20", "0.4")
                if r == "K2" and c["package"] == "my_blood": a = ("wobble", "3", "0.9")
            else:
                a = random.choice([("persist", "", "0.5"), ("persist", "", "0.5"), ("sat", "0.1", "0.55"), ("logis", "0.25/0.1", "0.6"), ("seasonal", "", "0.5")])
            lines.append(f"{k},{a[0]},{a[1]},{a[2]},")
        open(os.path.join(d, "readers", r, "answers.csv"), "w", encoding="utf-8").write(bom + "\n".join(lines) + "\n")
print("made")

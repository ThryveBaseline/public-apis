"""Second check, c2: what a case file shows (observations a subject, subjects shown), and which words of the
numbers-only readers' notes are column names (tools/doclist.txt) that stand in no case file. Reads saved files only."""
import sys, os, re, json, csv, collections
P = sys.argv[1]
idx = {d["key"]: d for d in json.load(open(os.path.join(P, "windows", "index.json")))}
shown = collections.Counter(); nobs = collections.Counter(); allw = ""
for k in sorted(idx):
    t = open(os.path.join(P, "windows", k + ".txt")).read(); allw += t
    m = re.search(r"(\d+) subjects' known observations", t); rows = [l for l in t.splitlines() if l.startswith("   (")]
    per = collections.Counter(len(re.findall(r"\(", l)) for l in rows)
    shown[int(m.group(1))] += 1; nobs[idx[k]["N"]] += 1
    if int(m.group(1)) != len(rows) or set(per) != {idx[k]["N"]}:
        print("   odd:", k, m.group(1), len(rows), dict(per), idx[k]["N"])
    if int(m.group(1)) < 10: print(f"   {k} {idx[k]['dataset']}: {m.group(1)} subjects shown, {idx[k]['subjects']} in the fleet")
print("subjects shown -> cases:", dict(shown)); print("observations a subject (N) -> cases:", dict(nobs))
print("does a case file hold the fleet's mean and the whole input range:", sum("fleet mean at each" in open(os.path.join(P, "windows", k + ".txt")).read() and "lowest value in the whole record" in open(os.path.join(P, "windows", k + ".txt")).read() for k in idx), "of", len(idx))
doc = {}
for i, line in enumerate(open(os.path.join(P, "tools", "doclist.txt"))):
    p = line.split(); doc[f"{i+1:03d}"] = dict(ds=p[0] + "/" + p[1], id=p[2], x=p[3], y=p[4])
assert all(doc[k]["ds"] == idx[k]["dataset"] for k in idx)
print("\ncolumn names of the case's own dataset in a numbers-only reader's note (whole word, case kept), and whether the word is in the case's own file / in any case file:")
for r in ("N1", "N2", "N3"):
    for row in csv.DictReader(open(os.path.join(P, "readers", r, "answers.csv"), newline="")):
        k = row["key"].strip().zfill(3); rec = (row.get("recognised") or "")
        own = open(os.path.join(P, "windows", k + ".txt")).read()
        for role in ("y", "x", "id"):
            for col in doc[k][role].split("+"):
                if re.search(r"(?<![A-Za-z0-9_])" + re.escape(col) + r"(?![A-Za-z0-9_])", rec):
                    print(f"   {r} {k} {doc[k]['ds']}: {role} column '{col}' in note [{rec}]; in own case file {col in own}; in any case file {col in allw}")
print("\nnumbers in the numbers-only readers' notes that stand nowhere in the case's own file:")
for r in ("N1", "N2", "N3"):
    for row in csv.DictReader(open(os.path.join(P, "readers", r, "answers.csv"), newline="")):
        k = row["key"].strip().zfill(3); rec = (row.get("recognised") or ""); own = open(os.path.join(P, "windows", k + ".txt")).read()
        miss = [n for n in re.findall(r"(?<![\d.])\d+(?![\d.])", rec) if not re.search(r"(?<![\d.])" + n + r"(?![\d.])", own)]
        if miss: print(f"   {r} {k} {doc[k]['ds']}: {miss}   [{rec}]")

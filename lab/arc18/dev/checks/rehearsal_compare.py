"""Compare two output folders of run18.sh on the same pool files: every result file, the record of each part
and the planted check, leaving out the seconds recorded and the mark of a dataset read from a stopped start;
then the analysis. Usage: python3 rehearsal_compare.py <earlier output folder> <later output folder>"""
import difflib, glob, json, os, sys

A, B = sys.argv[1], sys.argv[2]
LEFT_OUT = ("sec", "seconds", "read_from_a_stopped_run")


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if k not in LEFT_OUT}
    if isinstance(o, list):
        return [strip(x) for x in o]
    return o


def load(p):
    with open(p) as fh:
        return json.load(fh)


for part in ("one", "multi"):
    a = sorted(os.path.basename(x) for x in glob.glob(os.path.join(A, part, "real", "*.json")))
    b = sorted(os.path.basename(x) for x in glob.glob(os.path.join(B, part, "real", "*.json")))
    print(f"part {part}: result files {len(a)} and {len(b)}; the same names: {a == b}")
    differ = [n for n in a if n in b and strip(load(os.path.join(A, part, "real", n))) != strip(load(os.path.join(B, part, "real", n)))]
    whole = [n for n in a if n in b and load(os.path.join(A, part, "real", n)) == load(os.path.join(B, part, "real", n))]
    print(f"   equal but for the seconds recorded: {len(a) - len(differ)} of {len(a)}; equal with the seconds: {len(whole)}; different: {differ}")
    pa, pb = load(os.path.join(A, part, "pool.json")), load(os.path.join(B, part, "pool.json"))
    rows = [r for r in (pb if isinstance(pb, list) else pb.get("rows", pb.get("candidates", []))) if isinstance(r, dict)]
    print(f"   the part's record equal but for seconds and the mark: {strip(pa) == strip(pb)}; "
          f"rows marked as read from a stopped start in the later one: {sum(1 for r in rows if r.get('read_from_a_stopped_run'))} of {len(rows)}")
print("planted check equal but for seconds:", strip(load(os.path.join(A, "planted.json"))) == strip(load(os.path.join(B, "planted.json"))))
print("analysis18.json identical:", load(os.path.join(A, "analysis18.json")) == load(os.path.join(B, "analysis18.json")))
ta, tb = (open(os.path.join(x, "analysis18.txt")).read().split("\n") for x in (A, B))
d = [l for l in difflib.unified_diff(ta, tb, lineterm="", n=0) if l[:1] in "+-" and l[:3] not in ("+++", "---")]
print(f"analysis18.txt: {len(ta)} and {len(tb)} lines; lines that differ: {len(d) // 2 if len(d) % 2 == 0 else len(d)}")
for l in d:
    print("   " + l[:230])

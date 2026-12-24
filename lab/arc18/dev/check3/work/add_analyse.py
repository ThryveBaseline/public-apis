"""analyse18.py as it now stands (work/add_code/arc18, a copy of after/arc18) beside the file checked before (work/arc18), on
sets made from the last rehearsal's own records (its five panels taken twice, so that part B is scored), with the
controls' records edited. usage: add_analyse.py <audit folder>"""
import sys, os, json, shutil, subprocess, copy, difflib
B = sys.argv[1]; O = os.path.join(B, "rehearsal_out"); W = os.path.join(B, "work", "add_tmp", "fab")
OLD = os.path.join(B, "work", "arc18", "analyse18.py"); NEW = os.path.join(B, "work", "add_code", "arc18", "analyse18.py")
def run(code, out):
    r = subprocess.run([sys.executable, "-s", "-B", code, out], capture_output=True, text=True); return r.stdout + (("\nERROR " + r.stderr.strip().splitlines()[-1]) if r.returncode else "")
def build(tag, edit, full=False):
    out = os.path.join(W, "set"); shutil.rmtree(out, ignore_errors=True); os.makedirs(os.path.join(out, "multi", "real")); shutil.copytree(os.path.join(O, "one"), os.path.join(out, "one"))
    pool = json.load(open(os.path.join(O, "multi", "pool.json"))); rows = []
    for rep in range(2):
        for r in pool["candidates"]:
            d = json.load(open(os.path.join(O, "multi", "real", r["result"]))); r2 = dict(r, order=str(len(rows) + 1), result=f"{len(rows) + 1:03d}.json"); edit(len(rows), d); json.dump(d, open(os.path.join(out, "multi", "real", r2["result"]), "w")); rows.append(r2)
    json.dump(dict(pool, candidates=rows), open(os.path.join(out, "multi", "pool.json"), "w"))
    a, b = run(OLD, out), run(NEW, out); print(f"\n--- {tag}")
    pick = lambda t: [l.strip() for l in t.splitlines() if l.strip().startswith(("B8 ", "B16 ", "ERROR")) or "the control kept the line in" in l and "by fleet size" in l]  # noqa: E731
    for name, t in (("before", a), ("now", b)):
        for l in pick(t):
            l = l.split("; T18s against T18l")[0]; l = ("by fleet size: " + l.split("(by fleet size: ")[1]) if "by fleet size" in l else l; print(f"   {name:<7}{l[:215]}")
    if full:
        d = [l for l in difflib.unified_diff(a.splitlines(), b.splitlines(), lineterm="", n=0) if l[:1] in "+-" and l[:3] not in ("+++", "---")]; print(f"   lines of the whole analysis that differ between the two files: {len(d)}"); [print("      " + l[:150]) for l in d]
        ja = json.load(open(os.path.join(out, "analysis18.json")))  # written last by the new file
        print("   analysis18.json (now), control_kept and control_kept_level_free:", ja["B"]["control_kept"], ja["B"]["control_kept_level_free"])
info = lambda d, j, f: d["cells"][j]["forms"][f]["info"]  # noqa: E731
def plain(k, d): pass
def a(k, d):  # T18n: in one cell the evidence took a curve whose whole-fleet fit failed (the record fleet18.both writes then); in two it took a curve and used it
    if k == 0:
        i = info(d, 0, "T18n"); i["kind_by_evidence"] = "f(x1)"; i["failed"] = ["f(x1) (on the whole fleet)"]
        for j in (1, 2): info(d, j, "T18n")["kind"] = info(d, j, "T18n")["kind_by_evidence"] = "f(x1)"
def b(k, d):  # the same for T18fn, by its own key
    if k == 0:
        i = info(d, 0, "T18fn"); i["kind_by_level_free"] = "f(x1)"; i["failed"] = ["f(x1) (on the whole fleet)"]
        for j in (1, 2): info(d, j, "T18fn")["kind"] = info(d, j, "T18fn")["kind_by_level_free"] = "f(x1)"
def c(k, d):  # T18n failed in one cell, and its evidence took a curve in two (one of them used, one fallen back)
    if k == 0:
        d["cells"][3]["forms"]["T18n"] = {"error": "x", "rmse": None, "info": {}}; info(d, 0, "T18n")["kind_by_evidence"] = "f(x1)"; info(d, 1, "T18n")["kind"] = info(d, 1, "T18n")["kind_by_evidence"] = "f(x1)"
def dd(k, d):  # records without the two keys (as code before them wrote); one T18n cell used a curve
    for cc in d["cells"]:
        for f in ("T18n", "T18fn"):
            cc["forms"][f]["info"].pop("kind_by_evidence", None); cc["forms"][f]["info"].pop("kind_by_level_free", None)
    if k == 0: info(d, 0, "T18n")["kind"] = "f(x1)"
def e(k, d):  # T18n is not among a cell's forms at all
    if k == 0: del d["cells"][0]["forms"]["T18n"]
def f(k, d):  # both evidences take the same curve, its whole-fleet fit fails: T18fn's record is T18n's with another "by"
    if k == 0:
        for j in (0, 1, 2):
            i = info(d, j, "T18n"); i["kind_by_evidence"] = i["kind_by_level_free"] = "f(x1)"; i["failed"] = ["f(x1) (on the whole fleet)"]; d["cells"][j]["forms"]["T18fn"]["info"] = dict(copy.deepcopy(i), by="the evidence with the level left free")
def g(k, d):  # the other evidence's key says a curve in three cells of each control: neither count may move
    if k == 0:
        for j in (0, 1, 2): info(d, j, "T18n")["kind_by_level_free"] = "f(x1)"; info(d, j, "T18fn")["kind_by_evidence"] = "f(x1)"
for tag, ed, full in (("0. the rehearsal's records unchanged, ten datasets", plain, True), ("a. T18n: the evidence takes a curve in 3 cells of the first dataset; in one of them the whole-fleet fit fails and the line predicts", a, False),
                      ("b. the same for T18fn", b, False), ("c. T18n failed in one cell; its evidence takes a curve in two others", c, False), ("d. records without the two keys; one T18n cell used a curve", dd, False),
                      ("e. one cell has no T18n at all", e, False), ("f. both evidences take the same curve in 3 cells and its whole-fleet fit fails", f, False), ("g. each control's record names a curve under the OTHER evidence's key in 3 cells", g, False)):
    build(tag, ed, full)
shutil.rmtree(W, ignore_errors=True)

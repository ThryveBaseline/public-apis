"""analyse18.py as it now stands on the last rehearsal's output: as written, and with the mark of a restart
("read_from_a_stopped_run": true) on every row of both pool.json; and against the analysis the rehearsal itself wrote.
usage: add_marks.py <audit folder>"""
import sys, os, json, shutil, subprocess
B = sys.argv[1]; O = os.path.join(B, "rehearsal_out"); W = os.path.join(B, "work", "add_tmp", "marks"); NEW = os.path.join(B, "work", "add_code", "arc18", "analyse18.py")
def run(mark):
    shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
    for p in ("one", "multi"):
        shutil.copytree(os.path.join(O, p), os.path.join(W, p))
        if mark:
            f = os.path.join(W, p, "pool.json"); d = json.load(open(f)); d["candidates"] = [dict(r, read_from_a_stopped_run=True) for r in d["candidates"]]; json.dump(d, open(f, "w"), indent=1)
    shutil.copy(os.path.join(O, "planted.json"), W); r = subprocess.run([sys.executable, "-s", "-B", NEW, W], capture_output=True, text=True); return r.stdout, r.returncode, open(os.path.join(W, "analysis18.json")).read()
a, ca, ja = run(False); b, cb, jb = run(True); shutil.rmtree(os.path.join(B, "work", "add_tmp"), ignore_errors=True)
print(f"exit codes {ca}, {cb}; the analysis text with the mark on every row equals the one without: {a == b}; analysis18.json likewise: {ja == jb}; the word 'stopped' in the text: {'stopped' in b}")
own = open(os.path.join(O, "analysis18.txt")).read().splitlines(); now = a.splitlines(); d = [(x, y) for x, y in zip(own, now) if x != y]
print(f"against the rehearsal's own analysis18.txt ({len(own)} lines, now {len(now)}): {len(d)} lines differ"); [print("   was: " + x.strip()[:150] + "\n   now: " + y.strip()[:150]) for x, y in d]

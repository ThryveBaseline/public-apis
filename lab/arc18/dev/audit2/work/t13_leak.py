"""held-out outcomes: every held-out outcome of a cell is replaced by noise and the cell is run again. The learner's choice, evidence and
predictions, the rival's predictions and the chooser's pick must not move (only the scores may)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wl import *
f, idc, oc, xcs, yc = SETS["grunfeld"]; subj = R.load(os.path.join(DATA, f), idc, oc, xcs, yc); N, keep = R.plan(subj, 2); g = np.random.default_rng(1); out = []; preds = []
orig_run = R.run
def spy(form, *a):  # noqa: E302
    p, info = orig_run(form, *a); preds[-1].setdefault(form, []).append(np.array(p)); return p, info
R.run = spy
for alt in (False, True):
    s2 = {k: v.copy() for k, v in subj.items()}; preds.append({})
    if alt:  # the windows of spread seed 1 are found with the cell's own generator; everything outside them is overwritten
        rng = np.random.default_rng([1, True])
        for k in keep:
            v = s2[k]; st = int(rng.integers(0, len(v) - N + 1)); m = np.ones(len(v), bool); m[st:st + N] = False; v[m, -1] = g.normal(0, 1000, int(m.sum()))
    c = R.cell(s2, keep, N, "spread", 1, forms=["RC", "GAMM", "T18"]); out.append(c)
R.run = orig_run; a, b = out
print("T18 kind and evidence the same:", a["forms"]["T18"]["info"]["kind"] == b["forms"]["T18"]["info"]["kind"] and a["forms"]["T18"]["info"]["evidence"] == b["forms"]["T18"]["info"]["evidence"], "| chooser's pick and its held-back-end errors the same:", a["forms"]["CV"]["picked"] == b["forms"]["CV"]["picked"] and a["forms"]["CV"]["ends"] == b["forms"]["CV"]["ends"])
print("largest change of any prediction, by form (scored fits and the chooser's refits):", {f_: max(float(np.abs(x - y_).max()) for x, y_ in zip(preds[0][f_], preds[1][f_])) for f_ in preds[0]}, "| errors before and after (must differ):", round(a["forms"]["T18"]["rmse"], 3), round(b["forms"]["T18"]["rmse"], 1))
import json
for l in open(os.path.join(HERE, "out", "t06_grunfeld_spread_1.jsonl")):
    r = json.loads(l)
    if r["kind"] != "line":
        print("Grunfeld spread 3 control, window means of the scaled outcome by subject:", r["level_raw"], "| median of the others", round(float(np.median(r["level_raw"][1:])), 2))

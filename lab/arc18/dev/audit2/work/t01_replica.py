"""the audit's instrumented copy of the choice (wl.tool_x) against fleet18.tool itself: same kind, same evidence, on development cells, the control and a null fleet"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wl import *
bad = 0
for which, mode, seed, ctrl in (("grunfeld", "spread", 3, False), ("grunfeld", "spread", 3, True), ("grunfeld", "spread", 2, True), ("gasoline", "spread", 1, False)):
    Xtr, otr, ytr, Xte, ote, yte, ok, keep = cellarrays(which, mode, seed)
    if ctrl:
        Xtr, Xte, who = control(Xtr, Xte, seed)
    t0 = time.time(); p, info = F.tool(Xtr, ytr, Xte, otr, ote, seed); t1 = time.time(); tx = tool_x(Xtr, ytr, Xte, otr, ote, seed); pick, evd = decide(evidence(tx, ytr), tx["margin"]); same = pick == info["kind"] and evd == info["evidence"] and sum(r["moved"] for r in tx["rec"]) == info["line_moved_in_folds"]; bad += not same
    print(which, mode, seed, "control" if ctrl else "T18", "| tool:", info["kind"], info["evidence"], "| copy:", pick, "identical" if same else evd, f"| {t1 - t0:.1f}s {time.time() - t1:.1f}s", flush=True)
print("copies that differ from fleet18.tool:", bad)

"""the branch of fleet18.tool that moves the line to a higher optimum found from a candidate's variances: control cells where it fired in
t06_control.py. The audit's copy against the tool itself; the line's criterion before and after; the evidence of the candidates against the
line as it would have been without the move."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wl import *
bad = 0
for which, mode, seed in (("grunfeld", "spread", 4), ("grunfeld", "spread", 7), ("grunfeld", "spread", 20), ("gasoline", "spread", 5)):
    Xtr, otr, ytr, Xte, ote, yte, ok, keep = cellarrays(which, mode, seed); Xtr, Xte, who = control(Xtr, Xte, seed); p, info = F.tool(Xtr, ytr, Xte, otr, ote, seed); tx = tool_x(Xtr, ytr, Xte, otr, ote, seed); pick, evd = decide(evidence(tx, ytr), tx["margin"]); nm = sum(r["moved"] for r in tx["rec"]); same = pick == info["kind"] and evd == info["evidence"] and nm == info["line_moved_in_folds"]; bad += not same

    def unmoved(name, p_, r, Z, Oms):  # the line as first fitted, every candidate as kept from its first two starts
        return r["pl0"] if name == "line" else (r["both"][name][0] if r["both"][name][0]["J"] > r["both"][name][1]["J"] else r["both"][name][1])
    pick0, ev0 = decide(evidence(tx, ytr, change=unmoved), tx["margin"]); b = max((k for k in evd if k != "line"), key=lambda k: evd[k]); b0 = max((k for k in ev0 if k != "line"), key=lambda k: ev0[k]); w = max(evd, key=lambda k: abs(evd[k] - ev0[k]))
    js = "; ".join(f"fold {i}: line {r['pl0']['J']:.2f} -> {r['pl']['J']:.2f}, candidates lifted by the third fit {sum(len(v) == 3 and v[2]['J'] > max(v[0]['J'], v[1]['J']) + F.MODE for v in r['both'].values())} of {len(r['both'])}" for i, r in enumerate(tx["rec"]) if r["moved"])
    print(f"{which} {mode} {seed} control: copy {'identical' if same else 'DIFFERS'} (kind {info['kind']}, line moved in {nm} folds) | {js} | best evidence with the move {b} {evd[b]:+.2f}, without it {b0} {ev0[b0]:+.2f} (takes {pick0}); largest change of a kind's evidence: {w} {ev0[w]:+.2f} -> {evd[w]:+.2f}; margin {tx['margin']:.2f}", flush=True)
print("copies that differ from fleet18.tool:", bad)

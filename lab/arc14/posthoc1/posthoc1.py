"""ARC-14 post-hoc 1: by what route does invention cost accuracy on rules it cannot reach?

NOT registered. Written after the registered result (RESULTS.md) was seen, and committed with EXPECT.md before
it was run. It reads the stored predictions of the registered run and runs no tool.

For every position the stored record says, for the old tool (FULL) and the new one (INV), whether a table was in
charge, whether remembered laws held more than half of the weight on the first rung ("known"), and the rung.
A position's state is, for each tool:
    T  a table is in charge
    K  remembered laws are in charge (known, no table)
    I  the rung of laws with an invented term, no table (INV only)
    O  anything else
Each position is given exactly one route, from the two states:
    memory     INV is in state K
    invented   INV is in state I
    tables     INV is in state T, or INV is in state O and FULL is in state T
    rest       INV is in state O and FULL is not in state T
A route's net is the number of positions where INV is right minus the number where FULL is right, over scored
positions 3 to 23.

python3 -s posthoc1.py <test14.npz> <results folder> <out.json>"""
import hashlib
import json
import sys
from math import comb

import numpy as np

LOSERS = ["m23_no_backtrack_walk", "m54_avoid_previous", "m62_residue_gate", "m14_crossed_wires"]
ROUTES = ("memory", "invented", "tables", "rest")


def sign_p(w, l):
    n = w + l
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, i) for i in range(0, min(w, l) + 1)) / 2 ** n)


def main(path, resdir, outp):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 22), b""):
            h.update(blk)
    assert h.hexdigest() == open(f"{resdir}/test14.sha256").read().strip(), "not the registered run's predictions"
    Z = np.load(path); meta = json.loads(str(Z["meta"])); names = meta["names"]; C = meta["classes"]
    A = json.load(open(f"{resdir}/analysis14.json"))["streams"]
    out = {"streams": {}}
    for sn in ("BLIND3", "BLIND2"):
        g = lambda key: Z[f"{sn}/{key}"]  # noqa: E731
        xs = g("xs").astype(int); kind = g("kind").astype(int); N = len(xs); idx = np.arange(N)
        kname = {int(q): names[str(int(q))] for q in np.unique(kind)}; kof = {v: k for k, v in kname.items()}
        okF = (g("p_FULL").argmax(-1) == xs)[:, 3:]; okI = (g("p_INV").argmax(-1) == xs)[:, 3:]
        tF, tI = g("tabled_FULL")[:, 3:], g("tabled_INV")[:, 3:]; kF, kI = g("known_FULL")[:, 3:], g("known_INV")[:, 3:]
        rI = g("rung_INV").astype(int)[:, 3:]; rF = g("rung_FULL").astype(int)[:, 3:]
        assert not (tF & kF).any() and not (tI & kI).any() and not (rF == 5).any()
        sI = np.where(tI, "T", np.where(kI, "K", np.where(rI == 5, "I", "O"))); sF = np.where(tF, "T", np.where(kF, "K", "O"))
        route = np.where(sI == "K", "memory", np.where(sI == "I", "invented", np.where((sI == "T") | (sF == "T"), "tables", "rest")))
        last = idx >= 3 * N // 4

        def cell(seqs):
            n = int(seqs.sum()); d = {"sequences": n}
            if not n:
                return d
            a, b = okF[seqs], okI[seqs]; d["FULL"], d["INV"] = float(a.mean()), float(b.mean()); d["net"] = int(b.sum()) - int(a.sum())
            d["routes"] = {}
            for r in ROUTES:
                m = route[seqs] == r
                d["routes"][r] = {"positions": int(m.sum()), "FULL_right": int(a[m].sum()), "INV_right": int(b[m].sum()), "net": int(b[m].sum()) - int(a[m].sum())}
            d["states"] = {}
            for x in "TKO":
                for y in "TKIO":
                    m = (sF[seqs] == x) & (sI[seqs] == y)
                    if m.any():
                        d["states"][f"FULL {x}, INV {y}"] = {"positions": int(m.sum()), "net": int(b[m].sum()) - int(a[m].sum())}
            d["early_net"] = int(b[:, :8].sum()) - int(a[:, :8].sum()); d["late_net"] = int(b[:, 8:].sum()) - int(a[:, 8:].sum())
            d["tabled"] = {"FULL": float(tF[seqs].mean()), "INV": float(tI[seqs].mean())}; d["known"] = {"FULL": float(kF[seqs].mean()), "INV": float(kI[seqs].mean())}
            per = b.sum(1) - a.sum(1); w, l = int((per > 0).sum()), int((per < 0).sum())
            d["paired"] = {"wins": w, "ties": n - w - l, "losses": l, "sign_p": sign_p(w, l)}
            return d

        S = {"N": N, "groups": {}}; rules = [k for k in kof if k in C]; worst = 0.0
        for k in sorted(kof, key=lambda q: kof[q]):
            for wn, wm in (("last", last), ("all", np.ones(N, bool))):
                S["groups"][f"{k}/{wn}"] = cell((kind == kof[k]) & wm)
            t = A[sn]["tools"]; want = t["INV"][f"kind/{k}/last"][0] - t["FULL"][f"kind/{k}/last"][0]; c = S["groups"][f"{k}/last"]
            worst = max(worst, abs(want - (c["INV"] - c["FULL"])))
        S["largest_difference_from_registered_gains"] = worst

        def many(ks):
            return np.isin(kind, [kof[k] for k in ks if k in kof])

        sets = {"easy kinds": ["static", "haw"], "easy kinds and language rules": ["static", "haw"] + [k for k in rules if C[k]["class"] == "language"],
                "rules beyond, not tabular": [k for k in rules if C[k]["class"] == "beyond" and not C[k]["tabular"]],
                "rules not shared": [k for k in rules if C[k]["class"] != "shared"], "rules shared": [k for k in rules if C[k]["class"] == "shared"]}
        if sn == "BLIND3":
            sets["four losers"] = LOSERS
        for nm, ks in sets.items():
            for wn, wm in (("last", last), ("all", np.ones(N, bool))):
                S["groups"][f"{nm}/{wn}"] = cell(many(ks) & wm)
        out["streams"][sn] = S
        print(f"\n== {sn}: largest difference from the registered per-rule gains {worst:.1e}")
        print(f"   {'group, last quarter':<40}{'seq':>4} {'FULL':>6} {'INV':>6} {'net':>5} | " + " ".join(f"{r:>16}" for r in ROUTES) + " | early late | tabled FULL INV | paired w/t/l (p)")
        for nm, d in S["groups"].items():
            if not nm.endswith("/last") or not d["sequences"]:
                continue
            print(f"   {nm[:-5]:<40}{d['sequences']:>4} {d['FULL']:>6.3f} {d['INV']:>6.3f} {d['net']:>+5d} | "
                  + " ".join(f"{d['routes'][r]['net']:>+6d} of {d['routes'][r]['positions']:>5}" for r in ROUTES)
                  + f" | {d['early_net']:>+5d} {d['late_net']:>+5d} | {d['tabled']['FULL']:.3f} {d['tabled']['INV']:.3f} | {d['paired']['wins']}/{d['paired']['ties']}/{d['paired']['losses']} ({d['paired']['sign_p']:.4f})")
        for nm in (["four losers/last", "m54_avoid_previous/last"] if sn == "BLIND3" else ["easy kinds and language rules/last"]):
            print(f"   states, {nm}: " + "; ".join(f"{k}: {v['net']:+d} of {v['positions']}" for k, v in S["groups"].get(nm, {}).get("states", {}).items()))
    json.dump(out, open(outp, "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:4])

"""ARC-14 post-hoc 2: gross regressions and gross improvements behind the nets of post-hoc 1.

NOT registered. Written after an outside review of RESULTS.md section 12 and committed with EXPECT.md before it
was run. It reads the stored predictions of the registered run and runs no tool.

Post-hoc 1 gave every scored position one route and reported, per route, the net: positions where the new tool
(INV) is right minus positions where the old one (FULL) is. A net hides how many positions moved each way. For
every route this script counts the four cells:
    both      FULL right, INV right
    lost      FULL right, INV wrong   (a gross regression)
    won       FULL wrong, INV right   (a gross improvement)
    neither   FULL wrong, INV wrong
so that net = won - lost. States and routes are those of posthoc1/posthoc1.py, copied here unchanged.

It also lists, by origin of the rule (authors 1 to 4: this lab's fresh instances; authors 5 and 6: authors from
other labs), the registered gain of every new rule and how many gains pass 0, 0.05 and 0.15.

python3 -s posthoc2.py <test14.npz> <results folder> <posthoc1.json> <out.json>"""
import hashlib
import json
import sys

import numpy as np

LOSERS = ["m23_no_backtrack_walk", "m54_avoid_previous", "m62_residue_gate", "m14_crossed_wires"]
ROUTES = ("memory", "invented", "tables", "rest")


def main(path, resdir, p1path, outp):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 22), b""):
            h.update(blk)
    assert h.hexdigest() == open(f"{resdir}/test14.sha256").read().strip(), "not the registered run's predictions"
    Z = np.load(path); meta = json.loads(str(Z["meta"])); names = meta["names"]; C = meta["classes"]
    A = json.load(open(f"{resdir}/analysis14.json"))["streams"]; P1 = json.load(open(p1path))["streams"]
    out = {"streams": {}, "largest_difference_from_posthoc1": 0}
    for sn in ("BLIND3", "BLIND2"):
        g = lambda key: Z[f"{sn}/{key}"]  # noqa: E731
        xs = g("xs").astype(int); kind = g("kind").astype(int); N = len(xs); idx = np.arange(N)
        kname = {int(q): names[str(int(q))] for q in np.unique(kind)}; kof = {v: k for k, v in kname.items()}
        okF = (g("p_FULL").argmax(-1) == xs)[:, 3:]; okI = (g("p_INV").argmax(-1) == xs)[:, 3:]
        tF, tI = g("tabled_FULL")[:, 3:], g("tabled_INV")[:, 3:]; kF, kI = g("known_FULL")[:, 3:], g("known_INV")[:, 3:]
        rI = g("rung_INV").astype(int)[:, 3:]
        sI = np.where(tI, "T", np.where(kI, "K", np.where(rI == 5, "I", "O"))); sF = np.where(tF, "T", np.where(kF, "K", "O"))
        route = np.where(sI == "K", "memory", np.where(sI == "I", "invented", np.where((sI == "T") | (sF == "T"), "tables", "rest")))
        last = idx >= 3 * N // 4; rules = [k for k in kof if k in C]

        def many(ks):
            return np.isin(kind, [kof[k] for k in ks if k in kof])

        sets = {"rules not shared": [k for k in rules if C[k]["class"] != "shared"], "rules shared": [k for k in rules if C[k]["class"] == "shared"],
                "easy kinds and language rules": ["static", "haw"] + [k for k in rules if C[k]["class"] == "language"], "whole stream": list(kof)}
        if sn == "BLIND3":
            sets["four losers"] = LOSERS
            for k in LOSERS:
                sets[k] = [k]
        S = {}
        print(f"\n== {sn}, last quarter: positions | both, lost (FULL right, INV wrong), won (FULL wrong, INV right), neither | net")
        for nm, ks in sets.items():
            seqs = many(ks) & last; a, b = okF[seqs], okI[seqs]; d = {"sequences": int(seqs.sum()), "scored_positions": int(a.size), "routes": {}}
            for r in ROUTES + ("all",):
                m = (route[seqs] == r) if r != "all" else np.ones(a.shape, bool)
                c = {"positions": int(m.sum()), "both": int((a & b & m).sum()), "lost": int((a & ~b & m).sum()), "won": int((~a & b & m).sum()), "neither": int((~a & ~b & m).sum())}
                c["net"] = c["won"] - c["lost"]; d["routes"][r] = c
                if r != "all" and f"{nm}/last" in P1[sn]["groups"] and P1[sn]["groups"][f"{nm}/last"].get("routes"):
                    q = P1[sn]["groups"][f"{nm}/last"]["routes"][r]
                    out["largest_difference_from_posthoc1"] = max(out["largest_difference_from_posthoc1"], abs(q["positions"] - c["positions"]), abs(q["FULL_right"] - c["both"] - c["lost"]),
                                                                  abs(q["INV_right"] - c["both"] - c["won"]), abs(q["net"] - c["net"]))
                print(f"   {nm:<32}{r:<9}{c['positions']:>6} | {c['both']:>5} {c['lost']:>5} {c['won']:>5} {c['neither']:>6} | {c['net']:>+5d}")
            S[nm] = d
        out["streams"][sn] = S
    print(f"\nlargest difference from post-hoc 1 over the groups both report: {out['largest_difference_from_posthoc1']}")
    t = A["BLIND3"]["tools"]; new = sorted(k for k in C if f"kind/{k}/last" in t["INV"] and k[0] == "m" and k[1] in "123456"); out["origin"] = {}
    print("\n== BLIND3, registered gain (INV minus FULL, last quarter) of every new rule, by origin")
    for nm, sel in (("authors 1 to 4", "1234"), ("authors 5 and 6", "56")):
        gs = {k: t["INV"][f"kind/{k}/last"][0] - t["FULL"][f"kind/{k}/last"][0] for k in new if k[1] in sel}
        out["origin"][nm] = {"gains": gs, "above_0": sum(v > 0 for v in gs.values()), "at_least_0.05": sum(v >= 0.05 for v in gs.values()), "at_least_0.15": sum(v >= 0.15 for v in gs.values())}
        print(f"   {nm}: {len(gs)} rules; gain above 0: {out['origin'][nm]['above_0']}; at least 0.05: {out['origin'][nm]['at_least_0.05']}; at least 0.15: {out['origin'][nm]['at_least_0.15']}")
        for k, v in sorted(gs.items(), key=lambda kv: -kv[1]):
            print(f"      {k:<28}{v:+.3f}  class {C[k]['class']}{', tabular' if C[k]['tabular'] else ''}")
    json.dump(out, open(outp, "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:5])

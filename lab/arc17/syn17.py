"""ARC-17, the synthetic world: the ARC-16 learner and the ARC-17 tool on a fleet drawn by the frozen ARC-16 generator
with seeds it has not been run on, as one batch.

  python3 -s -B syn17.py <stream> <mode> <n> <out.json> <seed> <seed> <seed>

Arms: BASE (no term), OLD (the ARC-16 learner: curves, both additions off), TOOL (curves and families, both additions
on), NULL (TOOL with every candidate's rows shuffled within each system). A hit is a prediction within 0.25 of the clean
value; the figures are for test points outside each system's window (and inside it)."""
import json
import os
import sys
import time

sys.dont_write_bytecode = True
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__)); LAB = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(LAB, "arc16")); sys.path.insert(0, os.path.join(LAB, "arc15")); sys.path.insert(0, HERE)
import build16 as G  # noqa: E402
import fleet17 as FL  # noqa: E402

ARMS = {"BASE": (False, None, False), "OLD": (False, ("curve",), False), "TOOL": (True, ("curve", "family"), False), "NULL": (True, ("curve", "family"), True)}


def main(sname, mode, n, out, seeds):
    fams, _, ss = G.state(os.path.join(LAB, "arc16", "blind") if sname.startswith("BLIND") else None, seeds); stream = [s for s in ss if s[0] == sname][0]; nm, kinds, sig, seed = stream; st = G.make(stream, mode, n)
    M = st["yin"].shape[1]; Xte = np.concatenate([st["Xin"], st["Xout"]], 1); clean = np.concatenate([st["yin"], st["yout"]], 1); kind = st["kind"]; names = st["names"]
    laws = {kj: [st["feats"][i][2] for i in range(n) if kind[i] == kj][0] for kj in range(3, len(names)) if (kind == kj).any()}
    rec = {"stream": sname, "mode": mode, "n": n, "seeds": seeds, "noise": sig, "kinds": names[3:], "kind": kind.tolist(), "arms": {}}
    for arm, (on, shapes, null) in ARMS.items():
        FL.USAGE = FL.MEANSTART = on; t0 = time.time(); fl = FL.Fleet(st["Xtr"], st["ytr"], sig, Xte, seed=G.tool_seed(seed), null=null)  # the tool's own generator, not the stream's
        if shapes:
            fl.grow(shapes)
        mu, _ = fl.predict(); hit = np.abs(mu - clean) <= 0.25
        terms = [{"name": t["name"], "kind": t["kind"], "evidence": round(float(t["ev"]), 1), "share": round(float(fl.cls[2 + j] / fl.cls.sum()), 3),
                  "agreement": {names[kj]: round(float(FL.agreement(fl.sp, t["fn"], raw)), 3) for kj, raw in laws.items()}} for j, t in enumerate(fl.terms)]
        rec["arms"][arm] = {"outside": float(hit[:, M:].mean()), "inside": float(hit[:, :M].mean()), "per_system_outside": np.round(hit[:, M:].mean(1), 4).tolist(), "terms": terms, "sec": round(time.time() - t0, 1)}
        print(f"{sname} {mode} {arm}: outside {hit[:, M:].mean():.3f} inside {hit[:, :M].mean():.3f}, {time.time() - t0:.0f} s, terms: " + ("; ".join(t["name"] for t in terms) or "none"), flush=True)
    json.dump(rec, open(out, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], [int(v) for v in sys.argv[5:8]])

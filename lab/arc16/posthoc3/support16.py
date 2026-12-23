"""ARC-16 post-hoc 3: one intervention on the naming rule, proposed by the outside reviewer.

  python3 -s -B support16.py run <scratch dir>                       the changed tool, NAME arm, on the streams and modes below
  python3 -s -B support16.py score <scratch dir> <registered test16.npz>   compare with the registered run

Not registered. The frozen tool16.py is not edited. Its text is read, ONE line is replaced in memory (asserted to occur
exactly once), and the result is loaded in its place before the frozen build16.py is imported. Everything else, the
streams, the seeds and the scoring are the registered ones.

  registered:  take_formula = nm is not None and nm["ev"] >= self.T and nm["ev"] >= cfj - self.T
  here:        take_formula = nm is not None and cfj >= self.T and nm["ev"] >= self.T and nm["ev"] >= cfj - self.T

cfj is the curve's own cross-fitted evidence at that search. The change: a curve the fleet does not support at the
threshold is not given a name. In the registered run 8 of the 120 names taken by NAME were taken with cfj under the
threshold, in the five streams and modes of CHANGED. In the two of CONTROL none was, so there the changed tool must
reproduce the registered predictions exactly."""
import hashlib
import json
import multiprocessing as mp
import os
import sys
import types

sys.dont_write_bytecode = True
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(HERE)
OLD = 'take_formula = nm is not None and nm["ev"] >= self.T and nm["ev"] >= cfj - self.T'
NEW = 'take_formula = nm is not None and cfj >= self.T and nm["ev"] >= self.T and nm["ev"] >= cfj - self.T'
CHANGED = [("COVERlo", "spread"), ("BLINDc", "spread"), ("COVER", "shared"), ("BEYOND", "spread"), ("BLINDa", "spread")]
CONTROL = [("SINGLE", "shared"), ("BLINDe", "spread")]
N, SEEDS, BLIND, TOL, M = 600, [1651, 1660, 1680], os.path.join(A, "blind"), 0.25, 10


def load():
    src = open(os.path.join(A, "tool16.py")).read(); assert src.count(OLD) == 1
    mod = types.ModuleType("tool16"); mod.__file__ = os.path.join(A, "tool16.py"); sys.modules["tool16"] = mod; exec(compile(src.replace(OLD, NEW), mod.__file__, "exec"), mod.__dict__)
    sys.path.insert(0, A)
    import build16 as G
    assert G.L is mod
    return G


def run(scratch):
    G = load(); os.makedirs(scratch, exist_ok=True); tasks = [(N, scratch, BLIND, SEEDS, s, m, "NAME") for s, m in CHANGED + CONTROL]
    with mp.get_context("fork").Pool(int(os.environ.get("ARC16_WORKERS", "4"))) as pool:
        for p in pool.imap_unordered(G.part, tasks, chunksize=1):
            print("done", os.path.basename(p), flush=True)


def iv(d, rng):
    m = d[rng.integers(0, len(d), (2000, len(d)))].mean(1)
    return f"{d.mean():+.3f} [{np.quantile(m, 0.025):+.3f}, {np.quantile(m, 0.975):+.3f}]"


def score(scratch, reg):
    want = open(os.path.join(A, "results", "test16.sha256")).read().split()[0]; got = hashlib.sha256(open(reg, "rb").read()).hexdigest()
    assert got == want, "not the registered run's output"; Z = np.load(reg); meta = json.loads(str(Z["meta"])); half = np.arange(N) >= N // 2; res = []
    print("the registered output's hash matches results/test16.sha256\n")
    print("names: curve, the curve's own cross-fitted evidence, formula, its evidence, agreement, taken or not. Differences: hit rate outside the window, second half,")
    print("with intervals by resampling systems (2,000 draws, 2.5% to 97.5%)")
    for s, m in CHANGED + CONTROL:
        key = f"{s}_{m}_"; P = np.load(os.path.join(scratch, "parts", f"{s}_{m}_NAME.npz")); kind = Z[key + "ORC/kind"]; clean = Z[key + "ORC/clean"]; st = [x for x in meta["streams"] if x["name"] == s][0]
        mu = {"new": P["mu"], "NAME": Z[key + "NAME/mu"], "LEARN": Z[key + "LEARN/mu"], "BASE": Z[key + "BASE/mu"]}; hit = {a: (np.abs(v - clean) <= TOL).astype(float) for a, v in mu.items()}
        same = float(np.abs(mu["new"].astype(np.float32) - mu["NAME"]).max()); rng = np.random.default_rng([st["seed"], meta["modes"].index(m), 77])
        out = lambda a, sel: hit[a][sel][:, M:].mean(1); ins = lambda a, sel: hit[a][sel][:, :M].mean(1)  # noqa: E731
        print(f"\n== {s} {m}  ({'changed' if (s, m) in CHANGED else 'control'}): largest difference of any prediction from the registered NAME arm {same:.3g}")
        ll = json.loads(str(P["llog"])); lr = json.loads(str(Z[key + "NAME/llog"]))
        for tag, log in (("registered", lr), ("changed", ll)):
            nm = [x for r in log for x in [dict(y, at=r["at"]) for y in r["named"]]]; tk = [x for x in nm if x["taken"]]
            print(f"   {tag:<11} names taken {len(tk)}, of them with the curve under the threshold {sum(x['crossfitted'] < 14.7 for x in tk)}; curves adopted " + ", ".join(f"{r['at']}: {a[0]}" for r in log for a in r["adopted"]) + " | dropped " + (", ".join(f"{r['at']}: {d[0]}" for r in log for d in r["dropped"]) or "none"))
            if (s, m) in CHANGED:
                for x in nm:
                    if x["crossfitted"] < 14.7 or tag == "changed":
                        print(f"      at {x['at']}: {x['curve']:<14} {x['crossfitted']:>6.1f}  {x['formula']:<26} {x['formula evidence']:>6.1f}  {x['agreement']:.3f}  {'taken' if x['taken'] else 'not taken'}")
        print("   terms held at the end: registered " + str(json.loads(str(Z[key + "NAME/terms"])) and [t["name"] for t in json.loads(str(Z[key + "NAME/terms"]))]) + " | changed " + str([t["name"] for t in json.loads(str(P["terms"]))]))
        groups = [(nm_, (kind == i) & half) for i, nm_ in enumerate(st["kinds"]) if st["cls"][i] != "language"] + [("language", np.isin(kind, [i for i, c in enumerate(st["cls"]) if c == "language"]) & half), ("all", half)]
        for g, sel in groups:
            if sel.sum():
                print(f"   {g:<28}{int(sel.sum()):>4}  outside BASE {out('BASE', sel).mean():.3f} LEARN {out('LEARN', sel).mean():.3f} NAME {out('NAME', sel).mean():.3f} changed {out('new', sel).mean():.3f} | changed - NAME {iv(out('new', sel) - out('NAME', sel), rng)} | changed - LEARN {iv(out('new', sel) - out('LEARN', sel), rng)} | inside: changed - LEARN {iv(ins('new', sel) - ins('LEARN', sel), rng)}")
                res.append((s, m, g, int(sel.sum()), float((out("new", sel) - out("NAME", sel)).mean()), float((out("new", sel) - out("LEARN", sel)).mean()), same))
    R = {(s, m, g): (dn, dl, same) for s, m, g, n, dn, dl, same in res}; al = lambda s, m: R[(s, m, "all")]  # noqa: E731
    print("\nthe expectations of EXPECT.md"); ok = []

    def line(name, hold, text):
        ok.append(hold); print(f"{name:<4}{'HOLDS' if hold else 'FAILS'}  {text}")

    line("S0", all(al(s, m)[2] == 0 for s, m in CONTROL), "controls reproduce the registered NAME predictions exactly: largest differences " + ", ".join(f"{s} {m} {al(s, m)[2]:.3g}" for s, m in CONTROL))
    line("S1", al("COVERlo", "spread")[1] >= -0.05, f"COVERlo spread, every system: changed - LEARN {al('COVERlo', 'spread')[1]:+.3f} (at least -0.05; registered NAME - LEARN -0.191)")
    line("S2", al("COVERlo", "spread")[0] >= 0.10, f"COVERlo spread, every system: changed - registered NAME {al('COVERlo', 'spread')[0]:+.3f} (at least +0.10)")
    three = [R[("COVERlo", "spread", g)][0] for g in ("exp_ratio", "sin_diff", "hill4_ratio")]
    line("S3", sum(v >= 0.20 for v in three) >= 2, f"COVERlo spread, the three cells that lost most (exp_ratio, sin_diff, hill4_ratio): changed - registered NAME at least +0.20 in two of three: {[round(v, 3) for v in three]}")
    line("S4", al("BLINDc", "spread")[1] >= -0.01, f"BLINDc spread, every system: changed - LEARN {al('BLINDc', 'spread')[1]:+.3f} (at least -0.01; registered NAME - LEARN -0.023)")
    rest = [("COVER", "shared"), ("BEYOND", "spread"), ("BLINDa", "spread")]
    line("S5", all(abs(al(s, m)[0]) <= 0.02 for s, m in rest), "the other three, every system: changed within 0.02 of the registered NAME: " + ", ".join(f"{s} {m} {al(s, m)[0]:+.3f}" for s, m in rest))
    line("S6", all(al(s, m)[0] >= -0.03 for s, m in CHANGED), "no changed stream and mode falls by more than 0.03, every system: " + ", ".join(f"{s} {m} {al(s, m)[0]:+.3f}" for s, m in CHANGED))
    print(f"\n{sum(ok)} of {len(ok)} expectations hold")


if __name__ == "__main__":
    run(sys.argv[2]) if sys.argv[1] == "run" else score(sys.argv[2], sys.argv[3])

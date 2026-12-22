"""ARC-13 checks. python3 -s check13.py <predictions.npz> <N> <scratch> <arc12 blind.py> <new blind folder or -> <the eight seeds>

The streams are generated again from the seeds, so the checks run on tokens and not only on stored outputs.
 1. the regenerated streams are the stored ones
 2. with learning off, every variant of the tool is ARC-12's ladder
 3. the stored ladder is ARC-12's ladder
 4. running the full tool again over BLIND reproduces the stored predictions (so a sequence's output depends
    on nothing after it)
 5. inside a sequence, output at or before a cut does not depend on later tokens (full tool, late in BLIND,
    where tables are consulted)
 6. the full tool equals the tool without tables until a table is first consulted
 7. stored predictions are probability vectors
 8. a complete table with no leak reproduces the exact filter of its law
 9. no consulted table is a law the language already holds"""
import copy
import json
import sys

import numpy as np

import build13 as B
import tool13 as T13
from tool13 import T

M = 7
out = []


def say(ok, text):
    out.append(bool(ok)); print(("ok   " if ok else "FAIL ") + text, flush=True)


if __name__ == "__main__":
    Z = np.load(sys.argv[1]); N = int(sys.argv[2]); BL, F2 = sys.argv[4], sys.argv[5]; seeds = [int(v) for v in sys.argv[6:14]]
    blind, _, tabs1 = B.load_blind(BL, None, 20, "b", [])
    blind2, _, _ = B.load_blind(BL, F2, 40, "n", tabs1) if F2 != "-" else ([], [], [])
    T.NAMES[99] = "fresh_law"
    raw = B.make_streams(N, seeds, blind, blind2)
    say(all((Z[f"{sn}/xs"] == v[1]).all() and (Z[f"{sn}/kind"] == v[2]["kind"]).all() for sn, v in raw.items()), f"1. the regenerated streams are the stored ones ({len(raw)} streams; lengths {sorted(set(len(v[1]) for v in raw.values()))})")
    worst = 0.0; same = True
    for sn in ("BROAD1", "BLIND"):
        u, po = raw[sn][2]["u"][:150], raw[sn][2]["prev_o"][:150]; ref = T.ladder(u, po)
        for kw in ({"abstract": False}, {}, {"tabulate": True}):
            a = T13.stream(T13.Ladder13(learn=False, **kw), u, po); worst = max(worst, abs(a[0] - ref[0]).max()); same &= bool((a[1] == ref[1]).all() and (a[2] == ref[2]).all())
    say(worst < 1e-12 and same, f"2. with learning off, every variant is ARC-12's ladder (largest difference {worst:.1e}; rung and spent identical: {same})")
    worst = max(abs(T.ladder(raw[sn][2]["u"][:300], raw[sn][2]["prev_o"][:300])[0] - Z[f"{sn}/p_LADDER"][:300]).max() for sn in raw)
    say(worst < 1e-6, f"3. the stored ladder is ARC-12's ladder (largest difference {worst:.1e}, first 300 sequences of each stream)")
    # one pass of the full tool and of the tool without tables over BLIND
    u, po = raw["BLIND"][2]["u"], raw["BLIND"][2]["prev_o"]; tool = T13.Ladder13(tabulate=True); plain = T13.Ladder13()
    rng = np.random.default_rng(13); late = set(int(i) for i in rng.choice(np.arange(3 * N // 4, N), size=min(60, N // 4), replace=False))
    w4 = 0.0; w5 = 0.0; n5 = 0; n5t = 0; first = None; w6 = 0.0; sure = True
    for i in range(N):
        if i in late:
            ct = int(rng.integers(2, 22)); uu, pp = u[i].copy(), po[i].copy(); uu[ct + 1:] = rng.integers(0, M, 23 - ct); pp[ct + 1:] = rng.integers(0, M + 1, 23 - ct)
            ra = copy.deepcopy(tool).run(u[i], po[i]); rb = copy.deepcopy(tool).run(uu, pp); n5 += 1; n5t += int(ra[5][:ct + 1].any())
            w5 = max(w5, abs(ra[0][:ct + 1] - rb[0][:ct + 1]).max()); sure &= all((ra[j][:ct + 1] == rb[j][:ct + 1]).all() for j in (1, 2, 3, 5))
        if first is None and len(tool.ex_ids):
            first = i
        r = tool.run(u[i], po[i]); w4 = max(w4, abs(r[0] - Z["BLIND/p_FULL"][i]).max())
        if first is None:
            w6 = max(w6, abs(r[0] - plain.run(u[i], po[i])[0]).max())
    say(w4 < 1e-6, f"4. the full tool run again reproduces the stored predictions (largest difference {w4:.1e}, all of BLIND)")
    say(w5 == 0.0 and sure and n5t > 0, f"5. output at or before a cut ignores later tokens (largest change {w5:.1e}; {n5} late sequences of BLIND, tables in charge in {n5t})")
    u2, po2 = raw["INSIDE"][2]["u"][:300], raw["INSIDE"][2]["prev_o"][:300]
    w6b = abs(T13.stream(T13.Ladder13(tabulate=True), u2, po2)[0] - T13.stream(T13.Ladder13(), u2, po2)[0]).max()
    say(w6 == 0.0 and w6b == 0.0 and first is not None, f"6. the full tool equals the tool without tables until a table is first consulted (BLIND: sequence {first}, largest difference before it {w6:.1e}; INSIDE, no table: {w6b:.1e})")
    bad = 0.0
    for key in Z.files:
        if "/p_" in key:
            v = Z[key]; bad = max(bad, float(abs(v.sum(-1) - 1).max()), float(-v.min()))
    say(bad < 1e-4, f"7. stored predictions are probability vectors (largest departure {bad:.1e})")
    # 8: a complete table, no leak, against direct enumeration over the seven starting states
    fn = lambda x, v: (3 * x * x + ((x + v) // 2) + 1) % M; tab = np.array([[fn(x, v) for v in range(M)] for x in range(M)])
    t8 = T13.Ladder13(tabulate=True, t_leak=0.0); t8.ex_ids = [0]; t8.ex_w = np.ones(1); P = np.zeros((1, M, M, M))
    for x in range(M):
        for v in range(M):
            P[0, v, x, tab[x, v]] = 1.0
    t8.ex_P = P; rng = np.random.default_rng(8); w8 = 0.0
    for _ in range(200):
        uu = rng.integers(0, M, 24); x = int(rng.integers(0, M)); xs = []
        for t in range(24):
            x = fn(x, uu[t]); xs.append(x)
        ob = rng.random(24) < 0.35; pp = np.full(24, M); pp[1:] = np.where(ob[:-1], np.array(xs)[:-1], M)
        pe, le = t8._experts_run(uu, pp); alive = np.ones(M, bool); cur = np.arange(M)
        for t in range(24):
            if pp[t] < M:
                alive &= cur == pp[t]
            cur = tab[cur, uu[t]]; h = np.bincount(cur[alive], minlength=M) / alive.sum(); w8 = max(w8, abs(h - pe[0, t]).max())
    say(w8 < 1e-12, f"8. a complete table with no leak reproduces the exact filter of its law (largest difference {w8:.1e}, 200 sequences)")
    near = [float((tool.FO[:, k] != mj[k][None]).mean(1).min()) for mj in (tool.TB.maj[np.where(tool.TB.ids[:tool.TB.n] == i)[0][0]] for i in tool.ex_ids) for k in [mj >= 0]]
    say(len(near) > 0 and min(near) > tool.t_near, f"9. no consulted table is a law the language holds ({len(near)} tables at the end of BLIND; nearest language law differs on {min(near) if near else float('nan'):.2f} of known cells)")
    print(f"\n{sum(out)} of {len(out)} checks passed")
    sys.exit(0 if all(out) else 1)

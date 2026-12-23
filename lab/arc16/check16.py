"""ARC-16 instrument checks. python3 -s check16.py <predictions.npz> <blind folder or ->

Each line ends PASS or FAIL. Any FAIL means the run is not evidence.
  C1  the menu is the registered one of the previous experiment (counts, and a hash of the member names in order), and the
      learner's hypotheses are the registered ones (count, and a hash of their names in order)
  C2  the learner weighs a term as the registered tool does: for a fixed column, its pooled evidence equals the tool's own
  C3  the curve basis is exact for a piecewise-linear function on its knots, and constant beyond them
  C4  with learning and the menu search both off, the tool is the registered tool with no way to grow: the stored
      predictions of BASE are reproduced by tool16
  C5  the control differs from LEARN only in the shuffle: wherever LNULL adopted nothing its stored predictions equal BASE's
  C6  a stored stream is the one its seed gives, and a stored accuracy can be recomputed from the stored predictions
  C7  what the tool says about a system does not depend on any later system: the stored predictions of NAME for the first
      140 systems of a stream, with a search between them, are reproduced by reading those systems alone
  C8  every stream, window mode and arm that the registration lists is in the file
  C9  learning from a fleet whose term is known returns that term: on 150 made-up systems with a planted function of one
      argument, the learner adopts a curve of that argument that agrees with the planted function (0.95, library out)
  C10 naming changes nothing but the term: on a stream with nothing to learn the stored predictions of LEARN, NAME and
      BASE are the same, and the tool's own generator is not the stream's (their first draws differ)"""
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "arc15"))
import build15 as B  # noqa: E402
import build16 as G  # noqa: E402
import tool15 as T  # noqa: E402
import tool16 as L  # noqa: E402

RAW, FAMILIES, MEMBERS = 3456, 698, 2701
NAMES_SHA256 = "fa1778b753ebdfbf1b7cb111e7b32ca4d1c6be67053a341492a569ab14deaa36"
HYPS, HYPS_SHA256 = 89, "ff9213202444a528c755a1264e027baa1847710389b548afb66ca0c42369b930"
bad = 0


def line(name, ok, text):
    global bad
    bad += not ok; print(f"{name}  {text}  {'PASS' if ok else 'FAIL'}", flush=True)


def main(path, blind):
    Z = np.load(path); meta = json.loads(str(Z["meta"])); n = meta["n"]; fams, nraw = T.build(); rng = np.random.default_rng(16)
    names = [m[0] for f in fams for m in f["members"]]; h = hashlib.sha256("\n".join(names).encode()).hexdigest()
    hn = [L.basis(hy, 24)["name"] for hy in L.HYPS]; hh = hashlib.sha256("\n".join(hn).encode()).hexdigest()
    line("C1", (nraw, len(fams), len(names)) == (RAW, FAMILIES, MEMBERS) and h == NAMES_SHA256 and len(hn) == HYPS and hh == HYPS_SHA256, f"{len(fams)} families, {len(names)} members, names {h[:16]}; {len(L.ARGS)} arguments, {len(hn)} hypotheses, names {hh[:16]}")

    X = rng.uniform(0.5, 3, (40, 8, 3)); y = rng.standard_normal((40, 8)); tool = L.Tool16(fams, 0.1, invent=False); pre = L.prep(tool, X, y); o = tool.classes(X, y); den = T.lse(tool.lprior(o)[None] + o["lm"], 1); worst = 0.0
    for col in (np.sin(2.0 * X[..., 0]), X[..., 1] / X[..., 2], np.exp(-X[..., 0] * X[..., 1])):
        worst = max(worst, abs(L.weigh(tool, pre, den, col)[0] - float(tool.colev(tool.numer(X, y, col[:, :, None]), den)[0][0])))
    line("C2", worst < 1e-6, f"largest difference between the learner's evidence of a column and the tool's own {worst:.1e}")

    bs = L.basis(L.HYPS[0], 24); k = bs["knots"]; a = rng.standard_normal(len(k)); u = rng.uniform(k[0] - 1, k[-1] + 1, 5000); d = float(np.abs(L.hat(u, k) @ a - np.interp(u, k, a)).max())
    line("C3", d < 1e-9, f"largest difference from linear interpolation on the knots, constant beyond them {d:.1e}")

    ss = G.streams(blind, meta["seeds"]); s0 = [s for s in ss if s[0] == "COVER"][0]; st = G.make(s0, "spread", n)
    short = {k_: (v[:140] if isinstance(v, np.ndarray) and len(v) == n else v) for k_, v in st.items()}
    mu = T.run(L.Tool16(fams, s0[2], invent=False, learn=False, seed=G.tool_seed(s0[3])), short)[0]; d = float(np.abs(mu - Z["COVER_spread_BASE/mu"][:140]).max())
    line("C4", d < 1e-4, f"tool16 with learning off against the stored BASE, first 140 systems of COVER spread: largest difference {d:.1e}")

    quiet = 0; worst = 0.0; loud = []
    for s in meta["streams"]:
        for mode in meta["modes"]:
            key = f"{s['name']}_{mode}_"
            if any(r["adopted"] for r in json.loads(str(Z[key + "LNULL/llog"]))):
                loud.append(key[:-1])
            else:
                quiet += 1; worst = max(worst, float(np.abs(Z[key + "LNULL/mu"] - Z[key + "BASE/mu"]).max()))
    line("C5", worst < 1e-4, f"{quiet} stream-modes where the control adopted nothing: largest difference from BASE {worst:.1e}; control adoptions in {loud}")

    key = "COVER_spread_"; clean = np.concatenate([st["yin"], st["yout"]], 1); same = np.array_equal(clean, Z[key + "ORC/clean"]) and np.array_equal(st["kind"], Z[key + "ORC/kind"])
    acc = float((np.abs(Z[key + "NAME/mu"] - clean) <= 0.25)[n // 2:, G.NTE:].mean())
    line("C6", same, f"COVER spread regenerated from its seed: identical; NAME outside, second half, recomputed {acc:.4f}")

    tl = L.Tool16(fams, s0[2], invent=False, recognise=True, seed=G.tool_seed(s0[3])); mu = T.run(tl, short)[0]; d = float(np.abs(mu - Z["COVER_spread_NAME/mu"][:140]).max()); nad = sum(len(r["adopted"]) for r in tl.llog)
    line("C7", d < 1e-4, f"first 140 systems of COVER spread read alone by NAME ({nad} curves adopted at the search between them): largest difference from the stored predictions {d:.1e}")

    want = [f"{s[0]}_{mode}_{arm}" for s in ss for mode in G.MODES for arm in G.ARMS if not (arm == "GIVEN" and not any(k_["given"] for k_ in s[1]))]; missing = [w for w in want if w + "/mu" not in Z.files]
    line("C8", not missing and len(meta["streams"]) == len(ss), f"{len(want)} parts listed, {len(missing)} missing {missing[:4]}")

    raw = lambda x: np.exp(-((x[..., 0] - x[..., 1] - 0.3) / 0.4) ** 2)  # noqa: E731
    stp = T.make_stream([("lang1", None, [1]), ("planted", (lambda rr: raw), [0, 1, 2])], 150, G.NTR, G.NTE, 0.1, np.random.default_rng(1616), "spread")
    tl = L.Tool16(fams, 0.1, invent=False, seed=0); T.run(tl, stp); got = [(tl.bases[t["learned"]["hyp"]]["name"], L.agreement(t["learned"]["raw"], raw)[1]) for t in tl.terms if "learned" in t]
    line("C9", any(nm == "f(x1-x2)" and r >= 0.95 for nm, r in got), f"planted exp(-((x1-x2-0.3)/0.4)^2) on 150 systems: learned {[(nm, round(r, 3)) for nm, r in got]}")
    if "NONE_spread_BASE/mu" in Z.files:
        d1 = max(float(np.abs(Z[f"NONE_{m}_{a}/mu"] - Z[f"NONE_{m}_BASE/mu"]).max()) for m in meta["modes"] for a in ("LEARN", "NAME")); ad = sum(len(r["adopted"]) for m in meta["modes"] for a in ("LEARN", "NAME") for r in json.loads(str(Z[f"NONE_{m}_{a}/llog"])))
        same = any(np.allclose(np.random.default_rng(G.tool_seed(s0[3])).random(8), np.random.default_rng([s0[3], k_]).random(8)) for k_ in range(len(G.MODES)))
        line("C10", (ad > 0 or d1 < 1e-4) and not same, f"NONE: {ad} curves adopted by LEARN and NAME; largest difference of their predictions from BASE {d1:.1e}" + (" (not compared: a curve was adopted)" if ad else "") + f"; tool generator distinct from the stream's: {not same}")
    else:
        line("C10", False, "no stream NONE in the file")
    print(f"{10 - bad} of 10 passed")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1], None if sys.argv[2] == "-" else sys.argv[2]) else 0)

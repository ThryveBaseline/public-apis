"""ARC-14 instrument checks. python3 -s check14.py <predictions.npz or -> <N> <seed BROAD> <arc12 blind.py>

Each line ends PASS or FAIL. Any FAIL means the run is not evidence.
  C1  the candidate set is the registered one (count and hash of its tables)
  C2  with no candidates the tool is ARC-13's, bit for bit
  C3  the evidence code agrees with the generator: the true law of every planted sequence survives
  C4  the search does not depend on the number of worker processes, and repeats exactly
  C5  after a term is adopted, laws with it are in charge on planted sequences, under their own rung code
  C6  the rule classes of four known rules are as expected
  C7  the stored BROAD stream is the one its seed gives, and a stored accuracy can be recomputed
  C8  what the tool says about a sequence does not depend on any later sequence
  C9  the evidence compares probabilities: over every possible value of three later revealed states, a term's
      laws and the nearly-affine description each sum to one"""
import hashlib
import json
import sys

import numpy as np

import build14 as B14
from build14 import B13, T, T13, M, enum14, reach14, reach12, tool14
import evid14

CANDIDATES = 18765
TABLES_SHA256 = "3dcecdf26bbc69800562e4190fc8138307ca7867b3243b46ef8f669741fb7595"
bad = 0


def line(name, ok, text):
    global bad
    bad += not ok; print(f"{name}  {text}  {'PASS' if ok else 'FAIL'}", flush=True)


H, txt, size, _ = enum14.build(); sha = hashlib.sha256(H.tobytes()).hexdigest()
line("C1", len(H) == CANDIDATES and sha == TABLES_SHA256, f"{len(H)} candidates, tables {sha[:16]}")

tok, xs, info, _ = B13.gen(150, B13.BROAD, 31, oracle=False); u, po = info["u"], info["prev_o"]
a = T13.stream(T13.Ladder13(tabulate=True), u, po); b = T13.stream(tool14.Ladder14(), u, po)
line("C2", all((x == y).all() for x, y in zip(a, b)), "150 sequences of the fifteen kinds, every output array compared")

rng = np.random.default_rng(32); j = int(rng.integers(0, len(H))); h3 = H[j].reshape(M, M, M).astype(np.int64)
tokp, xsp, ip = B14.planted(300, 24, 0.35, rng, h3); D = evid14.prep(ip["u"], ip["prev_o"], drop_affine=False); ns, _ = evid14.survivors(h3, D)
line("C3", bool((ns >= 1).all()) and len(ns) > 50, f"candidate {txt[j]}: {len(ns)} sequences with three states in a row, least number of surviving laws {int(ns.min())}")

u9 = np.repeat(rng.integers(0, M, (1, 24)), M ** 3, 0); po9 = np.full((M ** 3, 24), M); po9[:, 2:5] = rng.integers(0, M, 3)
o9 = np.array([(a, b, c) for a in range(M) for b in range(M) for c in range(M)]); po9[:, 8], po9[:, 9], po9[:, 15] = o9[:, 0], o9[:, 1], o9[:, 2]
D9 = evid14.prep(u9, po9, drop_affine=False); ns9, _ = evid14.survivors(h3, D9); sa, sh = float(evid14.nearly_affine(D9).sum()), float(ns9.sum()) / len(evid14.COMBO)
line("C9", len(D9["idx"]) == M ** 3 and abs(sa - 1) < 1e-9 and abs(sh - 1) < 1e-9 and bool((D9["Q"] >= float(M) ** -3 - 1e-15).all()),
     f"343 outcomes of three later revealed states: nearly-affine description sums to {sa:.9f}, the laws of {txt[j]} to {sh:.9f}")

easy = B13.gen(350, (0, 1), 33, oracle=False); order = np.random.default_rng(34).permutation(650)
up = np.concatenate([easy[2]["u"], ip["u"]])[order]; pp = np.concatenate([easy[2]["prev_o"], ip["prev_o"]])[order]; planted = np.concatenate([np.zeros(350, bool), np.ones(300, bool)])[order]
runs = []
for w in (1, 3, 3):
    tool = tool14.Ladder14(cands=(H, txt, size), workers=w); r = B14.run(tool, up, pp); runs.append((r, json.dumps(tool.journal), list(tool.new)))
    for name in tool.new:
        T.TERMS.pop(name, None)
same = all((runs[0][0][k] == runs[i][0][k]).all() for i in (1, 2) for k in runs[0][0] if k != "steps") and runs[0][2] == runs[1][2] == runs[2][2]
line("C4", same, f"650 sequences, 300 of them planted with {txt[j]}: one worker, three workers, three again; adopted {[t[2:] for t in runs[0][2]]}")
r = runs[0][0]; late = planted & (r["nterms"] > 0); share = float((r["rung"][late][:, -1] == 5).mean()) if late.any() else 0.0
line("C5", ("t:" + str(txt[j])) in runs[0][2] and share >= 0.5, f"planted sequences read after the adoption: {int(late.sum())}; share ending under an invented law {share:.2f}")

tool = tool14.Ladder14(cands=(H, txt, size), workers=3); cut = B14.run(tool, up[:400], pp[:400])
for name in tool.new:
    T.TERMS.pop(name, None)
line("C8", all((cut[k] == r[k][:400]).all() for k in cut if k != "steps") and int(r["nterms"][399]) > 0, f"the first 400 of those sequences read alone and as part of the 650; terms held by then {int(r['nterms'][399])}")

blind, _, tabs1 = B13.load_blind(sys.argv[4], None, 20, "b", [])
rules = {T.NAMES[k]: fn for k, (nm, fn) in sorted(T.RULES.items())}; cl = reach14.classify(rules, reach12.law_tables(), H, reach12.rung_of)
want = {"cube": ("shared", "(x**3)"), "ysq": ("shared", "(y*y)"), "b22_square_drive": ("shared", "((u+x)**2)"), "b24_median_drift": ("beyond", None), "sqr": ("language", None)}
got = {k: (cl[k]["class"], str(txt[cl[k]["dirs"][0]]) if cl[k]["dirs"] else None) for k in want}
line("C6", got == want, f"{got}")

if sys.argv[1] != "-":
    Z = np.load(sys.argv[1]); N = int(sys.argv[2]); tok, xs, info, orc = B13.gen(N, B13.BROAD, int(sys.argv[3]))
    meta = json.loads(str(Z["meta"]))
    ok = (Z["BROAD/xs"] == xs).all() and (Z["BROAD/kind"] == info["kind"]).all() and meta["options"] == {} and meta["candidates"] == CANDIDATES
    acc = float((Z["BROAD/p_FULL"].argmax(-1) == xs)[:, 3:].mean())
    line("C7", bool(ok), f"BROAD regenerated from its seed; the tool ran with its default options; FULL's accuracy recomputed from the stored predictions {acc:.4f}")
print("CHECK-FAIL" if bad else "all checks passed")
sys.exit(1 if bad else 0)

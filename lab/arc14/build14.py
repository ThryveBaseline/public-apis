"""ARC-14 predictions. No training: LX0 (ARC-08) and P64 (ARC-04) are reused, seeds 0-2.

python3 -s build14.py <N> <scratch> <out.npz> <arc12 blind.py> <ARC-13 blind folder> <new blind folder or -> <seed BROAD> <INSIDE> <ONCE> <BLIND> <BLIND2> <BLIND3> <PLANT>

Streams of 24-position sequences, read in order:
  BROAD   N sequences of fifteen kinds; two of them need a term the library lacks
  INSIDE  N sequences of three kinds inside the grammar: nothing to invent
  ONCE    N sequences, half easy kinds and half laws drawn afresh from rung 2: nothing to invent
  BLIND   N sequences: the two easy kinds and ARC-12's eight blind rules        (development material)
  BLIND2  the two easy kinds and ARC-13's nineteen blind rules                  (development material)
  BLIND3  the two easy kinds and the rules of new blind authors (skipped when no folder is given)
  PLANT1 to PLANT5  N / 2 sequences each: half easy kinds, half laws with one term drawn at random from the
          candidates (a different term for each stream; the laws' other constants are drawn afresh each time)
BLIND2 and BLIND3 have N * (their kinds) / 10 sequences, so that a kind is met as often as in BLIND.
For each stream: the exact oracle of the mixture; ARC-13's tool (FULL); the inventing tool (INV); the inventing
tool with every candidate's table shuffled (NULL); and for each seed the plain model (P) and the frozen tool model
fed by FULL (G13) and by INV (G14). Each tool reads each stream in a process of its own (ARC14_WORKERS at a time);
nothing passes between them."""
import json
import multiprocessing as mp
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tool14  # noqa: E402
from tool14 import T, T13  # noqa: E402
import enum14  # noqa: E402
import reach14  # noqa: E402
import build13 as B13  # noqa: E402
from build13 import E, reach12, tasks4  # noqa: E402

M = 7
ARMS = ("FULL", "INV", "NULL")


def shuffled(H, seed=5):
    """The control's candidates: each table with its cells shuffled (within (x, u) when the term does not use y),
    put back in canonical form."""
    rng = np.random.default_rng(seed); out = []
    for h in H:
        h3 = h.reshape(M, M, M)
        s = np.repeat(rng.permutation(h3[:, 0, :].ravel()).reshape(M, 1, M), M, 1) if (h3 == h3[:, :1, :]).all() else rng.permutation(h).reshape(M, M, M)
        c = enum14.canon(s.ravel().astype(np.int64)); out.append(h if c is None else c)
    return np.array(out)


def run(tool, u, po):
    """T13.stream, also recording how many terms the tool held when each sequence began, and a rung code that
    does not move when the language grows: 0 to 3 as in ARC-13, and 5 for laws with an invented term."""
    B, Tn = u.shape; pred = np.zeros((B, Tn, M)); rung = np.zeros((B, Tn), int); known = np.zeros((B, Tn), bool); tabled = np.zeros((B, Tn), bool)
    steps = np.zeros(B); nterms = np.zeros(B, int)
    for i in range(B):
        nterms[i] = len(tool.new); pred[i], r, _, known[i], steps[i], tabled[i] = tool.run(u[i], po[i])
        rung[i] = r if not nterms[i] else np.where(r == tool.base_top, 5, np.where(r > tool.base_top, r - 1, r))
    return {"p": pred.astype(np.float32), "rung": rung.astype(np.int8), "known": known, "tabled": tabled, "steps": steps, "nterms": nterms.astype(np.int16)}


def planted(B, Tn, p_obs, rng, h3):
    """Sequences that each follow  x' = a1 x + m u + c + b h(x, y, u)  with (a1, m, c, b) drawn afresh."""
    tok, xs, info = T.tasks.haw(B, Tn, p_obs, rng, m=M); u, obs = info["u"], info["obs"]
    a1 = rng.integers(0, M, B); mm = rng.integers(0, M, B); cc = rng.integers(0, M, B); bb = rng.integers(1, M, B); x0 = rng.integers(0, M, B); y0 = rng.integers(0, M, B)
    for i in range(B):
        x, y = int(x0[i]), int(y0[i])
        for t in range(Tn):
            v = int(u[i, t]); x, y = int(a1[i] * x + mm[i] * v + cc[i] + bb[i] * h3[x, y, v]) % M, x; xs[i, t] = x
    prev_o = np.full((B, Tn), M); prev_o[:, 1:] = np.where(obs[:, :-1], xs[:, :-1], M)
    info.update(u=u, prev_o=prev_o, kind=np.full(B, 98), a=a1 * M + mm, c=cc * M + bb, rows=np.zeros((B, 3 + len(T.LIB)), int))
    return u * (M + 1) + prev_o, xs, info


CANDS, RAW, KWS = {}, {}, {}


def job(arg):
    """One tool over one stream, in a process of its own. The search inside it runs on one process."""
    sn, arm = arg; tok, xs, info, orc = RAW[sn]; t0 = time.time()
    tool = tool14.Ladder14(cands=CANDS[arm], workers=1, **KWS) if CANDS[arm] is not None else tool14.Ladder14()
    r = run(tool, info["u"], info["prev_o"])
    m = {"journal": tool.journal, "terms": list(tool.new), "search_steps": float(tool.search_steps), "search_seconds": float(tool.search_sec), "seconds": time.time() - t0,
         "laws_remembered": len(tool.mem), "templates": len(tool.templates), "tables_consulted": len(tool.ex_ids), "tables_held": int(tool.TB.n)}
    print(sn, arm, f"{m['seconds']:.0f} s", "terms", [t[2:] for t in tool.new], flush=True)
    return sn, arm, r, m


def make_streams(N, seeds, blind, blind2, blind3, H=None):
    raw = {"BROAD": B13.gen(N, B13.BROAD, seeds[0]), "INSIDE": B13.gen(N, B13.INSIDE, seeds[1])}
    rng = np.random.default_rng(seeds[2]); easy = B13.gen(N // 2, (0, 1), None, rng, oracle=False)
    tok, xs, info = T13.random_laws(N - N // 2, 24, 0.35, rng); info["c"] = np.zeros(len(tok), int)
    raw["ONCE"] = B13.join([easy, (tok, xs, info, None)], order=rng.permutation(N))
    raw["BLIND"] = B13.gen(N, (0, 1) + tuple(blind), seeds[3])
    raw["BLIND2"] = B13.gen(N * (len(blind2) + 2) // 10, (0, 1) + tuple(blind2), seeds[4])
    if blind3:
        raw["BLIND3"] = B13.gen(N * (len(blind3) + 2) // 10, (0, 1) + tuple(blind3), seeds[5])
    plant = {}
    if H is not None and len(seeds) > 6:
        rng = np.random.default_rng(seeds[6]); picks = rng.choice(len(H), 5, replace=False)
        for i, j in enumerate(picks):
            n = N // 2; easy = B13.gen(n // 2, (0, 1), None, rng, oracle=False)
            raw[f"PLANT{i + 1}"] = B13.join([easy, planted(n - n // 2, 24, 0.35, rng, H[j].reshape(M, M, M).astype(int)) + (None,)], order=rng.permutation(n)); plant[f"PLANT{i + 1}"] = int(j)
    return raw, plant


if __name__ == "__main__":
    N, SCR, OUT, BL, F2, F3 = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6]; seeds = [int(v) for v in sys.argv[7:14]]
    W = int(os.environ.get("ARC14_WORKERS", "3")); KW = json.loads(os.environ.get("ARC14_KW", "{}"))
    blind, rep1, tabs1 = B13.load_blind(BL, None, 20, "b", [])
    blind2, rep2, tabs2 = B13.load_blind(BL, F2, 40, "n", tabs1)
    blind3, rep3, _ = B13.load_blind(BL, F3, 100, "m", tabs1 + tabs2) if F3 != "-" else ([], [], [])     # kinds 98 and 99 are taken
    T.NAMES[99] = "fresh_law"
    H, txt, size, _ = enum14.build(); Hs = shuffled(H)
    rules = {T.NAMES[k]: fn for k, (nm, fn) in sorted(T.RULES.items())}
    cls = reach14.classify(rules, reach12.law_tables(), H, reach12.rung_of)
    for name, c in cls.items():
        c["kind"] = int([k for k in T.RULES if T.NAMES[k] == name][0]); c["dirs_txt"] = [str(txt[j]) for j in c["dirs"]]
    raw, plant = make_streams(N, seeds, blind, blind2, blind3, H); out = {}; sets = {}; T.NAMES[98] = "planted"
    meta = {"N": N, "names": {str(k): v for k, v in T.NAMES.items()}, "classes": cls, "vetting_new": rep3, "candidates": len(H), "options": KW, "workers": W, "planted": {sn: [j, str(txt[j])] for sn, j in plant.items()}, "streams": {}}
    CANDS.update(FULL=None, INV=(H, txt, size), NULL=(Hs, txt, size)); RAW.update(raw); KWS.update(KW)
    jobs = sorted(((sn, arm) for sn in raw for arm in ARMS), key=lambda j: -len(raw[j[0]][0]) * (1 + ARMS.index(j[1])))
    with mp.get_context("fork").Pool(W, maxtasksperchild=1) as pool:      # one tool to a process: nothing is shared between jobs
        done = {(sn, arm): (r, m) for sn, arm, r, m in pool.imap_unordered(job, jobs)}
    for sn, (tok, xs, info, orc) in raw.items():
        u, po = info["u"], info["prev_o"]; flag = tasks4.tool(info)[1].astype(np.float32); sm = {"seconds": {}, "has_oracle": orc is not None}; res = {}
        for arm in ARMS:
            res[arm], sm[arm] = done[(sn, arm)]; sm["seconds"][arm] = sm[arm].pop("seconds")
            for k, v in res[arm].items():
                out[f"{sn}/{k}_{arm}"] = v
        sets[sn] = {"tok": tok, "full": B13.record(res["FULL"]["p"].astype(float), po, flag), "inv": B13.record(res["INV"]["p"].astype(float), po, flag)}
        for key, v in (("xs", xs.astype(np.int8)), ("obs", info["obs"]), ("kind", info["kind"].astype(np.int16)), ("a", info["a"].astype(np.int16)), ("c", info["c"].astype(np.int16)),
                       ("inst", (np.arange(len(xs)) if sn.startswith("PLANT") else B13.instances(info, info["rows"])).astype(np.int32))):
            out[f"{sn}/{key}"] = v
        if orc is not None:
            out[f"{sn}/orc"] = orc.astype(np.float32)
        meta["streams"][sn] = sm
    for k in range(3):
        G = E.load(os.path.join(SCR, E.MEMBERS["LX0"].format(k=k))); Pm = E.load(os.path.join(SCR, E.MEMBERS["P64"].format(k=k)))
        for sn, ds in sets.items():
            out[f"{sn}/p_G13_s{k}"] = E.predict(*G, {"tok": ds["tok"], "lazy": ds["full"]})[0].astype(np.float32)
            out[f"{sn}/p_G14_s{k}"] = E.predict(*G, {"tok": ds["tok"], "lazy": ds["inv"]})[0].astype(np.float32)
            out[f"{sn}/p_P_s{k}"] = E.predict(*Pm, {"tok": ds["tok"]})[0].astype(np.float32)
        print("seed", k, flush=True)
    out["meta"] = np.array(json.dumps(meta))
    np.savez(OUT, **out)

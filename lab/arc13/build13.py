"""ARC-13 predictions. No training: LX0 (ARC-08) and P64 (ARC-04) are reused, seeds 0-2.

python3 -s build13.py <N> <scratch> <out.npz> <arc12 blind.py> <new blind folder or -> <seed BROAD1> <BROAD2> <INSIDE> <SHIFT first> <SHIFT second> <ONCE> <BLIND> <BLIND2>

Streams of N sequences of 24 positions, read in order:
  BROAD1, BROAD2  fifteen kinds: the grammar's five, two affine, six more within the library, two outside it
  INSIDE          three kinds inside the grammar
  SHIFT           first half: constant, a x + u, and three library kinds; second half: three other library kinds
  ONCE            half easy kinds, half sequences that each follow a law drawn afresh from rung 2
  BLIND           the two easy kinds and ARC-12's eight blind rules (no longer blind to this lab)
  BLIND2          the two easy kinds and the rules of new blind authors (skipped when no folder is given); its
                  length is N * (its kinds) / (BLIND's kinds), so that a kind is met as often as in BLIND
For each stream: the exact oracle where the mixture is defined; ARC-12's ladder (LADDER); the ladder with memory
(MEM), with memory and abstraction (MEMABS), and with memory, abstraction and tables (FULL); and for each seed
the plain model (P) and the frozen tool model fed by LADDER (G12) and by FULL (G13)."""
import importlib.util
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tool13 as T13  # noqa: E402
from tool13 import T  # noqa: E402
A12 = os.path.dirname(os.path.abspath(T.__file__))
sys.path.insert(0, os.path.join(A12, "..", "arc10"))
import eval10 as E  # noqa: E402
import reach12  # noqa: E402
import tasks4  # noqa: E402
from tool12 import tasks5  # noqa: E402

M = 7
BROAD = (0, 1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15)
INSIDE = (0, 1, 2)
SHIFT = ((0, 1, 8, 10, 12), (0, 1, 9, 11, 14))
TOOLS = ("LADDER", "MEM", "MEMABS", "FULL")


def record(pred, prev_o, flag):
    """What the network receives from a tool (ARC-08's record8, for any tool's predictive)."""
    B, Tn = prev_o.shape
    ctx = np.zeros((B, Tn, 2), np.float32); seen = prev_o[:, 1:] < M; o = np.where(seen, prev_o[:, 1:], 0)
    p = np.take_along_axis(pred[:, :-1], o[..., None], -1)[..., 0]
    ctx[:, 1:, 0] = np.where(seen, -np.log(p + 1e-3) / T.tasks8.LOGK, 0.0); ctx[:, 1:, 1] = seen
    return tasks4.features(pred), ctx, flag


def load_blind(blind_py, folder, first_kind, letter, known):
    """Registers the rules of one folder of authors. Rules whose table equals one in `known` are left out.
    Returns the kinds, the vetting report and the tables kept."""
    old = os.environ.get("ARC12_BLIND")
    if folder is not None:
        os.environ["ARC12_BLIND"] = os.path.abspath(folder)
    spec = importlib.util.spec_from_file_location("blind_" + letter, blind_py); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    if folder is not None:
        if old is None:
            del os.environ["ARC12_BLIND"]
        else:
            os.environ["ARC12_BLIND"] = old
    kinds, tabs, report = [], [], [(letter + n[1:], f) for n, f in mod.REPORT]
    for name, fn in mod.WORLDS:
        t, _ = mod.table(fn); name = letter + name[1:]
        if any((t == k).all() for k in known):
            report = [(n, "identical to an ARC-12 rule" if n == name else f) for n, f in report]; continue
        k = first_kind + len(kinds); T.register(k, name, fn); kinds.append(k); tabs.append(t)
    return kinds, report, tabs


def classes(tabs_by_rung):
    """For every registered kind: where it stands with respect to the language, from the rule alone."""
    out = {}
    X, Y, U = np.meshgrid(np.arange(M), np.arange(M), np.arange(M), indexing="ij")
    for k, (name, fn) in sorted(T.RULES.items()):
        tb = {(a, c): (np.asarray(fn(X.ravel(), Y.ravel(), U.ravel(), a, c)) % M).reshape(M, M, M) for a in range(1, M) for c in range(1, M)}
        rs = [reach12.rung_of(fn, a, c, tabs_by_rung) for a in range(1, M) for c in range(1, M)]
        first = all((t == t[:, :1, :]).all() for t in tb.values()); distinct = len({t.tobytes() for t in tb.values()})
        if all(r is not None for r in rs):
            cl = "language"
        elif any(r is not None for r in rs):
            cl = "partly"
        elif not first:
            cl = "outside_second"
        else:
            cl = "outside_one" if distinct == 1 else ("outside_few" if distinct <= 6 else "outside_many")
        out[name] = {"kind": k, "class": cl, "first_order": bool(first), "distinct_laws": distinct}
    for k, name in ((0, "static"), (1, "haw"), (2, "shift"), (3, "neg"), (4, "dbl")):
        out[name] = {"kind": k, "class": "grammar"}
    for k in (5, 6, 7):
        out[T.NAMES[k]] = {"kind": k, "class": "affine"}
    out["fresh_law"] = {"kind": 99, "class": "fresh"}
    return out


def instances(info, rows=None):
    """An integer for each sequence naming its law, so that equal laws share a number."""
    sig = []; kind, a, c = info["kind"], info["a"], info["c"]
    X, Y, U = np.meshgrid(np.arange(M), np.arange(M), np.arange(M), indexing="ij"); cache = {}
    for i, k in enumerate(kind):
        k = int(k)
        if k == 0:
            s = (0,)
        elif k == 99:
            s = (99,) + tuple(int(v) for v in rows[i])
        elif k < 8:
            mm, cc = tasks5.KIND_MC[k]; s = (k, int(a[i]), int(c[i]) if cc == "c" else cc)
        else:
            key = (k, int(a[i]), int(c[i]))
            if key not in cache:
                cache[key] = (k, (np.asarray(T.RULES[k][1](X.ravel(), Y.ravel(), U.ravel(), key[1], key[2])) % M).astype(np.int8).tobytes())
            s = cache[key]
        sig.append(s)
    ids = {}; return np.array([ids.setdefault(s, len(ids)) for s in sig])


def join(parts, order=None):
    tok = np.concatenate([p[0] for p in parts]); xs = np.concatenate([p[1] for p in parts])
    info = {k: np.concatenate([p[2][k] for p in parts]) for k in ("u", "prev_o", "obs", "kind", "a", "c", "rows")}
    orc = None if any(p[3] is None for p in parts) else np.concatenate([p[3] for p in parts])
    if order is not None:
        tok, xs = tok[order], xs[order]; info = {k: v[order] for k, v in info.items()}; orc = None if orc is None else orc[order]
    return tok, xs, info, orc


def gen(N, kinds, seed, rng=None, oracle=True):
    tok, xs, info = T.mix12(N, 24, 0.35, np.random.default_rng(seed) if rng is None else rng, kinds)
    info["rows"] = np.zeros((N, 3 + len(T.LIB)), int)
    return tok, xs, info, (T.oracle12(info, kinds) if oracle else None)


def make_streams(N, seeds, blind, blind2):
    raw = {"BROAD1": gen(N, BROAD, seeds[0]), "BROAD2": gen(N, BROAD, seeds[1]), "INSIDE": gen(N, INSIDE, seeds[2])}
    raw["SHIFT"] = join([gen(N // 2, SHIFT[0], seeds[3]), gen(N - N // 2, SHIFT[1], seeds[4])])
    rng = np.random.default_rng(seeds[5]); easy = gen(N // 2, (0, 1), None, rng, oracle=False)
    tok, xs, info = T13.random_laws(N - N // 2, 24, 0.35, rng); info["c"] = np.zeros(len(tok), int)
    raw["ONCE"] = join([easy, (tok, xs, info, None)], order=rng.permutation(N))
    raw["BLIND"] = gen(N, (0, 1) + tuple(blind), seeds[6])
    if blind2:                                               # as many sequences per kind as BLIND has
        raw["BLIND2"] = gen(N * (len(blind2) + 2) // (len(blind) + 2), (0, 1) + tuple(blind2), seeds[7])
    return raw


if __name__ == "__main__":
    N, SCR, OUT, BL, F2 = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]; seeds = [int(v) for v in sys.argv[6:14]]
    blind, rep1, tabs1 = load_blind(BL, None, 20, "b", [])
    blind2, rep2, _ = load_blind(BL, F2, 40, "n", tabs1) if F2 != "-" else ([], [], [])
    T.NAMES[99] = "fresh_law"
    cls = classes(reach12.law_tables())
    raw = make_streams(N, seeds, blind, blind2); out = {}; sets = {}
    meta = {"N": N, "names": {str(k): v for k, v in T.NAMES.items()}, "classes": cls, "vetting_new": rep2, "streams": {}}
    for sn, (tok, xs, info, orc) in raw.items():
        u, po = info["u"], info["prev_o"]; flag = tasks4.tool(info)[1].astype(np.float32); sec = {}
        t0 = time.time(); pl, rung, spent, cost = T.ladder(u, po); sec["LADDER"] = time.time() - t0
        res = {}
        for name, kw in (("MEM", {"abstract": False}), ("MEMABS", {}), ("FULL", {"tabulate": True})):
            t0 = time.time(); tool = T13.Ladder13(**kw); res[name] = T13.stream(tool, u, po) + (tool,); sec[name] = time.time() - t0
        full = res["FULL"]
        sets[sn] = {"tok": tok, "ladder": record(pl, po, flag), "full": record(full[0], po, flag)}
        for key, v in (("xs", xs.astype(np.int8)), ("obs", info["obs"]), ("kind", info["kind"].astype(np.int16)), ("inst", instances(info, info["rows"]).astype(np.int32)),
                       ("rung", rung.astype(np.int8)), ("spent", spent), ("p_LADDER", pl.astype(np.float32)),
                       ("rung_FULL", full[1].astype(np.int8)), ("spent_FULL", full[2]), ("known_FULL", full[3]), ("tabled_FULL", full[6]), ("known_MEMABS", res["MEMABS"][3])):
            out[f"{sn}/{key}"] = v
        for name in res:
            out[f"{sn}/p_{name}"] = res[name][0].astype(np.float32); out[f"{sn}/steps_{name}"] = res[name][5]; out[f"{sn}/nmem_{name}"] = res[name][4]
        if orc is not None:
            out[f"{sn}/orc"] = orc.astype(np.float32)
        tf = full[7]
        meta["streams"][sn] = {"seconds": sec, "ladder_steps": float(sum(v["followed"] for v in cost.values())), "has_oracle": orc is not None,
                               "laws_remembered": {n: len(res[n][7].mem) for n in res}, "templates": len(res["MEMABS"][7].templates),
                               "tables_consulted": len(tf.ex_ids), "tables_held": int(tf.TB.n),
                               "tables": [{"sequences": int(w), "cells": int((tf.TB.maj[np.where(tf.TB.ids[:tf.TB.n] == i)[0][0]] >= 0).sum())} for i, w in zip(tf.ex_ids, tf.ex_w if tf.ex_ids else [])]}
        print(sn, " ".join(f"{n} {sec[n]:.1f} s" for n in TOOLS), "; laws remembered", meta["streams"][sn]["laws_remembered"], "templates", meta["streams"][sn]["templates"],
              "tables consulted", len(tf.ex_ids), "of", int(tf.TB.n), flush=True)
    for k in range(3):
        G = E.load(os.path.join(SCR, E.MEMBERS["LX0"].format(k=k))); Pm = E.load(os.path.join(SCR, E.MEMBERS["P64"].format(k=k)))
        for sn, ds in sets.items():
            out[f"{sn}/p_G12_s{k}"] = E.predict(*G, {"tok": ds["tok"], "lazy": ds["ladder"]})[0].astype(np.float32)
            out[f"{sn}/p_G13_s{k}"] = E.predict(*G, {"tok": ds["tok"], "lazy": ds["full"]})[0].astype(np.float32)
            out[f"{sn}/p_P_s{k}"] = E.predict(*Pm, {"tok": ds["tok"]})[0].astype(np.float32)
        print("seed", k, flush=True)
    out["meta"] = np.array(json.dumps(meta))
    np.savez(OUT, **out)

"""ARC-13 post-hoc 2. Written after the registered run and after post-hoc 1, and labelled so: nothing here was
registered. No frozen file is changed.

An outside review of post-hoc 1 asked for a control that post-hoc 1 lacked. Post-hoc 1 removed kinds from the
stream, which also shortens the stream and changes everything else the tool learns. Here the registered stream is
kept whole, in its order. In a muted arm the sequences of the chosen rules are read, predicted and learned from
as always, except that they are never written into the tables. The labels choose which writes to suppress and
are given to nothing else. Every arm is scored on the same sequences and positions.

Arms (targets are the rules that are one law outside the language):
  BASE            nothing muted; must reproduce the stored predictions
  MUTE-<target>   that target's table writes suppressed
  MUTE-CONTROL    the writes of one other rule suppressed: the first-order rule outside the language with the
                  most sequences in the stream
  MUTE-BEYOND     the writes of every rule that is neither in the language nor a target suppressed
  ONLY-<target>   every write suppressed but that target's
Also, with no replay: for each pair of targets, the cells (x, u) where their laws differ, and how many of their
sequences show a transition on such a cell.

python3 posthoc2.py <test13.npz> <arc12 blind.py> <blind2 folder> <out.json> <N> <seed of the new blind stream> [workers]"""
import json
import multiprocessing as mp
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "..", "posthoc1"))
import posthoc1 as P1  # noqa: E402
from posthoc1 import B13, T13, tab13  # noqa: E402

T = B13.T; M = 7


class Muted(P1.Watched):
    """The watched tables, with a switch that drops a write."""

    def __init__(self):
        super().__init__(); self.skip = False; self.dropped = 0

    def add(self, cells, tag=None, into=None):
        if self.skip:
            self.dropped += 1; return None
        return super().add(cells, tag, into)


def replay(args):
    name, u, po, mute = args
    tool = T13.Ladder13(tabulate=True); W = Muted(); tool.TB = W
    B, Tn = u.shape; pred = np.zeros((B, Tn, M)); tabled = np.zeros((B, Tn), bool)
    for i in range(B):
        W.cur = i; W.skip = bool(mute[i]); out = tool.run(u[i], po[i]); pred[i] = out[0]; tabled[i] = out[5]
    fin = {int(s): int(W.final(rid)) for s, _, rid in W.log}
    return name, pred, tabled, {"consulted": len(tool.ex_ids), "held": int(tool.TB.n), "dropped": int(W.dropped), "filed": len(W.log)}, fin


if __name__ == "__main__":
    NPZ, BL, F2, OUT, N, seed = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), int(sys.argv[6]); workers = int(sys.argv[7]) if len(sys.argv) > 7 else 3
    z = np.load(NPZ, allow_pickle=True); meta = json.loads(str(z["meta"])); cls = meta["classes"]
    blind, _, tabs1 = B13.load_blind(BL, None, 20, "b", []); blind2, _, _ = B13.load_blind(BL, F2, 40, "n", tabs1)
    kinds = (0, 1) + tuple(blind2); tok, xs, info, _ = B13.gen(N * (len(blind2) + 2) // (len(blind) + 2), kinds, seed, oracle=False)
    u, po, kind = info["u"], info["prev_o"], info["kind"]; names = {int(k): T.NAMES[int(k)] for k in kinds}; B = len(xs)
    assert (xs == z["BLIND2/xs"]).all() and (kind == z["BLIND2/kind"]).all(), "the regenerated stream is not the stored one"
    inst = z["BLIND2/inst"]; cl = {k: cls[names[k]]["class"] for k in kinds}
    targets = [k for k in kinds if cl[k] == "outside_one"]; beyond = [k for k in kinds if cl[k] not in ("grammar", "language", "outside_one")]
    first = [k for k in beyond if cls[names[k]].get("first_order")]; control = max(first, key=lambda k: (int((kind == k).sum()), -k)) if first else None
    res = {"names": names, "class": {names[k]: cl[k] for k in kinds}, "sequences": B, "targets": [names[k] for k in targets], "control": None if control is None else names[control]}
    arms = [("BASE", np.zeros(B, bool))] + [("MUTE-" + names[k], kind == k) for k in targets]
    if control is not None:
        arms.append(("MUTE-CONTROL", kind == control))
    arms.append(("MUTE-BEYOND", np.isin(kind, beyond))); arms += [("ONLY-" + names[k], kind != k) for k in targets]
    with mp.get_context("fork").Pool(workers) as pool:
        got = pool.map(replay, [(n, u, po, m) for n, m in arms], chunksize=1)
    pF = z["BLIND2/p_FULL"].astype(float); tabS = z["BLIND2/tabled_FULL"]; pos = (np.arange(xs.shape[1]) >= 3)[None]; last = np.arange(B) >= B - B // 4
    base = got[0]; d = float(np.abs(base[1] - pF).max()); same = bool((base[2] == tabS).all()); res["replay"] = {"largest_difference": d, "flags_identical": same}
    print(f"BASE replay: largest difference from the stored predictions {d:.1e}; tables-in-charge flags identical: {same}")
    print(f"targets: {res['targets']}; control: {res['control']} ({0 if control is None else int((kind == control).sum())} sequences); rules muted in MUTE-BEYOND: {len(beyond)}")
    show = [names[k] for k in targets]; res["arms"] = {}
    print("\naccuracy on each target's sequences in the last quarter of the stream (the same sequences in every arm); then the whole last quarter")
    print("   " + " " * 26 + "".join(f"{n[:14]:>16s}" for n in show) + f"{'whole':>10s}   consulted / held   writes dropped / made")
    for name, pred, tabled, st, fin in got:
        r = P1.by_rule(pred, xs, kind, names, inst); ok = pred.argmax(-1) == xs; r.update(st)
        r["tabled"] = {}
        for k in targets:
            m = ((kind == k) & last)[:, None] & pos; t = m & tabled
            r["tabled"][names[k]] = {"share": float(t.sum() / m.sum()), "acc_there": float(ok[t].mean()) if t.any() else None}
        res["arms"][name] = r
        print(f"   {name:26s}" + "".join(f"{r[n]['last'][0]:16.3f}" for n in show) + f"{r['whole']['last'][0]:10.3f}   {st['consulted']:3d} / {st['held']:3d}   {st['dropped']:4d} / {st['filed']:4d}", flush=True)
    print("\n   number of sequences scored for each target: " + ", ".join(f"{n} {res['arms']['BASE'][n]['last'][1]}" for n in show))
    print("\ntargets by earlier sightings (0-10, 11-20, 21-50, 51-100, 101+)")
    for n in show:
        for name in res["arms"]:
            print(f"   {n:20s} {name:26s}" + "".join(f"{'   -  ' if c is None else format(c[0], '7.3f')}" for c in res["arms"][name][n]["sightings"]))
    print("\ntargets, last quarter: share of positions with tables in charge, and accuracy there")
    for n in show:
        for name in res["arms"]:
            t = res["arms"][name]["tabled"][n]
            print(f"   {n:20s} {name:26s} {t['share']:.3f}   {'  -  ' if t['acc_there'] is None else format(t['acc_there'], '.3f')}")

    # which transitions tell two targets apart, and how often a sequence shows one
    X, U = np.meshgrid(np.arange(M), np.arange(M), indexing="ij"); law = {}; res["pairs"] = {}
    for k in targets:
        s = int(np.where(kind == k)[0][0]); law[k] = (np.asarray(T.RULES[k][1](X.ravel(), 0 * X.ravel(), U.ravel(), int(info["a"][s]), int(info["c"][s]))) % M).astype(int)
    cells = {int(s): tab13.cells_of(u[s], po[s]) for s in np.where(np.isin(kind, targets))[0]}
    fin0 = base[4]; home = {}
    for s, h in fin0.items():
        home.setdefault(h, []).append(s)
    modal = {}
    for h, mem in home.items():
        kv, kc = np.unique(kind[np.array(mem)], return_counts=True); modal[h] = int(kv[kc.argmax()])
    print("\npairs of targets: cells where the two laws differ; sequences of each target that show a transition on such a cell")
    for i, ka in enumerate(targets):
        for kb in targets[i + 1:]:
            diff = set(np.where(law[ka] != law[kb])[0].tolist()); row = {"cells_that_differ": len(diff), "of": M * M}
            for k, other in ((ka, kb), (kb, ka)):
                seqs = [int(s) for s in np.where(kind == k)[0]]; n_cells = [len(cells[s] or {}) for s in seqs]; n_diff = [len(diff & set(cells[s] or {})) for s in seqs]
                mis = [s for s in seqs if s in fin0 and modal[fin0[s]] == other]
                row[names[k]] = {"sequences": len(seqs), "mean_cells_shown": float(np.mean(n_cells)), "shows_no_cell": float(np.mean([c == 0 for c in n_cells])),
                                 "shows_a_telling_cell": float(np.mean([c > 0 for c in n_diff])), "mean_telling_cells": float(np.mean(n_diff)),
                                 "filed_with_the_other": len(mis), "of_those_showing_a_telling_cell": float(np.mean([len(diff & set(cells[s] or {})) > 0 for s in mis])) if mis else None}
            res["pairs"][names[ka] + " / " + names[kb]] = row
            print(f"   {names[ka]} / {names[kb]}: the laws differ on {len(diff)} of {M * M} cells")
            for k in (ka, kb):
                q = row[names[k]]
                print(f"      {names[k]:20s} {q['sequences']} sequences; cells shown per sequence {q['mean_cells_shown']:.2f}; none shown {q['shows_no_cell']:.3f}; at least one telling cell {q['shows_a_telling_cell']:.3f};"
                      f" filed in a table whose commonest rule is the other target {q['filed_with_the_other']}, of which showing a telling cell "
                      + ("-" if q["of_those_showing_a_telling_cell"] is None else format(q["of_those_showing_a_telling_cell"], ".3f")))
    json.dump(res, open(OUT, "w"), indent=1)

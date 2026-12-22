"""ARC-13 post-hoc 1. Written after the registered run and labelled so: nothing here was registered.
What do the consulted tables hold on the new blind stream, and why was one single-law rule half learned?
No frozen file is changed. The frozen tool is replayed on the registered stream with its tables watched.

A. Stored outputs. Each rule, last quarter: share of positions with tables in charge, FULL's accuracy there and
   elsewhere.
B. Replay of the full tool over the stream, recording the table every filed sequence went to. It must reproduce
   the stored predictions. Each table consulted at the end: members by rule and by law, cells known, and how
   many of them equal the commonest law's. Each rule: where its filed sequences ended up.
C. The same tool over the stream with kinds removed, sequences kept in order. REACH keeps the grammar's two
   kinds and the rules within reach (in the language, or one law outside it). REACH-minus-r drops one single-law
   rule r as well. CAP160 is the whole stream with the cap on consulted tables raised from 40 to 160.

python3 posthoc1.py <test13.npz> <arc12 blind.py> <blind2 folder> <out.json> <N> <seed of the new blind stream>"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import build13 as B13  # noqa: E402
import tab13  # noqa: E402
import tool13 as T13  # noqa: E402

T = B13.T; M = 7
BINS = ((0, 10), (11, 20), (21, 50), (51, 100), (101, 10 ** 9))


class Watched(tab13.Tables):
    """The frozen tables, with a record of which sequence went where. Nothing about the tables is changed."""

    def __init__(self):
        super().__init__(); self.members = {}; self.parent = {}; self.cur = None; self.log = []

    def add(self, cells, tag=None, into=None):
        before = {int(v) for v in self.ids[:self.n]}; rid = super().add(cells, tag, into)
        if rid is None:
            return rid
        after = {int(v) for v in self.ids[:self.n]}; m = self.members.setdefault(rid, [])
        for g in before - after:
            m.extend(self.members.pop(g, [])); self.parent[g] = rid
        m.append(self.cur); self.log.append((self.cur, into, rid)); return rid

    def final(self, i):
        while i in self.parent:
            i = self.parent[i]
        return i


def replay(u, po, **kw):
    tool = T13.Ladder13(tabulate=True, **kw); W = Watched(); tool.TB = W
    B, Tn = u.shape; pred = np.zeros((B, Tn, M)); tabled = np.zeros((B, Tn), bool)
    for i in range(B):
        W.cur = i; out = tool.run(u[i], po[i]); pred[i] = out[0]; tabled[i] = out[5]
    return tool, W, pred, tabled


def acc(ok, m):
    m = m[:, None] & (np.arange(ok.shape[1]) >= 3)[None]; return [float(ok[m].mean()), int(m.any(1).sum())] if m.any() else None


def by_rule(pred, xs, kind, names, inst):
    """Accuracy of each rule in the last quarter of this stream, and by earlier sightings of the sequence's law."""
    ok = pred.argmax(-1) == xs; B = len(xs); last = np.arange(B) >= B - B // 4; out = {}
    seen = {}; e = np.zeros(B, int)
    for i, v in enumerate(inst):
        e[i] = seen.get(int(v), 0); seen[int(v)] = e[i] + 1
    for k in np.unique(kind):
        m = kind == k; out[names[int(k)]] = {"last": acc(ok, m & last), "all": acc(ok, m), "sightings": [acc(ok, m & (e >= lo) & (e <= hi)) for lo, hi in BINS]}
    out["whole"] = {"last": acc(ok, last), "all": acc(ok, np.ones(B, bool))}
    return out


if __name__ == "__main__":
    NPZ, BL, F2, OUT, N, seed = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), int(sys.argv[6])
    z = np.load(NPZ, allow_pickle=True); meta = json.loads(str(z["meta"])); cls = meta["classes"]
    blind, _, tabs1 = B13.load_blind(BL, None, 20, "b", []); blind2, _, _ = B13.load_blind(BL, F2, 40, "n", tabs1)
    kinds = (0, 1) + tuple(blind2); tok, xs, info, _ = B13.gen(N * (len(blind2) + 2) // (len(blind) + 2), kinds, seed, oracle=False)
    u, po, kind = info["u"], info["prev_o"], info["kind"]; names = {int(k): T.NAMES[int(k)] for k in kinds}; B = len(xs)
    assert (xs == z["BLIND2/xs"]).all() and (kind == z["BLIND2/kind"]).all(), "the regenerated stream is not the stored one"
    inst = z["BLIND2/inst"]; cl = {k: cls[names[k]]["class"] for k in kinds}; res = {"names": names, "class": {names[k]: cl[k] for k in kinds}, "sequences": B}
    X, U = np.meshgrid(np.arange(M), np.arange(M), indexing="ij")

    # A. stored outputs
    pF = z["BLIND2/p_FULL"].astype(float); tabS = z["BLIND2/tabled_FULL"]; ok = pF.argmax(-1) == xs; pos = (np.arange(xs.shape[1]) >= 3)[None]; last = (np.arange(B) >= B - B // 4)[:, None]
    res["A"] = {}
    print("A. stored outputs, last quarter: share of positions with tables in charge; FULL's accuracy there and elsewhere")
    for k in kinds:
        m = (kind == k)[:, None] & pos & last; t = m & tabS; r = m & ~tabS
        row = {"tabled_share": float(t.sum() / m.sum()), "acc_tabled": float(ok[t].mean()) if t.any() else None, "acc_rest": float(ok[r].mean()) if r.any() else None, "acc": float(ok[m].mean())}
        res["A"][names[k]] = row
        print(f"   {names[k]:28s} {cl[k]:15s} tabled {row['tabled_share']:.3f}   accuracy there {'  -  ' if row['acc_tabled'] is None else format(row['acc_tabled'], '.3f')}   elsewhere {'  -  ' if row['acc_rest'] is None else format(row['acc_rest'], '.3f')}   all {row['acc']:.3f}")

    # B. replay with the tables watched
    tool, W, pred, tabled = replay(u, po)
    d = float(np.abs(pred - pF).max()); same = bool((tabled == tabS).all()); res["B"] = {"largest_difference": d, "flags_identical": same}
    print(f"\nB. replay: largest difference from the stored predictions {d:.1e}; tables-in-charge flags identical: {same}")
    TB = tool.TB; rows = []
    for i, w in zip(tool.ex_ids, tool.ex_w if tool.ex_ids else []):
        mem = np.array(W.members.get(int(i), []), int); j = int(np.where(TB.ids[:TB.n] == i)[0][0]); maj = TB.maj[j].astype(int); known = maj >= 0
        kc = {names[int(k)]: int(c) for k, c in zip(*np.unique(kind[mem], return_counts=True))}; top = max(kc, key=kc.get)
        iv, ic = np.unique(inst[mem], return_counts=True); law = int(iv[ic.argmax()]); s = int(mem[inst[mem] == law][0]); k0 = int(kind[s]); match = None
        if cls[names[k0]].get("first_order", k0 < 8):
            true = (np.asarray(T.RULES[k0][1](X.ravel(), 0 * X.ravel(), U.ravel(), int(info["a"][s]), int(info["c"][s]))) % M).astype(int); match = float((maj[known] == true[known]).mean())
        rows.append({"id": int(i), "sequences": int(w), "members": len(mem), "by_rule": kc, "top_rule": top, "top_rule_share": kc[top] / len(mem), "laws": len(iv), "top_law_rule": names[k0],
                     "top_law_share": float(ic.max() / len(mem)), "cells": int(known.sum()), "cells_equal_top_law": match})
    rows.sort(key=lambda r: -r["members"]); res["B"]["tables"] = rows
    print("   tables consulted at the end: members; commonest rule and its share; laws among the members; commonest law's share; cells known; cells equal to that law's")
    for r in rows:
        print(f"   {r['members']:4d}  {r['top_rule']:28s} {r['top_rule_share']:.2f}   laws {r['laws']:3d}   top law {r['top_law_share']:.2f} ({r['top_law_rule']})   cells {r['cells']:2d}   equal {'  - ' if r['cells_equal_top_law'] is None else format(r['cells_equal_top_law'], '.2f')}")
    rest = rows[2:]; mixed = [r for r in rest if r["top_law_share"] < 0.75]
    res["B"]["mixtures_among_the_rest"] = [len(mixed), len(rest)]
    print(f"   beyond the two largest: {len(mixed)} of {len(rest)} have a commonest law holding under 75% of the members")
    fin = {s: W.final(rid) for s, _, rid in W.log}; charge = {s: (None if into is None else W.final(into)) for s, into, _ in W.log}
    toprule = {int(i): r for i, r in ((r["id"], r["top_rule"]) for r in rows)}; allmem = {i: np.array(m, int) for i, m in W.members.items()}
    modal = {}
    for i, m in allmem.items():
        kv, kc = np.unique(kind[m], return_counts=True); modal[i] = names[int(kv[kc.argmax()])]
    res["B"]["rules"] = {}
    print("   each rule: sequences; filed; share of the filed in the rule's main table; tables holding them; share filed in a table whose commonest rule is another;")
    print("              sequences that ended with a table in charge; share of those where that table's commonest rule is the sequence's own")
    for k in kinds:
        seqs = np.where(kind == k)[0]; f = [s for s in seqs if s in fin]; homes = [fin[s] for s in f]
        hv, hc = np.unique(homes, return_counts=True) if homes else (np.array([]), np.array([]))
        other = float(np.mean([modal[h] != names[k] for h in homes])) if homes else None
        ch = [charge[s] for s in f if charge[s] is not None]; own = float(np.mean([modal.get(h) == names[k] for h in ch])) if ch else None
        row = {"sequences": len(seqs), "filed": len(f), "main_table_share": float(hc.max() / len(f)) if homes else None, "tables": int(len(hv)), "filed_elsewhere": other, "ended_with_table": len(ch), "own_table_in_charge": own}
        res["B"]["rules"][names[k]] = row
        fm = lambda v: "  -  " if v is None else format(v, ".2f")
        print(f"   {names[k]:28s} {cl[k]:15s} {row['sequences']:4d} {row['filed']:4d}   main {fm(row['main_table_share'])}   tables {row['tables']:3d}   elsewhere {fm(other)}   ended tabled {len(ch):4d}   own {fm(own)}")
    full = by_rule(pred, xs, kind, names, inst); res["B"]["by_rule"] = full

    # C. streams with kinds removed, and a higher cap
    reach = [k for k in kinds if cl[k] in ("grammar", "language", "outside_one")]; ones = [k for k in kinds if cl[k] == "outside_one"]
    runs = {"REACH": (reach, {})}
    for k in ones:
        runs["REACH-minus-" + names[k]] = ([q for q in reach if q != k], {})
    runs["CAP160"] = (list(kinds), {"t_max": 160})
    res["C"] = {}
    print("\nC. accuracy in the last quarter of each stream (the whole stream's figures first)")
    show = [names[k] for k in reach]
    print("   " + " " * 28 + "".join(f"{n[:14]:>16s}" for n in show) + f"{'whole':>10s}   consulted / held")
    print(f"   {'the registered stream':28s}" + "".join(f"{full[n]['last'][0]:16.3f}" for n in show) + f"{full['whole']['last'][0]:10.3f}   {len(tool.ex_ids)} / {TB.n}")
    for rn, (keep, kw) in runs.items():
        idx = np.where(np.isin(kind, keep))[0]; t2, W2, p2, tb2 = replay(u[idx], po[idx], **kw); r = by_rule(p2, xs[idx], kind[idx], names, inst[idx])
        r["consulted"] = len(t2.ex_ids); r["held"] = int(t2.TB.n); r["sequences"] = len(idx); r["tabled_share"] = float(tb2[:, 3:].mean()); res["C"][rn] = r
        print(f"   {rn:28s}" + "".join(f"{r[n]['last'][0]:16.3f}" if n in r else f"{'-':>16s}" for n in show) + f"{r['whole']['last'][0]:10.3f}   {r['consulted']} / {r['held']}", flush=True)
    print("\n   single-law rules by earlier sightings (0-10, 11-20, 21-50, 51-100, 101+)")
    for k in ones:
        n = names[k]
        for rn, r in [("the registered stream", full)] + list(res["C"].items()):
            if n in r:
                print(f"   {n:20s} {rn:28s}" + "".join(f"{'   -  ' if c is None else format(c[0], '7.3f')}" for c in r[n]["sightings"]))
    json.dump(res, open(OUT, "w"), indent=1)

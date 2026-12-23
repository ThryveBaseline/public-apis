"""ARC-15: descriptive summaries of the registered analysis.

Not registered. Written after the registered outcomes had been read. It computes nothing new from the
predictions: it only re-aggregates numbers that analysis15.json already holds, so that the sums quoted in
RESULTS.md come from code and not from arithmetic by hand.

    python3 -s summary15.py <analysis15.json>
"""
import json
import sys


def mean(v):
    v = list(v)
    return sum(v) / len(v) if v else float("nan")


def sign(iv):
    lo, hi = iv[1], iv[2]
    return "above" if lo > 0 else ("below" if hi < 0 else "spans")


def main(path):
    R = json.load(open(path))
    meta, S, kept = R["meta"], R["streams"], R["blind"]["kept"]
    modes = meta["modes"]
    names = [s["name"] for s in meta["streams"]]
    cohort = {s["name"]: s["cohort"] for s in meta["streams"]}
    kinds = {s["name"]: [k for k, c in zip(s["kinds"], s["cls"]) if c != "language"] for s in meta["streams"]}

    print("A. intervals of INV minus BASE outside, by stream-mode (streams other than INSIDE)")
    for grp, label in (("all", "every system"), ("missing", "systems that miss a term"),
                       ("language", "systems inside the language")):
        for which, sel in (("lab-written streams", lambda n: cohort[n] is None),
                           ("blind streams", lambda n: cohort[n] is not None)):
            rows = [(n, m, S[n][m]["groups"][grp]["diff_out"]["INV-BASE"])
                    for n in names if n != "INSIDE" and sel(n) for m in modes if grp in S[n][m]["groups"]]
            c = {"above": 0, "below": 0, "spans": 0}
            for _, _, iv in rows:
                c[sign(iv)] += 1
            lo = min(rows, key=lambda r: r[2][0])
            hi = max(rows, key=lambda r: r[2][0])
            print(f"   {label:28s} {which:20s} n {len(rows):2d} | mean {mean(r[2][0] for r in rows):+.3f}"
                  f" | interval above zero {c['above']:2d}, below zero {c['below']:2d}, spanning {c['spans']:2d}"
                  f" | least {lo[2][0]:+.3f} ({lo[0]} {lo[1]}), most {hi[2][0]:+.3f} ({hi[0]} {hi[1]})")
    print()

    print("B. pooling against none, systems that miss a term: outside hit rate, INV minus BIG")
    for which, sel in (("lab-written streams", lambda n: cohort[n] is None),
                       ("blind streams", lambda n: cohort[n] is not None)):
        rows = [(n, m, S[n][m]["groups"]["missing"]["INV"]["out"] - S[n][m]["groups"]["missing"]["BIG"]["out"])
                for n in names if n != "INSIDE" and sel(n) for m in modes]
        neg = [(n, m, round(d, 3)) for n, m, d in rows if d < 0]
        print(f"   {which:20s} n {len(rows):2d} | mean {mean(r[2] for r in rows):+.3f} | INV below BIG in {len(neg)}: {neg}")
    print()

    print("C. blind kinds by class: hit rate inside and outside, and median log loss outside (means over kinds)")
    bl = [(n, k) for n in names if cohort[n] is not None for k in kinds[n]]
    for m in modes:
        print(f"  == {m}")
        for cl in ("term", "family", "near", "beyond", "language"):
            ks = [(n, k) for n, k in bl if kept[k]["class"] == cl]
            if not ks:
                continue
            g = [S[n][m]["groups"][k] for n, k in ks]
            dll = [x["INV"]["ll"] - x["BASE"]["ll"] for x in g]
            print(f"   {cl:9s} kinds {len(ks):2d} | inside BASE {mean(x['BASE']['in'] for x in g):.3f} INV {mean(x['INV']['in'] for x in g):.3f}"
                  f" | outside BASE {mean(x['BASE']['out'] for x in g):.3f} BIG {mean(x['BIG']['out'] for x in g):.3f}"
                  f" INV {mean(x['INV']['out'] for x in g):.3f} ORC {mean(x['ORC']['out'] for x in g):.3f}"
                  f" | log loss BASE {mean(x['BASE']['ll'] for x in g):.2f} INV {mean(x['INV']['ll'] for x in g):.2f}"
                  f" | INV worse in {sum(d > 0 for d in dll)}, mean change {mean(dll):+.3f}, largest rise {max(dll):+.3f}"
                  f" | weight on adopted classes {mean(x['INV']['wad'] for x in g):.2f}")
    print()

    print("D. blind kinds within reach or near: form of the best adopted member against the best candidate's family")
    for n, k in bl:
        e = kept[k]
        if e["class"] not in ("term", "family", "near"):
            continue
        want = e.get("family_name") or e["term_member"]
        cells = []
        for m in modes:
            r = S[n][m]["right"].get(k) or []
            if not r:
                cells.append(f"{m}: nothing adopted")
                continue
            r0 = r[0]
            same = "same family" if r0["family"] == e.get("family_name") else "other family"
            cells.append(f"{m}: {r0['member']} ({r0['held_by']}, {same}, window {r0['window']:.3f}, box {r0['box']:.3f})")
        print(f"   {k:32s} {e['class']:7s} best candidate {e['term_member']} ({e['term']:.3f}), family {want} | " + " | ".join(cells))
    print()

    print("E. adoptions")
    for arm in ("INV", "NULL"):
        tot = srch = first = 0
        by = {"term": 0, "family": 0}
        for n in names:
            for m in modes:
                a = S[n][m]["arms"][arm]
                srch += a["searches"]
                for h in a["adopted"]:
                    tot += 1
                    by[h["kind"]] += 1
                    first += h["at"] == 100
        print(f"   {arm:4s} {tot} adopted in {srch} searches over {len(names) * len(modes)} stream-modes;"
              f" as a term {by['term']}, as a family {by['family']}; at the first search {first}")
    full = [(n, m, len(S[n][m]["arms"]["INV"]["classes"])) for n in names for m in modes]
    print(f"   most classes held at the end of a stream: {max(f[2] for f in full)} (limit 8);"
          f" stream-modes at 7 or more: {[(n, m) for n, m, c in full if c >= 7]}")
    print()

    print("F. seconds, summed over the 34 stream-modes (each part ran alone on one of four processes)")
    tot = {}
    for n in names:
        for m in modes:
            for arm, s in S[n][m]["sec"].items():
                tot[arm] = tot.get(arm, 0.0) + s
    print("   " + "; ".join(f"{a} {t:.0f}" for a, t in tot.items()))
    print(f"   INV over BASE {tot['INV'] / tot['BASE']:.0f} times; INV over BIG {tot['INV'] / tot['BIG']:.1f} times")
    print()

    print("G. is the price that of invention or of holding more classes? outside hit rate against BASE, lab-written streams other than INSIDE")
    lab = [(n, m) for n in names if n != "INSIDE" and cohort[n] is None for m in modes]
    for grp, label in (("language", "systems inside the language"), ("missing", "systems that miss a term")):
        gi = [S[n][m]["groups"][grp]["GIVEN"]["out"] - S[n][m]["groups"][grp]["BASE"]["out"] for n, m in lab]
        iv = [S[n][m]["groups"][grp]["INV"]["out"] - S[n][m]["groups"][grp]["BASE"]["out"] for n, m in lab]
        print(f"   {label:28s} n {len(lab)} | GIVEN minus BASE mean {mean(gi):+.3f} (least {min(gi):+.3f}) | INV minus BASE mean {mean(iv):+.3f} (least {min(iv):+.3f})"
              f" | INV below GIVEN in {sum(i < g for i, g in zip(iv, gi))}")
    for m in modes:
        g = S["BROAD"][m]["groups"]["smooth*"]
        print(f"   the quantity no candidate equals, {m}: BASE {g['BASE']['out']:.3f}, GIVEN {g['GIVEN']['out']:.3f}, INV {g['INV']['out']:.3f}, BIG {g['BIG']['out']:.3f};"
              f" log loss BASE {g['BASE']['ll']:.2f}, GIVEN {g['GIVEN']['ll']:.2f}, INV {g['INV']['ll']:.2f}")


if __name__ == "__main__":
    main(sys.argv[1])

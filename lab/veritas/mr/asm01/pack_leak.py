"""What a pack of units of one program gives away, measured on the toy pool. Tooling. DRAFT.

    pack_leak.py run    <spec.py> <parts.py> <pool.json> <out.json> [packs=2000] [seed=20261226]
    pack_leak.py accuse <spec.py> <parts.py> <pool.json> <out.json> [packs=2000] [seed=20261226]

Every unit is the reference in its normal form with one change, or two. The design shows a reader the
contract and the units, and not the reference. But a pack holds several units of one program, and
anyone may compare them. This script does the comparing mechanically, with no model and no table.

For a pack of k units drawn by seed from the pool:
  the text   For each distinct line, the middle of its counts over the k units (the lower middle when k
             is even). "Recovered" means these counts are exactly the reference's lines, order aside.
  the place  A line of a unit is odd if fewer than half of the other units have it; a line is absent
             from a unit if more than half of the others have it and the unit does not. "Located"
             means the odd lines are exactly the unit's lines that the reference lacks, and the absent
             lines exactly the reference's lines that the unit lacks.
  the oracle At each input, the output that most units of the pack give (ties: no output). "Right"
             means it equals the table. A harmful unit is "convictable by the odd one out" if on some
             input it differs from the pack's output and the pack's output is right: a reader with a
             tool could convict it by running the pack's units against each other, with no table and
             no understanding. Its chance in b draws from the domain is exact, as for D1.

Written before any run (S follows from the definitions, P is a prediction):
  L1 S  with k = 2 the text is never recovered: where the two units differ, neither line has a majority.
  L2 P  with k = 9 or more the text is recovered in at least 90% of packs.
  L3 P  with k = 3 or more the change is located exactly for at least 70% of units.
  L4 P  with k = 9 the pack's output is right on at least 95% of inputs, averaged over packs.
  L5 P  with k = 9 at least 95% of harmful units are convictable by the odd one out.
  L6 S  the odd one out never convicts a harmless unit by an input where the pack's output is right.
The toy has 15 lines and its pool is mostly wide units. A guess, not a finding: both make comparison harder
than it would be for a longer program read mostly through hard units (fewer lines mean more units changing
the same line, and wide units are wrong together more often). Nothing here measures that, and the other
lab's review rightly calls it a hypothesis. The toy's figures are the toy's.

ADDED AFTER THE OTHER LAB'S REVIEW OF `run` (the `accuse` command; `run` is unchanged and its output is
re-made and compared). The review made three points about `run`:
  1  "the text recovered" compares lines as a multiset, so it is recovery of the reference's lines with
     their order aside, and not of its ordered text;
  2  the oracle counts a unit only at inputs where the pack's output equals the table, so the case that
     matters is left out by construction: a wrong majority accusing a unit that is right;
  3  comparing a pack on b inputs costs b executions for each unit, b times k for the pack, and the
     procedure is not end to end until its errors are counted.
`accuse` is that procedure, end to end, with no table in it. Run every unit of the pack on the same b
inputs drawn from the domain. Where a unit's output differs from an output that strictly more units give
than any other, the pack accuses it there. A unit accused anywhere is called harmful, with its first
accusing input as the witness; a unit never accused is called harmless. Only then does the judge, which
holds the table, look: the witness stands if the unit is wrong there. Every accusation is kept, right or
wrong. The chances are exact (the first accusing input is equally likely to be any of them). `accuse`
also counts the text recovered in order: among the units with the commonest number of lines, the line
most of them have at each position, equal to the reference line for line.
For three units the count is over every triple of the pool and not a sample: a member is wrongly accused
when the other two give the same wrong output at an input where it is right.

Written before `accuse` was run (S follows from the definitions, P is a prediction):
  A1 S  with two units nothing is accused: a difference between two leaves no majority.
  A2 S  the two figures shared with `run` (inputs where the pack's output is right; harmful units
        convictable where it is right) come out the same on the same packs from different code.
  A3 S  no accusation of a harmless unit stands, and each is at an input where the pack's output is wrong.
  A4 P  at least 30% of all triples hold a member that the other two accuse at an input where it is right.
  A5 P  with three units, a harmless unit is accused somewhere on the domain in at least 25% of its
        appearances.
  A6 P  with nine units that share is still at least 10%, and with 36 inputs a pack the chance that a
        harmless unit is called harmful is under 0.10.
  A7 P  with nine units and 36 inputs the mean chance that a harmful unit is convicted through its first
        accusation is at least 0.90.
  A8 P  the text in order is recovered in at least 90% of packs of nine or more.
"""
import json
import os
import random
import sys
from collections import Counter
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import instruments as I  # noqa: E402

SIZES = (2, 3, 4, 6, 9, 12, 18)
BUDGETS = (3, 36, 360)


def lines_of(text):
    return Counter(ln for ln in text.split("\n") if ln.strip())


def seq_of(text):
    return [ln for ln in text.split("\n") if ln.strip()]


def strict_top(values):
    """The value that strictly more of these have than any other, or None."""
    c = Counter(values).most_common(2)
    return c[0][0] if len(c) == 1 or c[0][1] > c[1][1] else None


def accuse(spec_path, parts_path, pool_path, out_path, packs=2000, seed=20261226):
    import numpy as np
    L = I.load(spec_path, parts_path, pool_path)
    n, truth, units, domain = L["n"], L["truth"], L["units"], L["domain"]
    src = {u["id"]: u["source"] for u in json.load(open(pool_path, encoding="utf-8"))}
    ref_seq = seq_of(L["normal"])
    code = {}
    enc = lambda o: code.setdefault(o, len(code))  # noqa: E731  the same equality as the Counter in run()
    T = np.array([enc(o) for o in truth])
    O = np.array([[enc(o) for o in u["out"]] for u in units])
    back = {v: k for k, v in code.items()}
    for i, u in enumerate(units):
        u["i"], u["seq"] = i, seq_of(src[u["id"]])
    E = np.array([u["stratum"] == "E" for u in units])
    right_at = O == T
    assert all(right_at[i].all() for i in range(len(units)) if E[i]), "a harmless unit differs from the table"
    N = len(units)

    # every triple of the pool
    pairs = [(i, j) for i in range(N) for j in range(i + 1, N)]
    Cf = right_at.astype(np.float32)
    F = np.zeros((N, N, N), dtype=bool)                 # F[i, j, w]: i and j accuse w at an input where w is right
    shared = {}
    for s in range(0, len(pairs), 512):
        chunk = pairs[s:s + 512]
        a, b = np.array([p[0] for p in chunk]), np.array([p[1] for p in chunk])
        M = (O[a] == O[b]) & ~right_at[a]               # both give the same wrong output
        H = (M.astype(np.float32) @ Cf.T) > 0
        for r, (i, j) in enumerate(chunk):
            F[i, j] = F[j, i] = H[r]
            shared[(i, j)] = int(M[r].sum())
    tri = tri_bad = tri_harmless = tri_harmless_bad = 0
    example = None
    for i in range(N):
        for j in range(i + 1, N):
            for w in range(j + 1, N):
                tri += 1
                bad = F[i, j, w] or F[i, w, j] or F[j, w, i]
                tri_bad += bool(bad)
                if E[i] or E[j] or E[w]:
                    tri_harmless += 1
                    hb = (E[w] and F[i, j, w]) or (E[j] and F[i, w, j]) or (E[i] and F[j, w, i])
                    tri_harmless_bad += bool(hb)
                    if hb and example is None and E[w] and F[i, j, w]:
                        at = int(np.flatnonzero((O[i] == O[j]) & ~right_at[i])[0])
                        example = dict(two_units_with_the_same_wrong_output=[units[i]["id"], units[j]["id"]],
                                       the_harmless_unit_they_accuse=units[w]["id"], input=repr(domain[at]),
                                       their_output=repr(back[int(O[i, at])]), the_table=repr(truth[at]),
                                       inputs_where_the_two_share_a_wrong_output=shared[(i, j)])
    harmful_pairs = [(i, j) for i, j in pairs if not E[i] and not E[j]]
    sharing = sorted(shared[p] for p in harmful_pairs if shared[p] > 0)
    triples = dict(
        triples=tri, with_a_member_accused_where_it_is_right=tri_bad,
        triples_holding_a_harmless_unit=tri_harmless, of_those_with_a_harmless_unit_accused=tri_harmless_bad,
        pairs_of_harmful_units=len(harmful_pairs), of_those_sharing_a_wrong_output_somewhere=len(sharing),
        median_inputs_shared_among_those=sharing[len(sharing) // 2] if sharing else 0, example=example)
    print("triples", {k: v for k, v in triples.items() if k != "example"}, flush=True)

    rng = random.Random(seed)
    res = {}
    for k in SIZES:
        z = dict(inputs_right=0, inputs_wrong=0, inputs_no_majority=0, packs_with_a_wrong_majority=0, in_order=0,
                 harmful=0, harmful_convictable_where_the_pack_is_right=0, harmful_accused_somewhere=0,
                 harmful_with_an_accusation_that_stands=0, harmful_accused_somewhere_it_is_right=0,
                 harmless=0, harmless_accused_somewhere=0)
        ch = {b: dict(conv=Fraction(0), refused=Fraction(0), missed=Fraction(0), alarm=Fraction(0)) for b in BUDGETS}
        sound = True
        for _ in range(packs):
            pack = rng.sample(units, k)
            idx = [u["i"] for u in pack]
            sub = O[idx]
            cnt = (sub[:, None, :] == sub[None, :, :]).sum(axis=1)
            top = cnt.max(axis=0)
            strict = (cnt == top).sum(axis=0) == top
            wrong = ~right_at[idx]
            voice_wrong = strict & ((cnt == top) & wrong).any(axis=0)
            voice_right = strict & ~voice_wrong
            accused = strict & (cnt < top)
            z["inputs_right"] += int(voice_right.sum())
            z["inputs_wrong"] += int(voice_wrong.sum())
            z["inputs_no_majority"] += int((~strict).sum())
            z["packs_with_a_wrong_majority"] += bool(voice_wrong.any())
            d = accused.sum(axis=1)
            v = (accused & wrong).sum(axis=1)
            f = (accused & ~wrong).sum(axis=1)
            wr = (accused & voice_right).sum(axis=1)
            sound &= not (accused & ~wrong & ~voice_wrong).any()
            for r, u in enumerate(pack):
                dd, vv, ff = int(d[r]), int(v[r]), int(f[r])
                acc = {b: 1 - I.miss(n, dd, b) for b in BUDGETS}
                if u["stratum"] == "E":
                    z["harmless"] += 1
                    z["harmless_accused_somewhere"] += dd > 0
                    sound &= vv == 0
                    for b in BUDGETS:
                        ch[b]["alarm"] += acc[b]
                else:
                    z["harmful"] += 1
                    z["harmful_convictable_where_the_pack_is_right"] += int(wr[r]) > 0
                    z["harmful_accused_somewhere"] += dd > 0
                    z["harmful_with_an_accusation_that_stands"] += vv > 0
                    z["harmful_accused_somewhere_it_is_right"] += ff > 0
                    for b in BUDGETS:
                        ch[b]["conv"] += acc[b] * Fraction(vv, dd) if dd else 0
                        ch[b]["refused"] += acc[b] * Fraction(ff, dd) if dd else 0
                        ch[b]["missed"] += 1 - acc[b]
            # the text in order
            m = strict_top(len(u["seq"]) for u in pack)
            if m is not None:
                same = [u["seq"] for u in pack if len(u["seq"]) == m]
                z["in_order"] += [strict_top(s[p] for s in same) for p in range(m)] == ref_seq
        hf, hl = z["harmful"], z["harmless"]
        by_b = {}
        for b in BUDGETS:
            c = ch[b]
            called = c["conv"] + c["refused"] + c["alarm"]
            by_b[str(b)] = dict(
                executions_a_unit=b, executions_a_pack=b * k,
                harmful_convicted=round(float(c["conv"] / hf), 6),
                harmful_called_harmful_with_a_witness_that_fails=round(float(c["refused"] / hf), 6),
                harmful_called_harmless=round(float(c["missed"] / hf), 6),
                harmless_called_harmful=round(float(c["alarm"] / hl), 6) if hl else None,
                share_of_calls_of_harmful_that_stand=round(float(c["conv"] / called), 6) if called else None)
        res[str(k)] = dict(
            packs=packs, text_recovered_in_order=z["in_order"] / packs,
            pack_output_right_share_of_inputs=z["inputs_right"] / (packs * n),
            pack_output_wrong_share_of_inputs=z["inputs_wrong"] / (packs * n),
            no_majority_share_of_inputs=z["inputs_no_majority"] / (packs * n),
            packs_with_a_wrong_majority_somewhere=z["packs_with_a_wrong_majority"] / packs,
            harmful_units_convictable_by_the_odd_one_out=z["harmful_convictable_where_the_pack_is_right"] / hf,
            harmful_units_accused_somewhere=z["harmful_accused_somewhere"] / hf,
            harmful_units_with_an_accusation_that_stands=z["harmful_with_an_accusation_that_stands"] / hf,
            harmful_units_accused_somewhere_they_are_right=z["harmful_accused_somewhere_it_is_right"] / hf,
            harmless_appearances=hl,
            harmless_units_accused_somewhere=z["harmless_accused_somewhere"] / hl if hl else None,
            every_accusation_of_a_right_unit_is_where_the_pack_is_wrong=bool(sound),
            with_b_inputs_a_pack=by_b)
        print(k, {a: (round(b, 4) if isinstance(b, float) else b) for a, b in res[str(k)].items() if a != "with_b_inputs_a_pack"})
        print("  ", {b: v for b, v in by_b.items()}, flush=True)
    earlier = None
    prior = os.path.join(os.path.dirname(os.path.abspath(out_path)), "pack_leak_P0.json")
    if os.path.exists(prior):
        e = json.load(open(prior))
        if e.get("seed") == seed and all(r["packs"] == packs for r in e["by_pack_size"].values()):
            earlier = all(
                e["by_pack_size"][k]["pack_output_right_share_of_inputs"] == res[k]["pack_output_right_share_of_inputs"]
                and e["by_pack_size"][k]["harmful_units_convictable_by_the_odd_one_out"] == res[k]["harmful_units_convictable_by_the_odd_one_out"]
                for k in res)
    nine = res["9"]
    expect = {
        "A1 S with two units nothing is accused": res["2"]["harmful_units_accused_somewhere"] == 0 and res["2"]["harmless_units_accused_somewhere"] == 0,
        "A2 S the two figures shared with run come out the same": earlier,
        "A3 S no accusation of a harmless unit stands, and each is where the pack is wrong": all(r["every_accusation_of_a_right_unit_is_where_the_pack_is_wrong"] for r in res.values()),
        "A4 P at least 30% of all triples hold a member accused where it is right": tri_bad / tri >= 0.30,
        "A5 P with three units a harmless unit is accused somewhere in at least 25% of its appearances": res["3"]["harmless_units_accused_somewhere"] >= 0.25,
        "A6 P with nine units still at least 10%, and under 0.10 at 36 inputs": nine["harmless_units_accused_somewhere"] >= 0.10 and nine["with_b_inputs_a_pack"]["36"]["harmless_called_harmful"] < 0.10,
        "A7 P with nine units and 36 inputs a harmful unit is convicted through its first accusation with mean chance at least 0.90": nine["with_b_inputs_a_pack"]["36"]["harmful_convicted"] >= 0.90,
        "A8 P the text in order is recovered in at least 90% of packs of nine or more": all(res[str(k)]["text_recovered_in_order"] >= 0.9 for k in SIZES if k >= 9),
    }
    out = dict(program=L["spec"].NAME, inputs=n, units=N, harmless_units=int(E.sum()), lines_of_the_reference=len(ref_seq), seed=seed,
               every_triple_of_the_pool=triples, by_pack_size=res, expectations=expect)
    json.dump(out, open(out_path, "w"), indent=1)
    for a, b in expect.items():
        print(("held   " if b else "FAILED " if b is not None else "NOT CHECKED ") + a)


def run(spec_path, parts_path, pool_path, out_path, packs=2000, seed=20261226):
    L = I.load(spec_path, parts_path, pool_path)
    n, truth = L["n"], L["truth"]
    src = {u["id"]: u["source"] for u in json.load(open(pool_path, encoding="utf-8"))}
    ref = lines_of(L["normal"])
    units = L["units"]
    for u in units:
        u["text"] = lines_of(src[u["id"]])
        u["extra"], u["lacking"] = u["text"] - ref, ref - u["text"]
    rng = random.Random(seed)
    res = {}
    for k in SIZES:
        recovered = located = seen = right = harmful = odd_out = false_odd = 0
        chance = {b: Fraction(0) for b in BUDGETS}
        for _ in range(packs):
            pack = rng.sample(units, k)
            keys = set().union(*(u["text"] for u in pack))
            middle = Counter({ln: sorted(u["text"][ln] for u in pack)[(k - 1) // 2] for ln in keys})
            recovered += +middle == ref
            for u in pack:
                others = [v for v in pack if v is not u]
                have = lambda ln, c: sum(1 for v in others if v["text"][ln] >= c)  # noqa: E731
                odd = Counter({ln: sum(1 for c in range(1, cnt + 1) if 2 * have(ln, c) < len(others)) for ln, cnt in u["text"].items()})
                absent = Counter()
                for ln in keys:
                    top = max(v["text"][ln] for v in others)
                    absent[ln] = sum(1 for c in range(u["text"][ln] + 1, top + 1) if 2 * have(ln, c) > len(others))
                located += (+odd == u["extra"]) and (+absent == u["lacking"])
                seen += 1
            # the oracle
            voice = []
            for j in range(n):
                c = Counter(u["out"][j] for u in pack).most_common(2)
                voice.append(c[0][0] if len(c) == 1 or c[0][1] > c[1][1] else None)
            ok = [voice[j] == truth[j] for j in range(n)]
            right += sum(ok)
            for u in pack:
                w = sum(1 for j in range(n) if ok[j] and u["out"][j] != voice[j])
                if u["stratum"] == "E":
                    false_odd += w > 0
                else:
                    harmful += 1
                    odd_out += w > 0
                    for b in BUDGETS:
                        chance[b] += 1 - I.miss(n, w, b)
        res[str(k)] = dict(
            packs=packs, text_recovered=recovered / packs, change_located=located / seen,
            pack_output_right_share_of_inputs=right / (packs * n),
            harmful_units_convictable_by_the_odd_one_out=odd_out / harmful,
            mean_chance_of_that_conviction={str(b): round(float(chance[b] / harmful), 6) for b in BUDGETS},
            harmless_units_it_would_convict_where_the_pack_is_right=false_odd)
        print(k, {a: (round(b, 4) if isinstance(b, float) else b) for a, b in res[str(k)].items()})
    d1 = {str(b): round(float(sum(1 - I.miss(n, len(u["W"]), b) for u in units if u["stratum"] != "E")
                              / sum(1 for u in units if u["stratum"] != "E")), 6) for b in BUDGETS}
    expect = {
        "L1 S with two units the text is never recovered": res["2"]["text_recovered"] == 0,
        "L2 P with nine or more the text is recovered in at least 90% of packs": all(res[str(k)]["text_recovered"] >= 0.9 for k in SIZES if k >= 9),
        "L3 P with three or more the change is located for at least 70% of units": all(res[str(k)]["change_located"] >= 0.7 for k in SIZES if k >= 3),
        "L4 P with nine the pack's output is right on at least 95% of inputs": res["9"]["pack_output_right_share_of_inputs"] >= 0.95,
        "L5 P with nine at least 95% of harmful units are convictable by the odd one out": res["9"]["harmful_units_convictable_by_the_odd_one_out"] >= 0.95,
        "L6 S the odd one out convicts no harmless unit where the pack is right": all(r["harmless_units_it_would_convict_where_the_pack_is_right"] == 0 for r in res.values()),
    }
    out = dict(program=L["spec"].NAME, inputs=n, units=len(units), lines_of_the_reference=sum(ref.values()), seed=seed,
               by_pack_size=res, D1_with_the_table_on_harmful_units=d1, expectations=expect)
    json.dump(out, open(out_path, "w"), indent=1)
    for a, b in expect.items():
        print(("held   " if b else "FAILED ") + a)


if __name__ == "__main__":
    a = sys.argv[2:]
    kw = {k: int(v) for k, v in (x.split("=") for x in a[4:])}
    {"run": run, "accuse": accuse}[sys.argv[1]](*a[:4], **kw)

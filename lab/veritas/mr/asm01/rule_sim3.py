#!/usr/bin/env python3
"""ASM-01 design check 3: the checks of section 9.3, run on analysis.py.

SYNTHETIC. No benchmark, no program under test, no reader and no result of
any study is used. rule_sim2.py and its outputs stay as they were.

Why this exists. The other lab pointed out that the procedure described in
section 9.2 and the procedure rule_sim2.py simulated were not the same
thing: one step existed in the text only. analysis.py now holds the whole
procedure as one module (a draft, not frozen), and this script runs the
earlier worlds through that module and nothing else. Differences from
rule_sim2.py, the first three of them the design's own wording:
  - units are resampled within program AND within core or extension
    (rule_sim2.py: within program only). Packs alternate between core and
    extension inside each program;
  - both levels come from the same resamples, with the label of 9.1;
  - the headline rule is reported under that name (rule_sim2.py: "comp");
  - the rule for a tie in the choice of the stronger member is an argument.
    "first" is what rule_sim2.py did; "mean" is the proposal;
  - a wrong claim about the sign is counted on both sides (see ZERO_BAND).

Usage
  rule_sim3.py same      the module's pieces give the same numbers as
                         rule_sim2.py's on random inputs; and a resample
                         computed by weights equals the same resample
                         written out as data and scored afresh
  rule_sim3.py strata    exact, no sampling: the exact interval for a share
                         when programs differ in their true rates
  rule_sim3.py run F P K ties [delta=0.05] [reps=400] [B=1000] [BL=300] [seed=20261213]
                         K = units per pack; ties = first or mean (see
                         analysis.py). Output: rule_sim3_F{F}_P{P}_K{K}_{ties}.json
  rule_sim3.py table     the saved runs beside rule_sim2.py's, as the tables
                         of section 9.3. Output: rule_sim3_table.json
"""
import itertools
import json
import math
import sys

import numpy as np

import analysis
import rule_sim2 as old


def halves(prog, pack):
    """Packs alternate between core (0) and extension (1) inside a program."""
    half = np.zeros(prog.size, dtype=int)
    for p in np.unique(prog):
        for j, g in enumerate(np.unique(pack[prog == p])):
            half[pack == g] = j % 2
    return half


def same():
    rng = np.random.default_rng(7)
    worst = 0.0
    for trial in range(200):
        F, P, K = int(rng.integers(2, 7)), int(rng.integers(2, 4)), int(rng.choice((10, 14)))
        base = list(old.BASE.values())[trial % len(old.BASE)]
        X, prog, pack = old.gen(rng, 84, F, P, K, base)
        rec, e = old.parts(X)
        st = analysis.H1(X, list(range(F)), prog, "first")
        keep = pack != int(rng.integers(0, pack.max() + 1))
        for kp in (None, keep):
            worst = max(worst, float(np.abs(st.scores(kp) - old.unit_scores(rec, e, prog, P, kp)).max()))
        W = old.unit_weights(rng, prog, P, 50)
        worst = max(worst, float(np.abs(st.boot(W) - old.boot(W, rec, e, prog, P)).max()))
        d = st.scores()
        for al in analysis.LEVELS:
            a = analysis.nearly_constant(d, -0.1, 0.1, al, analysis.H1.lo, analysis.H1.hi)
            b = old.guard(d, -0.1, 0.1, al, old.LO, old.HI)
            worst = max(worst, abs(a[0] - b[0]), abs(a[1] - b[1]))
    for m, n, al in itertools.product((0, 1, 4, 30, 83), (60, 84), analysis.LEVELS):
        worst = max(worst, abs(analysis.cp_upper(m, n, al) - old.cp_upper(m, n, al)))
    assert (analysis.H1.lo, analysis.H1.hi) == (old.LO, old.HI)
    print(f"same: 200 random worlds; largest difference between the module and rule_sim2.py: {worst:.2e}")
    assert worst < 1e-12
    # A resample, written out as data: each unit repeated as often as it was drawn, and the statistic
    # computed afresh on that. The module's weighted shortcut must give the same number under either rule.
    worst2 = 0.0
    for trial in range(60):
        F, P, K = int(rng.integers(2, 7)), int(rng.integers(2, 4)), int(rng.choice((10, 14)))
        base = list(old.BASE.values())[trial % len(old.BASE)]
        X, prog, pack = old.gen(rng, 84, F, P, K, base)
        _, strata = np.unique(np.stack([prog, halves(prog, pack)]), axis=1, return_inverse=True)
        W = analysis.unit_weights(rng, np.asarray(strata).ravel(), 20, np.ones(84, bool))
        for ties in ("first", "mean"):
            est = analysis.H1(X, list(range(F)), prog, ties).boot(W)
            for b in range(W.shape[0]):
                idx = np.repeat(np.arange(84), W[b].astype(int))
                direct = analysis.H1(X[:, :, idx], list(range(F)), prog[idx], ties).scores().mean()
                worst2 = max(worst2, abs(float(est[b]) - float(direct)))
    print(f"same: 60 worlds x 20 resamples x 2 rules for ties; largest difference between a resample computed by "
          f"weights and the same resample written out as data: {worst2:.2e}")
    assert worst2 < 1e-12
    return worst


def strata():
    """A score that is 0 or 1. Units within a program are independent with
    that program's rate; programs differ. Target: the mean rate over units.
    Exact chance that each end of the exact interval is on the wrong side."""
    grid = (0.01, 0.03, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.9, 0.97)
    out = {}
    for sizes in ((42, 42), (28, 28, 28)):
        n = sum(sizes)
        for al in analysis.LEVELS:
            iv = [analysis.exact_share_interval(k, n, al) for k in range(n + 1)]
            worst = dict(equal=(0.0, None), unequal=(0.0, None))
            for rates in itertools.product(grid, repeat=len(sizes)):
                f = np.array([1.0])
                for m, r in zip(sizes, rates):
                    f = np.convolve(f, [math.comb(m, j) * r ** j * (1 - r) ** (m - j) for j in range(m + 1)])
                mu = sum(m * r for m, r in zip(sizes, rates)) / n
                miss = max(sum(v for k, v in enumerate(f) if iv[k][1] < mu - 1e-12),
                           sum(v for k, v in enumerate(f) if iv[k][0] > mu + 1e-12))
                kind = "equal" if len(set(rates)) == 1 else "unequal"
                if miss > worst[kind][0]:
                    worst[kind] = (float(miss), rates)
            key = f"{len(sizes)} programs of {sizes[0]} | nominal {al}"
            out[key] = {k: dict(worst_tail=round(v[0], 4), at_rates=v[1]) for k, v in worst.items()}
            print(f"strata: {key}: worst tail with equal rates {worst['equal'][0]:.4f}, "
                  f"with unequal rates {worst['unequal'][0]:.4f} at {worst['unequal'][1]}")
    json.dump(dict(note="exact; no sampling; rates on a grid of ten values per program", results=out),
              open("rule_sim3_strata.json", "w"), indent=1)


RULES = ("unit5", "unit25", "headline")
# In the world with re-run noise only the true value is zero: the two members
# of a pair are exchangeable and every call is disturbed alike. The estimate
# of it from 3,000 samples comes out within 0.001 of zero with either sign,
# and rule_sim2.py let that sign decide which claim counted as wrong, and
# counted "above the floor" only. Here a true value estimated within
# ZERO_BAND of zero is taken as zero, and either claim about the sign is
# then wrong. Every other cell has a true value at least 0.009 from zero.
ZERO_BAND = 0.002


def run(a):
    F, P, K, ties = int(a[0]), int(a[1]), int(a[2]), a[3]
    delta = float(a[4]) if len(a) > 4 else 0.05
    reps = int(a[5]) if len(a) > 5 else 400
    B = int(a[6]) if len(a) > 6 else 1000
    BL = int(a[7]) if len(a) > 7 else 300
    seed = int(a[8]) if len(a) > 8 else 20261213
    n = 84
    lead, check = analysis.LEVELS
    rng = np.random.default_rng(seed)
    out = {}
    for bname, base in old.BASE.items():
        for sname, shock in old.SHOCKS.items():
            sc = dict(base, **shock)
            t_n = float(np.mean([analysis.H1(X, list(range(F)), pg, ties).scores().mean()
                                 for X, pg, _ in (old.gen(rng, n, F, P, K, sc) for _ in range(3000))]))
            c = {f"tail_{s}_{al}": 0 for s in ("L", "U") for al in analysis.LEVELS}
            for k in RULES:
                c.update({"sup_" + k: 0, "ref_" + k: 0, "sign_" + k: 0, "below_" + k: 0, "wrong_" + k: 0,
                          "wrong_sign_" + k: 0})
            zero = abs(t_n) < ZERO_BAND
            c.update(label_survives=0, label_5_only=0, vetoed=0)
            packs = 0
            for _ in range(reps):
                X, prog, pack = old.gen(rng, n, F, P, K, sc)
                r = analysis.decide(analysis.H1(X, list(range(F)), prog, ties), prog, halves(prog, pack), pack,
                                    rng, delta, B=B, B_pack=B, B_left_out=BL)
                packs = r["packs"]
                for al in analysis.LEVELS:
                    c[f"tail_L_{al}"] += r["interval"][al][0] > t_n
                    c[f"tail_U_{al}"] += r["interval"][al][1] < t_n
                got = dict(unit5=(r["unit_verdict"][lead], r["unit_sign"][lead]),
                           unit25=(r["unit_verdict"][check], r["unit_sign"][check]),
                           headline=(r["headline"], r["headline_sign"]))
                for k, (v, s) in got.items():
                    c["sup_" + k] += v == 1
                    c["ref_" + k] += v == -1
                    c["sign_" + k] += s == 1
                    c["below_" + k] += s == -1
                    c["wrong_" + k] += (v == 1 and t_n < delta) or (v == -1 and t_n > delta)
                    c["wrong_sign_" + k] += (s == 1 and (zero or t_n < 0)) or (s == -1 and (zero or t_n > 0))
                c["label_survives"] += r["label"].startswith("survives")
                c["label_5_only"] += r["label"] == "at 5% only"
                c["vetoed"] += r["unit_verdict"][lead] != 0 and r["headline"] == 0
            row = {k: round(v / reps, 3) for k, v in c.items()}
            key = f"{bname} | {sname}"
            out[key] = dict(true_at_n=round(t_n, 4), true_value_taken_as_zero=bool(zero), packs=packs, **row)
            print(f"{key:86s} T={t_n:+.3f} G={packs:2d} tails 5% {row[f'tail_L_{lead}']:.3f}/{row[f'tail_U_{lead}']:.3f}"
                  f" 2.5% {row[f'tail_L_{check}']:.3f}/{row[f'tail_U_{check}']:.3f} | "
                  + " | ".join(f"{k}: sup {row['sup_' + k]:.2f} ref {row['ref_' + k]:.2f} wrong {row['wrong_' + k]:.3f}"
                               f" >0 {row['sign_' + k]:.2f} wrong {row['wrong_sign_' + k]:.3f}" for k in RULES)
                  + f" | vetoed {row['vetoed']:.2f}", flush=True)
    json.dump(dict(F=F, P=P, K=K, ties=ties, n=n, levels=list(analysis.LEVELS), delta=delta, reps=reps, B=B, BL=BL,
                   seed=seed, results=out), open(f"rule_sim3_F{F}_P{P}_K{K}_{ties}.json", "w"), indent=1)


LAYOUTS = ((4, 2, 10), (6, 3, 10), (4, 2, 14))
POWER = (("null, re-run noise only", "ref", "0.00, refuted"), ("pure rank, nested", "ref", "-0.02, refuted"),
         ("25% family-specific", "sign", "0.04, shown above the floor"),
         ("45% family-specific", "sign", "0.08, shown above the floor"),
         ("70% family-specific", "sup", "0.12, supported"))


def table():
    """Nothing is computed here but maxima over the thirty cells of each
    saved run. 'before' is rule_sim2.py; 'first' and 'mean' are this
    script's runs on the module under each rule for ties."""
    out = {}
    cols = ("before", "first", "mean")
    for F, P, K in LAYOUTS:
        new = {t: json.load(open(f"rule_sim3_F{F}_P{P}_K{K}_{t}.json"))["results"] for t in ("first", "mean")}
        b5 = json.load(open(f"rule_sim2_F{F}_P{P}_K{K}.json"))["results"]
        b25 = json.load(open(f"rule_sim2_F{F}_P{P}_K{K}_a025.json"))["results"]
        assert set(new["first"]) == set(new["mean"]) == set(b5) == set(b25) and len(b5) == 30
        packs = next(iter(new["first"].values()))["packs"]
        name = f"{F} vendors, {P} programs, {packs} packs"
        mx = lambda d, *ks: max(v[k] for v in d.values() for k in ks)

        def row(before, *keys):
            return dict(before=before, **{t: mx(new[t], *keys) for t in new})
        worst = {
            "one end on the wrong side, 5%": row(mx(b5, "guarded_L", "guarded_U"), "tail_L_0.05", "tail_U_0.05"),
            "one end on the wrong side, nominal 2.5%": row(mx(b25, "guarded_L", "guarded_U"), "tail_L_0.025", "tail_U_0.025"),
            "wrong verdict, unit rule at 5%": row(mx(b5, "wrong_unit"), "wrong_unit5"),
            "wrong verdict, unit rule at nominal 2.5%": row(mx(b25, "wrong_unit"), "wrong_unit25"),
            "wrong verdict, headline": row(mx(b5, "wrong_comp"), "wrong_headline"),
        }
        # rule_sim2.py counted one side only (see ZERO_BAND), so it has no comparable figure
        wrong_sign = {k: {t: mx(new[t], "wrong_sign_" + r) for t in new}
                      for k, r in (("unit rule at 5%", "unit5"), ("unit rule at nominal 2.5%", "unit25"), ("headline", "headline"))}
        power = {}
        for world, what, label in POWER:
            k = f"{world} | no shock"
            power[label] = dict(true_value={t: new[t][k]["true_at_n"] for t in new},
                                before=[b5[k][what + "_unit"], b25[k][what + "_unit"], b5[k][what + "_comp"]],
                                **{t: [new[t][k][what + "_unit5"], new[t][k][what + "_unit25"], new[t][k][what + "_headline"]]
                                   for t in new})
        loss = {c: round(float(max(1 - v[c][2] / v[c][0] for v in power.values())), 3) for c in cols}
        vet = {t: [v["vetoed"] for v in new[t].values()] for t in new}
        only5 = {t: [v["label_5_only"] for v in new[t].values()] for t in new}
        out[name] = dict(worst_of_thirty_cells=worst, wrong_sign_worst_of_thirty_cells=wrong_sign, power_no_disturbance=power,
                         largest_share_of_power_lost_to_the_headline_rule=loss,
                         share_of_runs_vetoed={t: dict(smallest=min(v), largest=max(v)) for t, v in vet.items()},
                         share_of_runs_labelled_at_5_only={t: dict(smallest=min(v), largest=max(v)) for t, v in only5.items()})
        print(f"\n{name}")
        for k, v in worst.items():
            print(f"  {k:44s} " + "   ".join(f"{c} {v[c]:.3f}" for c in cols))
        for k, v in wrong_sign.items():
            print(f"  wrong sign, {k:31s} " + "   ".join(f"{t} {v[t]:.3f}" for t in v))
        for k, v in power.items():
            print(f"  {k:30s} " + "   ".join(f"{c} " + " / ".join(f"{x:.2f}" for x in v[c]) for c in cols)
                  + f"   (true value {v['true_value']['first']:+.3f} / {v['true_value']['mean']:+.3f})")
        print("  largest share of power lost to the headline rule, over the five rows: "
              + "   ".join(f"{c} {loss[c]:.2f}" for c in cols))
        for t in new:
            print(f"  {t}: runs vetoed {min(vet[t]):.2f} to {max(vet[t]):.2f};  labelled 'at 5% only' "
                  f"{min(only5[t]):.2f} to {max(only5[t]):.2f}")
    json.dump(dict(note="maxima over thirty cells per layout; 400 runs per cell; power triples are unit rule at 5% / "
                        "unit rule at nominal 2.5% / headline; 'before' is rule_sim2.py, 'first' and 'mean' are the "
                        "module under each rule for ties", results=out), open("rule_sim3_table.json", "w"), indent=1)


def main():
    a = sys.argv[1:]
    if a[0] == "same":
        same()
    elif a[0] == "strata":
        strata()
    elif a[0] == "table":
        table()
    else:
        run(a[1:])


if __name__ == "__main__":
    main()

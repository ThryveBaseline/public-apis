#!/usr/bin/env python3
"""ASM-01 design check: where reads are best spent for H1.

SYNTHETIC. No benchmark, no program under test, no reader and no result of
any study is used. analysis.py, rule_sim2.py, rule_sim3.py and their outputs
stay as they were.

Why this exists. rule_sim3.py cover showed what it costs H1 when some
participants read only the core: with two of four skipping, the pooled
interval was 1.3 to 1.7 times as wide as with everyone reading. Skipping
saves reads. The same reads can be saved another way: a smaller sample that
everyone reads. This script runs that alternative through the same module,
in the same thirty worlds, with everyone reading every unit, at a number of
units n that is an argument. With four participants, 63 units read by all
cost what 84 units cost when two participants skip half of them (252
participant-units), and 42 units read by all are the core alone (168).

Written before the runs, from widths already in hand (so not a blind
prediction): an interval scales roughly with one over the square root of
the number of units, so 63 common units should give about 1.15 times the
width of 84, and 42 about 1.41 times. If that holds, the ragged design buys
nothing over its own core, and a common sample of 63 beats it at equal
reads. The runs can show otherwise.

Usage
  reads_sim.py run F P K n [reps=400] [B=1000] [BL=300] [seed=20261214]
        K = units per pack. Everyone reads everything; ties by the mean
        rule; both pack rules (as written, and the candidate that resamples
        packs within program and half). Output: reads_sim_F{F}_P{P}_K{K}_n{n}.json
  reads_sim.py table
        the saved runs beside the saved cover runs of rule_sim3.py, per
        participant-unit read. Output: reads_sim_table.json
"""
import glob
import json
import sys

import numpy as np

import analysis
import rule_sim2 as old
from rule_sim3 import ZERO_BAND, halves

KINDS = ("unit5", "unit25", "headline", "headline_wh")
POWER = (("null, re-run noise only", "ref"), ("pure rank, nested", "ref"), ("25% family-specific", "sign"),
         ("45% family-specific", "sign"), ("70% family-specific", "sup"))


def run(a):
    F, P, K, n = (int(x) for x in a[:4])
    reps = int(a[4]) if len(a) > 4 else 400
    B = int(a[5]) if len(a) > 5 else 1000
    BL = int(a[6]) if len(a) > 6 else 300
    seed = int(a[7]) if len(a) > 7 else 20261214
    delta = 0.05
    lead, check = analysis.LEVELS
    vendor = list(range(F))
    rng = np.random.default_rng(seed)
    out = {}
    for bname, base in old.BASE.items():
        for sname, shock in old.SHOCKS.items():
            sc = dict(base, **shock)
            t_n = float(np.mean([analysis.H1(X, vendor, pg, "mean").scores().mean()
                                 for X, pg, _ in (old.gen(rng, n, F, P, K, sc) for _ in range(3000))]))
            zero = abs(t_n) < ZERO_BAND
            c = {f"tail_{s}_{al}": 0 for s in ("L", "U") for al in analysis.LEVELS}
            for k in KINDS:
                c.update({"sup_" + k: 0, "ref_" + k: 0, "sign_" + k: 0, "below_" + k: 0, "wrong_" + k: 0,
                          "wrong_sign_" + k: 0})
            c.update(vetoed=0, vetoed_wh=0)
            width = np.zeros(reps)
            packs = resampled = 0
            for i in range(reps):
                X, prog, pack = old.gen(rng, n, F, P, K, sc)
                r = analysis.decide(analysis.H1(X, vendor, prog, "mean"), prog, halves(prog, pack), pack, rng, delta,
                                    B=B, B_pack=B, B_left_out=BL, also_packs_within_half=True)
                assert not r["undefined"] and r["undefined_resamples"] == 0 and r["pack_resamples_undefined"] == 0
                packs, cand = r["packs"], r["candidate_packs_resampled_within_half"]
                resampled = cand is not None
                for al in analysis.LEVELS:
                    c[f"tail_L_{al}"] += r["interval"][al][0] > t_n
                    c[f"tail_U_{al}"] += r["interval"][al][1] < t_n
                width[i] = r["interval"][lead][1] - r["interval"][lead][0]
                # Under eight packs the candidate does not exist: packs are not resampled under either rule.
                hw = (cand["headline"], cand["headline_sign"]) if cand else (r["headline"], r["headline_sign"])
                got = dict(unit5=(r["unit_verdict"][lead], r["unit_sign"][lead]),
                           unit25=(r["unit_verdict"][check], r["unit_sign"][check]),
                           headline=(r["headline"], r["headline_sign"]), headline_wh=hw)
                for k, (v, s) in got.items():
                    c["sup_" + k] += v == 1
                    c["ref_" + k] += v == -1
                    c["sign_" + k] += s == 1
                    c["below_" + k] += s == -1
                    c["wrong_" + k] += (v == 1 and t_n < delta) or (v == -1 and t_n > delta)
                    c["wrong_sign_" + k] += (s == 1 and (zero or t_n < 0)) or (s == -1 and (zero or t_n > 0))
                c["vetoed"] += r["unit_verdict"][lead] != 0 and r["headline"] == 0
                c["vetoed_wh"] += r["unit_verdict"][lead] != 0 and hw[0] == 0
            row = {k: round(v / reps, 4) for k, v in c.items()}
            key = f"{bname} | {sname}"
            out[key] = dict(true_value=round(t_n, 4), true_value_taken_as_zero=bool(zero), packs=packs,
                            packs_are_resampled=bool(resampled), mean_width=round(float(width.mean()), 4), **row)
            print(f"{key:86s} T={t_n:+.4f} G={packs:2d} width {width.mean():.3f} tails {row[f'tail_L_{lead}']:.3f}/"
                  f"{row[f'tail_U_{lead}']:.3f} | "
                  + " | ".join(f"{k}: sup {row['sup_' + k]:.2f} ref {row['ref_' + k]:.2f} >0 {row['sign_' + k]:.2f} "
                               f"wrong {row['wrong_' + k]:.3f}/{row['wrong_sign_' + k]:.3f}" for k in KINDS), flush=True)
    json.dump(dict(F=F, P=P, K=K, n=n, participant_units_read=F * n, ties="mean", levels=list(analysis.LEVELS), delta=delta,
                   reps=reps, B=B, BL=BL, seed=seed, results=out),
              open(f"reads_sim_F{F}_P{P}_K{K}_n{n}.json", "w"), indent=1)


def table():
    """Every design beside the others, by the participant-units it reads."""
    rows = []
    for f in sorted(glob.glob("reads_sim_F*_n*.json")):
        d = json.load(open(f))
        r = d["results"]
        rows.append(dict(
            design=f"everyone reads {d['n']} units", file=f, F=d["F"], P=d["P"], units=d["n"],
            participant_units_read=d["participant_units_read"], packs=next(iter(r.values()))["packs"],
            packs_are_resampled=next(iter(r.values()))["packs_are_resampled"],
            width=[min(v["mean_width"] for v in r.values()), max(v["mean_width"] for v in r.values())],
            width_no_shock={w: r[w + " | no shock"]["mean_width"] for w, _ in POWER},
            power_unit5={w: r[w + " | no shock"][k + "_unit5"] for w, k in POWER},
            power_headline={w: r[w + " | no shock"][k + "_headline"] for w, k in POWER},
            power_headline_candidate={w: r[w + " | no shock"][k + "_headline_wh"] for w, k in POWER},
            worst_wrong_verdict=dict(unit5=max(v["wrong_unit5"] for v in r.values()),
                                     headline=max(v["wrong_headline"] for v in r.values()),
                                     headline_candidate=max(v["wrong_headline_wh"] for v in r.values())),
            worst_wrong_sign=dict(unit5=max(v["wrong_sign_unit5"] for v in r.values()),
                                  headline=max(v["wrong_sign_headline"] for v in r.values()),
                                  headline_candidate=max(v["wrong_sign_headline_wh"] for v in r.values())),
            worst_tail=max(max(v["tail_L_0.05"], v["tail_U_0.05"]) for v in r.values())))
    for f in sorted(glob.glob("rule_sim3_cover_F*.json")):
        d = json.load(open(f))
        r = d["results"]
        k = len(d["participants_that_skip_the_extension"])
        n, F = d["n"], d["F"]
        rows.append(dict(
            design=f"{k} of {F} skip the extension ({d['who']})", file=f, F=F, P=d["P"], units=n,
            participant_units_read=F * n - k * (n // 2), packs=None, packs_are_resampled=True,
            width=[min(v["mean_width_as_read"] for v in r.values()), max(v["mean_width_as_read"] for v in r.values())],
            width_no_shock={w: r[w + " | no shock"]["mean_width_as_read"] for w, _ in POWER},
            width_of_the_core_alone_no_shock={w: r[w + " | no shock"]["mean_width_core"] for w, _ in POWER},
            core_width_over_pooled_width=[min(v["mean_width_core"] / v["mean_width_as_read"] for v in r.values()),
                                          max(v["mean_width_core"] / v["mean_width_as_read"] for v in r.values())],
            power_unit5={w: r[w + " | no shock"][kk + "_unit5"] for w, kk in POWER},
            power_unit5_on_the_core_alone={w: r[w + " | no shock"]["core_" + kk] for w, kk in POWER},
            power_headline={w: r[w + " | no shock"][kk + "_headline"] for w, kk in POWER},
            power_headline_candidate={w: r[w + " | no shock"][kk + "_headline_wh"] for w, kk in POWER},
            worst_wrong_verdict=dict(unit5=max(v["wrong_unit5"] for v in r.values()),
                                     headline=max(v["wrong_headline"] for v in r.values()),
                                     headline_candidate=max(v["wrong_headline_wh"] for v in r.values())),
            worst_wrong_sign=dict(unit5=max(v["wrong_sign_unit5"] for v in r.values()),
                                  headline=max(v["wrong_sign_headline"] for v in r.values()),
                                  headline_candidate=max(v["wrong_sign_headline_wh"] for v in r.values())),
            worst_tail=max(max(v["tail_L_0.05"], v["tail_U_0.05"]) for v in r.values())))
    rows.sort(key=lambda x: (x["F"], x["participant_units_read"], x["design"]))
    for x in rows:
        pw = " ".join(f"{x['power_unit5'][w]:.2f}/{x['power_headline'][w]:.2f}/{x['power_headline_candidate'][w]:.2f}" for w, _ in POWER)
        print(f"F={x['F']} reads {x['participant_units_read']:4d}  {x['design']:44s} packs {str(x['packs']):>4s}  "
              f"width {x['width'][0]:.3f}-{x['width'][1]:.3f}  power unit/headline/candidate: {pw}")
    json.dump(dict(worlds=[w for w, _ in POWER], verdict_counted=[k for _, k in POWER], rows=rows),
              open("reads_sim_table.json", "w"), indent=1)


def main():
    a = sys.argv[1:]
    if a and a[0] == "run":
        run(a[1:])
    elif a and a[0] == "table":
        table()
    else:
        print(__doc__)


if __name__ == "__main__":
    main()

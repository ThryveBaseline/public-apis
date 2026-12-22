"""ARC-11 tables and verdicts. python3 -s score11.py <analysis.json>

Prints the tables of analyse11.py's output and the verdict on each registered expectation (PREREG.md section 5).
Means are over the three seeds; in part C, over all streams of all seeds, with the standard error over streams."""
import json
import sys

import numpy as np

R = json.load(open(sys.argv[1])); K = sorted(R)
mean = lambda f: float(np.mean([f(R[k]) for k in K]))
each = lambda f: [float(f(R[k])) for k in K]
rows = [row for k in K for row in R[k]["C"]["streams"]]


def cm(f):
    v = np.array([f(r) for r in rows], float); return float(v.mean()), float(v.std(ddof=1) / np.sqrt(len(v)))


def ms(f):
    m, s = cm(f); return f"{m:.4f} ±{s:.4f}"


def dm(f, g):
    v = np.array([f(r) - g(r) for r in rows], float); return float(v.mean()), float(v.std(ddof=1) / np.sqrt(len(v))), int((v > 0).sum())


def ds(f, g):
    m, s, p = dm(f, g); return f"{m:+.4f} ±{s:.4f} (positive in {p} of {len(rows)})"


COLS = ("ID", "NOVEL", "OUT", "TRI", "FAR", "NOVEL_after", "OUT_after", "OUT_after_grown", "OUT_after_pregrowth", "FIB_after", "SQR_after", "combined")
HEAD = ("ID", "NOVEL", "OUT", "TRI", "FAR", "NOV_aft", "OUT_aft", "O_grown", "O_pregr", "FIB_aft", "SQR_aft", "combined")
print("A. Every configuration runs. Excess log loss over the exact oracle, mean of 3 seeds")
print(f"{'system':<10}" + "".join(f"{c:>9}" for c in HEAD))
for n in ("G", "P", "T", "B", "GP_EQ", "GP_MEM", "GSPT_EQ", "GSPT_MEM"):
    print(f"{n:<10}" + "".join(f"{mean(lambda r: r['A'][n][c]):>9.3f}" for c in COLS))
print("   combined per seed  GP_EQ / GP_MEM:    ", [(round(a, 4), round(b, 4)) for a, b in zip(each(lambda r: r['A']['GP_EQ']['combined']), each(lambda r: r['A']['GP_MEM']['combined']))])
print("   combined per seed  GSPT_EQ / GSPT_MEM:", [(round(a, 4), round(b, 4)) for a, b in zip(each(lambda r: r['A']['GSPT_EQ']['combined']), each(lambda r: r['A']['GSPT_MEM']['combined']))])
pr = R[K[0]]['A']['GP_MEM']['prior_by_start_state']
print("   learned prior on G by the state a segment starts in (two configurations):",
      {s: round(mean(lambda r: r['A']['GP_MEM']['prior_by_start_state'][s][0]), 3) for s in pr},
      " segments:", {s: round(mean(lambda r: r['A']['GP_MEM']['segments_by_start_state'][s])) for s in pr})
for cn in ("reseed", "other_model"):
    print(f"   declared change of G ({cn}); log loss after it, all episodes / first 500:",
          {p: (round(mean(lambda r: r['A'][f'change_{cn}'][p]['post_all']), 4), round(mean(lambda r: r['A'][f'change_{cn}'][p]['post_first500']), 4)) for p in ("equal", "carry", "restart", "hedge")})

print("\nB. What a second configuration adds. Accuracy at positions 3..23, mean of 3 seeds")
acc = R[K[0]]['B']['accuracy']
print("   " + "  ".join(f"{n} {mean(lambda r: r['B']['accuracy'][n]):.3f}" for n in acc))
for sn in ("ID", "NOVEL", "OUT", "TRI", "FAR"):
    print(f"   {sn:<6}" + "  ".join(f"{n} {mean(lambda r: r['B']['by_set'][sn][n]):.3f}" for n in R[K[0]]['B']['by_set'][sn]))
print(f"   where G is wrong: P right {mean(lambda r: r['B']['P_right_given_G_wrong']):.3f}, T right {mean(lambda r: r['B']['T_right_given_G_wrong']):.3f}, "
      f"oracle right {mean(lambda r: r['B']['oracle_right_given_G_wrong']):.3f}   (a blind guess: 1/7 = 0.143)")
print("   state  share      G      P      T oracle | where G is wrong: count, P right, T right, oracle right")
for s in map(str, range(6)):
    f = lambda key: mean(lambda r: r['B']['by_state'][s][key])
    print(f"   {s:>5}" + "".join(f"{f(c):>7.3f}" for c in ("share", "G", "P", "T", "oracle")) + f" | {f('n_G_wrong'):>8.0f}" +
          "".join(f"{f(c):>7.3f}" for c in ("P_right_given_G_wrong", "T_right_given_G_wrong", "oracle_right_given_G_wrong")))

print(f"\nC. One configuration answers. {len(rows)} streams")
print("   always one configuration: " + "  ".join(f"{x} {ms(lambda r: r['always'][x])}" for x in rows[0]['always']))
print("   best configuration per state, chosen with hindsight:", ms(lambda r: r['best_arm_per_state_hindsight']))
for n, label in (("thompson_state", "learned, with the announced state"), ("thompson_no_state", "learned, without it")):
    print(f"   {label}: all {ms(lambda r: r[n]['all'])}; first 1000 {ms(lambda r: r[n]['first_1000'])}; second half {ms(lambda r: r[n]['second_half'])}; "
          f"shares G/T/P {np.round(np.mean([r[n]['share_by_arm'] for r in rows], 0), 3).tolist()}")
ab = lambda key: ms(lambda r: r['abstention'][key])
print(f"   with a floor of 0.5 (second half): answers {ab('coverage')}; accuracy on answered {ab('selective_accuracy')}; G always {ab('G_always')}")
print("      share withheld by state:", np.round(np.mean([r['abstention']['abstained_by_state'] for r in rows], 0), 3).tolist(), "; G's accuracy on the withheld:", ab('accuracy_of_G_on_abstained'))
print(f"      at the same coverage: G by its own confidence {ab('G_own_confidence_same_coverage')}; the G-P mixture by its confidence {ab('GP_mixture_confidence_same_coverage')}")
print(f"      G answers only where P agrees: answers {ms(lambda r: r['abstention']['G_P_agree']['coverage'])}; accuracy {ms(lambda r: r['abstention']['G_P_agree']['selective_accuracy'])}; "
      f"G by its own confidence at that coverage {ms(lambda r: r['abstention']['G_P_agree']['G_own_confidence_same_coverage'])}")
print(f"      16x plain model: always {ab('B_always')}; by its own confidence at the controller's coverage {ab('B_own_confidence_same_coverage')}")
print("   acceptance after G has run (second half): answers / accuracy on answered / G by its own confidence at that coverage / difference")
for key in rows[0]['acceptance']:
    g = lambda f: ms(lambda r: r['acceptance'][key][f])
    print(f"      {key:<36} {g('coverage')}   {g('selective_accuracy')}   {g('G_own_confidence_same_coverage')}   "
          f"{ds(lambda r: r['acceptance'][key]['selective_accuracy'], lambda r: r['acceptance'][key]['G_own_confidence_same_coverage'])}")
for cn, label in (("outage", "G loses its tool"), ("reseed", "G is replaced by the same model from another seed")):
    print(f"   declared change at question 5000: {label}. Accuracy after it")
    for pol in ("hindsight", "carry", "restart", "hedge"):
        print(f"      {pol:<10}" + "  ".join(f"{w.replace('_', ' ')}: {ms(lambda r: r['change'][cn][pol][w])}" for w in ("first_250", "first_1000", "all")) +
              ("" if pol == "hindsight" else f"  share of G in the first 250: {ms(lambda r: r['change'][cn][pol]['share_G_first_250'])}"))
    for a, b in (("hedge", "carry"), ("hedge", "restart"), ("restart", "carry")):
        print(f"      {a} minus {b}, first 250: {ds(lambda r: r['change'][cn][a]['first_250'], lambda r: r['change'][cn][b]['first_250'])}")

# ------------------------------------------------------------------ verdicts
V = []
def verdict(name, cond, note):
    V.append(bool(cond)); print(f"{'HELD  ' if cond else 'FAILED'} {name}: {note}")
print("\nExpectations")
A_ = lambda sysn, col: each(lambda r: r['A'][sysn][col])
d1 = [m - e for m, e in zip(A_("GP_MEM", "combined"), A_("GP_EQ", "combined"))]
verdict("H1", all(-0.015 < v < 0 for v in d1), f"GP_MEM minus GP_EQ, combined, per seed {np.round(d1, 4).tolist()} (each below 0 and above -0.015)")
g2 = mean(lambda r: r['A']['GP_MEM']['OUT_after_grown'] - r['A']['GP_EQ']['OUT_after_grown']); f2 = mean(lambda r: r['A']['GP_MEM']['FAR'] - r['A']['GP_EQ']['FAR'])
verdict("H2", g2 <= -0.04 and f2 >= 0.005, f"memory minus equal: OUT_after_grown {g2:+.3f} (at most -0.04), FAR {f2:+.3f} (at least +0.005)")
d3 = [e - m for m, e in zip(A_("GSPT_MEM", "combined"), A_("GSPT_EQ", "combined"))]
verdict("H3", all(v >= 0.006 for v in d3) and all(v > -w for v, w in zip(d3, d1)),
        f"four configurations, equal minus memory, per seed {np.round(d3, 4).tolist()} (each at least 0.006 and more than with two: {np.round([-w for w in d1], 4).tolist()})")
ps = [mean(lambda r: r['B']['by_state'][s]['P_right_given_G_wrong']) for s in map(str, range(6))]; pa = mean(lambda r: r['B']['P_right_given_G_wrong'])
verdict("H4", max(ps) <= 1 / 6 and pa <= 0.150, f"P right where G is wrong: by state {np.round(ps, 3).tolist()} (each at most 0.167), overall {pa:.3f} (at most 0.150)")
da = each(lambda r: r['B']['accuracy']['GP_mixture'] - r['B']['accuracy']['G']); dl = [g - e for g, e in zip(A_("G", "combined"), A_("GP_EQ", "combined"))]
verdict("H5", all(abs(v) <= 0.005 for v in da) and all(v >= 0.15 for v in dl),
        f"mixture minus G: accuracy per seed {np.round(da, 4).tolist()} (each within 0.005); log loss gain per seed {np.round(dl, 3).tolist()} (each at least 0.15)")
m6, s6, _ = dm(lambda r: r['thompson_state']['all'], lambda r: r['always']['G']); m6b, s6b, p6b = dm(lambda r: r['thompson_state']['second_half'], lambda r: r['thompson_no_state']['second_half'])
verdict("H6", abs(m6) <= 0.005 and m6b >= 0.002, f"learned choice minus always G {m6:+.4f} ±{s6:.4f} (within 0.005); with state minus without, second half {m6b:+.4f} ±{s6b:.4f} (at least +0.002)")
abst = np.mean([r['abstention']['abstained_by_state'] for r in rows], 0); m7, s7, _ = dm(lambda r: r['abstention']['selective_accuracy'], lambda r: r['abstention']['G_own_confidence_same_coverage'])
verdict("H7", abst[5] >= 0.85 and abst[:5].max() <= 0.02 and m7 >= -0.003,
        f"withheld in state 5 {abst[5]:.3f} (at least 0.85), elsewhere at most {abst[:5].max():.3f} (at most 0.02); minus G's own confidence {m7:+.4f} ±{s7:.4f} (at least -0.003)")
acd = lambda key: dm(lambda r: r['acceptance'][key]['selective_accuracy'], lambda r: r['acceptance'][key]['G_own_confidence_same_coverage'])
m8a, s8a, _ = acd("tool_state_and_confidence_floor0.8"); m8b, s8b, _ = acd("tool_state_floor0.8")
verdict("H8", m8a >= -0.015 and m8b <= -0.05, f"acceptance at 0.8 minus G's own confidence: tool state with confidence band {m8a:+.4f} ±{s8a:.4f} (at least -0.015); tool state alone {m8b:+.4f} ±{s8b:.4f} (at most -0.05)")
ch = lambda cn, a, b: dm(lambda r: r['change'][cn][a]['first_250'], lambda r: r['change'][cn][b]['first_250'])
hc, rc, hr = ch("outage", "hedge", "carry"), ch("outage", "restart", "carry"), ch("outage", "hedge", "restart")
verdict("H9", hc[0] >= 0.03 and rc[0] >= 0.03 and hr[0] >= -0.010,
        f"tool lost, first 250: hedge minus carry {hc[0]:+.4f} ±{hc[1]:.4f} and restart minus carry {rc[0]:+.4f} ±{rc[1]:.4f} (each at least +0.03); hedge minus restart {hr[0]:+.4f} ±{hr[1]:.4f} (at least -0.010)")
hc, rc = ch("reseed", "hedge", "carry"), ch("reseed", "restart", "carry")
verdict("H10", hc[0] >= -0.010 and rc[0] <= -0.005, f"same model reseeded, first 250: hedge minus carry {hc[0]:+.4f} ±{hc[1]:.4f} (at least -0.010); restart minus carry {rc[0]:+.4f} ±{rc[1]:.4f} (at most -0.005)")
m11, s11, _ = dm(lambda r: r['abstention']['G_P_agree']['selective_accuracy'], lambda r: r['abstention']['G_P_agree']['G_own_confidence_same_coverage'])
verdict("H11", m11 <= -0.05, f"G where P agrees, minus G by its own confidence at the same coverage {m11:+.4f} ±{s11:.4f} (at most -0.05)")
d12 = [e - m for m, e in zip(A_("GSPT_MEM", "combined"), A_("GP_EQ", "combined"))]
verdict("H12", all(v >= 0.010 for v in d12), f"ARC-10's best system (GP_EQ) minus four configurations with memory, combined, per seed {np.round(d12, 4).tolist()} (each at least 0.010)")
print(f"\n{sum(V)} of {len(V)} expectations held")

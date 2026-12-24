"""(a) fleet18.evaluate(free=True) against the density of the window's contrasts written apart; (b) the starts of every fit in fleet18.both, counted;
(c) real18.cell: what run() is given as memo, how often fleet18.both is called, memo against no memo, the cell against the rehearsal's record.
usage: check_fleet.py <audit folder>"""
import sys, os, json, math, time
import numpy as np
sys.dont_write_bytecode = True
B = sys.argv[1]; sys.path.insert(0, os.path.join(B, "work", "arc18"))
import real18 as R, fleet18 as F
subj = R.load(os.path.join(B, "data", "plm__Grunfeld.csv"), "firm", "year", "value+capital", "inv"); N, keep = R.plan(subj, 2)
def arrays(mode, seed): return R.fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"]))

# (a)
Xtr, otr, ytr, Xte, ote, yte, ok = arrays("spread", 3); cand, A, Ae, logs = F.kinds(Xtr, Xte); Gs, Ges = F.drift(otr, ote, (1, 2)); worst = 0.0; worst0 = 0.0
for name, Z, Ze, blocks in cand:
    Zr, Zer, Oms = F.reduce(Z, Ze, blocks); p = F.fit(Zr, Oms, A, Gs, ytr); lm = F.evaluate(p, Zr, A, Gs, ytr, free=True)[0]; lm0 = F.evaluate(p, Zr, A, Gs, ytr)[0]
    n, Nw, _ = A.shape; K = np.linalg.svd(np.ones((1, Nw)))[2][1:].T  # orthonormal contrasts, K'1 = 0
    for i in range(n):
        C = A[i] @ p["S"] @ A[i].T + p["s2"] * np.eye(Nw) + sum(t * G[i] for G, t in zip(Gs, p["ts"])); r = ytr[i] - Zr[i] @ p["th"]
        for free, got in ((True, lm[i]), (False, lm0[i])):
            u, V = (K.T @ r, K.T @ C @ K) if free else (r, C); m = len(u); q = u @ np.linalg.solve(V, u); ld = np.linalg.slogdet(V)[1]
            dens = np.log(np.sum(np.exp(F.LW) * np.exp(-0.5 * (q / F.KAP + ld + m * np.log(F.KAP) + m * np.log(2 * np.pi)))))  # the same scale mixture, on the contrasts
            if free: worst = max(worst, abs(got - (dens - 0.5 * math.log(Nw))))
            else: worst0 = max(worst0, abs(got - dens))
        # a huge variance on the level changes nothing in the contrasts' density
print(f"(a) evaluate(free=True) minus [log density of the N-1 orthonormal contrasts - 0.5 log N], largest over {len(cand)} kinds x {n} subjects: {worst:.2e}; evaluate(free=False) minus the window's density: {worst0:.2e}")
p = F.fit(*[F.reduce(*cand[0][1:])[k] for k in (0, 2)], A, Gs, ytr); Zr = F.reduce(*cand[0][1:])[0]; base = F.evaluate(p, Zr, A, Gs, ytr, free=True)[0]
p2 = dict(p, S=p["S"] + np.diag([1e6] + [0.0] * (A.shape[-1] - 1))); big = F.evaluate(p2, Zr, A, Gs, ytr, free=True)[0]; shift = F.evaluate(p, Zr, A, Gs, ytr + 7.0, free=True)[0]
print(f"    with 1e6 added to the level's variance the level-free evidence moves by at most {np.abs(big - base).max():.2e}; with 7 added to every outcome of the window by {np.abs(shift - base).max():.2e}")

# (b)
fit0 = F.fit; calls = []
def fit(Z, Oms, A_, Gs_, y, start=None, flat=False, **k):
    out = fit0(Z, Oms, A_, Gs_, y, start=start, flat=flat, **k); calls.append((len(Z), len(Oms) > 0, "plain" if start is None else ("flat" if flat else "given"), None if start is None else float(start["s2"]))); return out
F.fit = fit
for mode, seed in (("spread", 1), ("spread", 3)):
    Xtr, otr, ytr, Xte, ote, yte, ok = arrays(mode, seed); calls.clear(); out = F.both(Xtr, ytr, Xte, otr, ote, seed); i = out[0][1]; n = len(Xtr)
    cross = [c for c in calls if c[0] < n]; whole = [c for c in calls if c[0] == n]; cnt = lambda cs, cur, st: sum(1 for c in cs if c[1] == cur and c[2] == st)  # noqa: E731
    print(f"(b) Grunfeld {mode} {seed}: {i['candidates']} candidates, picks {i['kind_by_evidence']} / {i['kind_by_level_free']}, line moved in {i['line_moved_in_folds']} folds, same object for both: {out[0][0] is out[1][0]}")
    print(f"    cross-fits: line plain {cnt(cross, False, 'plain')}, line from a given start {cnt(cross, False, 'given')} (4 folds x 4 corners = 16 expected when not moved); curves plain {cnt(cross, True, 'plain')}, from the line's variances {cnt(cross, True, 'given')}, from the line's fit (flat) {cnt(cross, True, 'flat')} (4 folds x {i['candidates'] - 1} = {4 * (i['candidates'] - 1)} each expected)")
    print(f"    whole fleet: line plain {cnt(whole, False, 'plain')}, line given {cnt(whole, False, 'given')}; curves plain {cnt(whole, True, 'plain')}, given {cnt(whole, True, 'given')}, flat {cnt(whole, True, 'flat')}; the record's 'by': {out[0][1]['by']!r} / {out[1][1]['by']!r}; kinds {out[0][1]['kind']} / {out[1][1]['kind']}")
F.fit = fit0

# (c)
run0 = R.run; both0 = F.both; seen = []; nboth = [0]
def run(form, Xtr, otr, ytr, Xte, ote, seed, memo=None):
    seen.append((form, Xtr.shape[1], memo is None, None if memo is None else id(memo), None if memo is None else sorted(memo))); return run0(form, Xtr, otr, ytr, Xte, ote, seed, memo)
def both(*a, **k):
    nboth[0] += 1; return both0(*a, **k)
R.run = run; F.both = both; t0 = time.time(); c = R.cell(subj, keep, N, "spread", 3); R.run = run0; F.both = both0
full = [s for s in seen if s[1] == N]; refit = [s for s in seen if s[1] == N - 1]
print(f"(c) cell Grunfeld spread 3 ({time.time() - t0:.0f} s): {len(full)} scored calls, all given one memo: {len({s[3] for s in full}) == 1 and not any(s[2] for s in full)}; {len(refit)} refits of the chooser for forms {sorted({s[0] for s in refit})}, given a memo: {sum(not s[2] for s in refit)}; fleet18.both called {nboth[0]} times (T18l, T18a, T18s, T18+T18f, T18d0, T18n+T18fn = 6 expected)")
print("    memo keys seen before each form:", [(s[0], s[4]) for s in full if s[0].startswith("T18")])
reh = [x for x in json.load(open(os.path.join(B, "rehearsal_out", "multi", "real", "001_plm__Grunfeld.json")))["cells"] if x["mode"] == "spread" and x["seed"] == 3][0]
print("    largest difference of an error from the rehearsal's record:", max(abs(c["forms"][f]["rmse"] - reh["forms"][f]["rmse"]) for f in c["forms"]), "| kinds equal:", all(c["forms"][f]["info"].get("kind") == reh["forms"][f]["info"].get("kind") for f in c["forms"]), "| CV picked", c["forms"]["CV"]["picked"], reh["forms"]["CV"]["picked"])
Xtr, otr, ytr, Xte, ote, yte, ok = arrays("spread", 3); memo = {}
a = R.run("T18", Xtr, otr, ytr, Xte, ote, 3, memo); bf = R.run("T18f", Xtr, otr, ytr, Xte, ote, 3, memo); b0 = R.run("T18f", Xtr, otr, ytr, Xte, ote, 3); t = F.tool(Xtr, ytr, Xte, otr, ote, 3, level_free=True); cn = R.run("T18n", Xtr, otr, ytr, Xte, ote, 3, memo); cf = R.run("T18fn", Xtr, otr, ytr, Xte, ote, 3, memo); cn0 = R.run("T18fn", Xtr, otr, ytr, Xte, ote, 3)
print(f"    T18f with the memo against without: {np.abs(bf[0] - b0[0]).max():.1e}, against fleet18.tool(level_free=True): {np.abs(bf[0] - t[0]).max():.1e}; T18fn with against without: {np.abs(cf[0] - cn0[0]).max():.1e}; memo keys {sorted(memo)}; T18 and T18n predictions differ by up to {np.abs(a[0] - cn[0]).max():.2f}; kinds T18 {a[1]['kind']} T18f {bf[1]['kind']} T18n {cn[1]['kind']} T18fn {cf[1]['kind']}")

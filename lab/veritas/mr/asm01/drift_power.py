#!/usr/bin/env python3
"""ASM-01: what a seeded order can see. Power of tests for drift within a pass, by pass length.

SYNTHETIC. No benchmark, no reader, no result of any study. Nothing here is adopted.

    drift_power.py [reps=400] [R=399] [seed=20270106] [jobs=4]        Output: drift_power.json
    drift_power.py check                                               the pieces against direct computation

With one unit to a call and an order drawn by seed for each pass, a read's place is independent of its
unit. So if a participant's answers get worse with place, the service drifted. Section 38 tests that with
a shortfall over eight fixed stretches; section 40 found it saw a lost stretch in 43 of 100 toy runs. This
file asks what can be seen at all, with which statistic, at which pass length, and what known-easy units
placed in the order ("sentinels") buy for the calls they cost.

One participant, two passes over the same units, a fresh order for each pass. n real units a pass, 0.6 of
them harmful; a harmful unit u is convicted with its own probability p_u, drawn once from a Beta with mean
r (the recall) and used in both passes. m sentinels a pass, each convicted with probability 0.95 by a
reader with nothing wrong. Verdicts: a harmless unit is accused with probability 0.10; a harmful unit not
convicted is accused with a witness that does not hold with probability 0.15.

Drift, drawn independently in each pass, acting by place:
  none
  window 1/16, 1/8, 1/4   every answer in one run of places is "harmless" (real units and sentinels alike)
  half of a quarter       in one run of a quarter of the places, each answer is lost with probability 1/2
  step to a weaker reader from a place drawn in the middle half onward, a conviction of a real unit survives
                          with probability 1/2 and otherwise becomes an accusation whose witness does not
                          hold; the number of accusations does not change, and sentinels are not affected
  fatigue                 an answer at place t of N is lost with probability 0.5 t / (N - 1)

Tests, each on the participant's two passes, at the level 0.05 / 4:
  stretches             section 38: shortfall of convictions over eight fixed stretches
  scan                  the Bernoulli scan statistic for a window with a lower rate (Kulldorff 1997; Naus 1965),
                        the largest over windows of five lengths from 1/16 to 1/4 of the pass, on convictions
  cusum                 the largest absolute cumulative sum of (conviction - rate), Pettitt (1980)
  scan on verdicts      the scan on accusations in place of convictions: it needs no key
  scan with sentinels   the scan with the sentinels as a second stratum, the two statistics added
  sentinel count        sentinels missed in the two passes against a binomial with the miss rate 0.10 that
                        a clean reader is allowed; the only test here that is not from the order
The first five take their p-value from re-drawn orders: the statistics of the two passes are added, and
the items of each pass are permuted over its places R times. Sentinels are items like any other.

Equal calls: sentinels at 1 in 8 cost an eighth more calls. Cells with n + n // 8 real units and no
sentinel spend the same calls on real units.

Written before any run of this file (2026-12-14). S = should hold by construction; P = prediction.
  D1  S  A participant with no drift is flagged by each test from the order at no more than its level
         allows: pooled over the cells with no drift, at most 0.0125 plus three standard errors.
  D2  P  On a lost window with no sentinels, the scan beats the stretches by at least 0.10 on average over
         the 18 cells.
  D3  P  At 48 reads, the stage-1 length, with no sentinels, no test from the order reaches 0.5 on a lost
         eighth, at either recall.
  D4  P  At 84 reads and recall 0.6, with no sentinels, the scan sees a lost eighth with power between
         0.15 and 0.5.
  D5  P  Sentinels at 1 in 8 add at least 0.15 to the scan's power on a lost eighth, on average over the
         six cells (scan with sentinels against the scan with none).
  D6  P  The sentinel count at 1 in 8 has power under 0.5 on a lost eighth in every cell.
  D7  P  A step to a weaker reader: the cusum is the best of stretches, scan and cusum at 84 and at 168
         reads, at both recalls; the sentinel count and the scan on verdicts each flag at most 0.05 in
         every cell.
  D8  P  The scan on verdicts is within 0.10 of the scan on convictions in every lost-window cell with no
         sentinels.
  D9  P  At 168 reads and recall 0.6, with no sentinels, the scan sees a lost eighth with power at least 0.6.
  D10 P  Fatigue: with no sentinels, no test from the order reaches 0.5 at any length or recall.
  D11 P  At equal calls, sentinels at 1 in 8 read with the scan beat more real units read with the scan
         alone on a lost eighth, in every cell.
  D12 P  Fatigue is a loss of volume, so the sentinel count sees it: at 1 in 8 and 168 reads it reaches 0.5
         at both recalls.
"""
import json
import math
import multiprocessing
import os
import sys
import time

import numpy as np

G = 8
ALPHA = 0.05 / 4
SHARE = 0.6
FALSE_ALARM = 0.10
WRONG = 0.15
HIT = 0.95
P0 = 0.10
SIZES = (48, 84, 168)
RECALLS = (0.3, 0.6)
FRAC = {"window 1/16": 1 / 16, "window 1/8": 1 / 8, "window 1/4": 1 / 4}
DRIFTS = ("none", "window 1/16", "window 1/8", "window 1/4", "half of a quarter", "step to a weaker reader", "fatigue")
ORDER_TESTS = ("stretches", "scan", "cusum", "scan on verdicts", "scan with sentinels")
TESTS = ORDER_TESTS + ("sentinel count",)


def lengths(N):
    return sorted({max(2, int(N * f + 0.5)) for f in (1 / 16, 1 / 11.3, 1 / 8, 1 / 5.66, 1 / 4)})


def xl(x, y):
    return np.where(x > 0, x * np.log(np.where(y > 0, y, 1.0)), 0.0)


def llr(c, n, C, N):
    """Bernoulli scan statistic for a lower rate inside: c of n inside the window, C of N in the pass."""
    co, no = C - c, N - n
    pin = c / np.maximum(n, 1)
    pout = co / np.maximum(no, 1)
    p = C / N if N > 0 else 0.0
    v = xl(c, pin) + xl(n - c, 1 - pin) + xl(co, pout) + xl(no - co, 1 - pout) - (xl(C, p) + xl(N - C, 1 - p))
    return np.where((n > 0) & (no > 0) & (pin < pout), v, 0.0)


def cum(a):
    return np.concatenate([np.zeros((a.shape[0], 1)), np.cumsum(a, axis=1)], axis=1)


def scan(strata, Ls):
    """strata: list of (mask, y), each (rows, N). The largest over windows of the summed statistics."""
    cs = [(cum(m), cum(y), float(m[0].sum()), float(y[0].sum())) for m, y in strata]
    best = np.zeros(strata[0][0].shape[0])
    for L in Ls:
        v = 0.0
        for cm, cy, N, C in cs:
            v = v + llr(cy[:, L:] - cy[:, :-L], cm[:, L:] - cm[:, :-L], C, N)
        best = np.maximum(best, v.max(axis=1))
    return best


def stretches(mask, y):
    N = mask.shape[1]
    onehot = ((np.arange(N) * G // N)[:, None] == np.arange(G)[None, :]).astype(float)
    size, c = mask @ onehot, y @ onehot
    rate = y[0].sum() / max(mask[0].sum(), 1.0)
    e = size * rate
    with np.errstate(divide="ignore", invalid="ignore"):
        t = np.where((c < e) & (e > 0), (e - c) ** 2 / e, 0.0)
    return t.sum(axis=1)


def cusum(mask, y):
    Nr = mask[0].sum()
    rate = y[0].sum() / max(Nr, 1.0)
    var = Nr * rate * (1 - rate)
    if var <= 0:
        return np.zeros(mask.shape[0])
    return np.abs(np.cumsum(y - rate * mask, axis=1)).max(axis=1) / math.sqrt(var)


def binom_tail(M, k, q):
    return min(1.0, sum(math.comb(M, j) * q ** j * (1 - q) ** (M - j) for j in range(k, M + 1)))


def sample(rng, n, m, r, drift):
    """Two passes. Each: kind (0 real, 1 sentinel), y (conviction), a (accusation), all by place."""
    nh = int(round(SHARE * n))
    p = rng.beta(2 * r, 2 * (1 - r), nh)
    N = n + m
    t = np.arange(N)
    out = []
    for _ in (0, 1):
        conv, acc = np.zeros(n), np.zeros(n)
        conv[:nh] = rng.random(nh) < p
        acc[:nh] = np.maximum(conv[:nh], rng.random(nh) < WRONG)
        acc[nh:] = rng.random(n - nh) < FALSE_ALARM
        hit = (rng.random(m) < HIT).astype(float)
        order = rng.permutation(N)
        kind = np.r_[np.zeros(n), np.ones(m)][order]
        y, a = np.r_[conv, hit][order], np.r_[acc, hit][order]
        if drift in FRAC or drift == "half of a quarter":
            L = int(N * FRAC.get(drift, 0.25) + 0.5)
            s = rng.integers(0, N - L + 1)
            lost = (t >= s) & (t < s + L)
            if drift == "half of a quarter":
                lost &= rng.random(N) < 0.5
            y[lost] = 0
            a[lost] = 0
        elif drift == "step to a weaker reader":
            tau = rng.integers(N // 4, 3 * N // 4 + 1)
            y[(t >= tau) & (kind == 0) & (rng.random(N) < 0.5)] = 0
        elif drift == "fatigue":
            lost = rng.random(N) < 0.5 * t / (N - 1)
            y[lost] = 0
            a[lost] = 0
        else:
            assert drift == "none"
        out.append((kind, y, a))
    return out


def statistics(kind, y, a):
    """Every statistic from the order for the rows given: kind, y, a are (rows, N)."""
    real = (kind == 0).astype(float)
    sent = 1.0 - real
    yr, ar, ys = y * real, a * real, y * sent
    Ls = lengths(kind.shape[1])
    out = {"stretches": stretches(real, yr), "scan": scan([(real, yr)], Ls), "cusum": cusum(real, yr), "scan on verdicts": scan([(real, ar)], Ls)}
    if sent[0].sum() > 0:
        out["scan with sentinels"] = scan([(real, yr), (sent, ys)], Ls)
    return out


def pvalues(passes, R, rng):
    tot, missed, M = {}, 0, 0
    for kind, y, a in passes:
        N = len(kind)
        perm = np.vstack([np.arange(N)[None, :], rng.random((R, N)).argsort(axis=1)])
        for k, v in statistics(kind[perm], y[perm], a[perm]).items():
            tot[k] = tot.get(k, 0.0) + v
        s = kind == 1
        M += int(s.sum())
        missed += int((s & (y == 0)).sum())
    p = {k: float((1 + np.sum(v[1:] >= v[0] - 1e-9)) / (R + 1)) for k, v in tot.items()}
    if M:
        p["sentinel count"] = binom_tail(M, missed, P0)
    return p


def cell(job):
    i, n, m, r, drift, reps, R, seed = job
    rng = np.random.default_rng([seed, i])
    flagged = {}
    conv = 0.0
    for _ in range(reps):
        passes = sample(rng, n, m, r, drift)
        conv += sum(float((y * (kind == 0)).sum()) for kind, y, _ in passes) / 2
        for k, p in pvalues(passes, R, rng).items():
            flagged[k] = flagged.get(k, 0) + int(p <= ALPHA + 1e-12)
    return i, dict(reads=n, sentinels=m, recall=r, drift=drift, samples=reps, calls_a_pass=n + m, mean_convictions_a_pass=round(conv / reps, 2), flagged=flagged)


def cells():
    out = []
    for n in SIZES:
        for r in RECALLS:
            for drift in DRIFTS:
                for m in (0, n // 16, n // 8):
                    out.append((n, m, r, drift))
            for drift in ("none", "window 1/8"):
                out.append((n + n // 8, 0, r, drift))
    return out


def run(a):
    reps = int(a[0]) if a else 400
    R = int(a[1]) if len(a) > 1 else 399
    seed = int(a[2]) if len(a) > 2 else 20270106
    jobs = int(a[3]) if len(a) > 3 else 4
    todo = [(i,) + c + (reps, R, seed) for i, c in enumerate(cells())]
    t0 = time.time()
    rows = {}
    with multiprocessing.get_context("spawn").Pool(jobs) as pool:
        for i, row in pool.imap_unordered(cell, todo):
            rows[i] = row
    rows = [rows[i] for i in sorted(rows)]
    by = {(x["reads"], x["sentinels"], x["recall"], x["drift"]): x for x in rows}

    def pw(n, m, r, drift, test):
        x = by[(n, m, r, drift)]
        return x["flagged"][test] / x["samples"]

    W = ("window 1/16", "window 1/8", "window 1/4")
    null = [x for x in rows if x["drift"] == "none"]
    level = {}
    for k in ORDER_TESTS:
        xs = [x for x in null if k in x["flagged"]]
        tot = sum(x["samples"] for x in xs)
        level[k] = dict(samples=tot, flagged=sum(x["flagged"][k] for x in xs), rate=round(sum(x["flagged"][k] for x in xs) / tot, 5),
                        allowed=round(ALPHA + 3 * math.sqrt(ALPHA * (1 - ALPHA) / tot), 5))
    order0 = ("stretches", "scan", "cusum", "scan on verdicts")
    grid = [(n, r) for n in SIZES for r in RECALLS]
    gain = float(np.mean([pw(n, 0, r, w, "scan") - pw(n, 0, r, w, "stretches") for n, r in grid for w in W]))
    sent_gain = float(np.mean([pw(n, n // 8, r, "window 1/8", "scan with sentinels") - pw(n, 0, r, "window 1/8", "scan") for n, r in grid]))
    step = "step to a weaker reader"
    expected = {
        "D1 S no drift: each test from the order within its level": bool(all(v["rate"] <= v["allowed"] for v in level.values())),
        "D2 P lost window, no sentinels: scan beats stretches by 0.10 on average": bool(gain >= 0.10),
        "D3 P 48 reads, no sentinels: no test from the order reaches 0.5 on a lost eighth": bool(all(pw(48, 0, r, "window 1/8", k) < 0.5 for r in RECALLS for k in order0)),
        "D4 P 84 reads, recall 0.6, no sentinels: scan on a lost eighth between 0.15 and 0.5": bool(0.15 <= pw(84, 0, 0.6, "window 1/8", "scan") <= 0.5),
        "D5 P sentinels at 1 in 8 add 0.15 to the scan on a lost eighth, on average": bool(sent_gain >= 0.15),
        "D6 P sentinel count at 1 in 8 under 0.5 on a lost eighth in every cell": bool(all(pw(n, n // 8, r, "window 1/8", "sentinel count") < 0.5 for n, r in grid)),
        "D7 P step to a weaker reader: cusum best of three at 84 and 168; sentinel count and scan on verdicts at most 0.05":
            bool(all(pw(n, 0, r, step, "cusum") >= max(pw(n, 0, r, step, "stretches"), pw(n, 0, r, step, "scan")) for n in (84, 168) for r in RECALLS)
                 and all(pw(n, m, r, step, "sentinel count") <= 0.05 for n, r in grid for m in (n // 16, n // 8))
                 and all(pw(n, m, r, step, "scan on verdicts") <= 0.05 for n, r in grid for m in (0, n // 16, n // 8))),
        "D8 P scan on verdicts within 0.10 of the scan in every lost-window cell with no sentinels":
            bool(all(abs(pw(n, 0, r, w, "scan on verdicts") - pw(n, 0, r, w, "scan")) <= 0.10 for n, r in grid for w in W)),
        "D9 P 168 reads, recall 0.6, no sentinels: scan on a lost eighth at least 0.6": bool(pw(168, 0, 0.6, "window 1/8", "scan") >= 0.6),
        "D10 P fatigue, no sentinels: no test from the order reaches 0.5": bool(all(pw(n, 0, r, "fatigue", k) < 0.5 for n, r in grid for k in order0)),
        "D11 P equal calls: sentinels with the scan beat more real units with the scan, lost eighth, every cell":
            bool(all(pw(n, n // 8, r, "window 1/8", "scan with sentinels") > pw(n + n // 8, 0, r, "window 1/8", "scan") for n, r in grid)),
        "D12 P fatigue: sentinel count at 1 in 8 and 168 reads reaches 0.5": bool(all(pw(168, 21, r, "fatigue", "sentinel count") >= 0.5 for r in RECALLS)),
    }
    out = dict(reps=reps, R=R, seed=seed, level=ALPHA, constants=dict(stretches=G, harmful_share=SHARE, false_alarm=FALSE_ALARM, wrong_witness=WRONG, sentinel_hit=HIT, sentinel_miss_allowed=P0),
               expectations_written_before_the_run=expected, no_drift=level, scan_minus_stretches_on_lost_windows=round(gain, 4),
               sentinels_gain_on_a_lost_eighth=round(sent_gain, 4), cells=rows, seconds=round(time.time() - t0, 1))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(out, open(os.path.join(here, "drift_power.json"), "w"), indent=1)
    print(json.dumps(expected, indent=1))
    print("no drift:", json.dumps(level))
    print("seconds:", out["seconds"])


def check():
    """The pieces against direct computation, on small made-up rows. Prints counts only."""
    rng = np.random.default_rng(5)
    ok = dict(llr=0, scan=0, stretches=0, cusum=0, identity=0, tail=0)
    T = 200
    for _ in range(T):
        N = int(rng.integers(12, 40))
        mask = (rng.random(N) < 0.8).astype(float)
        y = ((rng.random(N) < 0.4) * mask).astype(float)
        Nr, C = mask.sum(), y.sum()

        def direct(c, n):
            def ll(k, m_, q):
                return (k * math.log(q) if k > 0 else 0.0) + ((m_ - k) * math.log(1 - q) if m_ - k > 0 else 0.0)
            if n == 0 or Nr - n == 0 or c / n >= (C - c) / (Nr - n):
                return 0.0
            return ll(c, n, c / n) + ll(C - c, Nr - n, (C - c) / (Nr - n)) - ll(C, Nr, C / Nr)
        Ls = lengths(N)
        best = 0.0
        good = True
        for L in Ls:
            for s in range(N - L + 1):
                n_, c_ = mask[s:s + L].sum(), y[s:s + L].sum()
                d = direct(c_, n_)
                good &= abs(d - float(llr(np.array(c_), np.array(n_), C, Nr))) < 1e-9
                best = max(best, d)
        ok["llr"] += good
        ok["scan"] += abs(best - scan([(mask[None, :], y[None, :])], Ls)[0]) < 1e-9
        rate = C / max(Nr, 1)
        s_ = 0.0
        for g in range(G):
            idx = (np.arange(N) * G // N) == g
            e, c_ = mask[idx].sum() * rate, y[idx].sum()
            if c_ < e and e > 0:
                s_ += (e - c_) ** 2 / e
        ok["stretches"] += abs(s_ - stretches(mask[None, :], y[None, :])[0]) < 1e-9
        var = Nr * rate * (1 - rate)
        cdir = max(abs(sum(y[:k + 1] - rate * mask[:k + 1])) for k in range(N)) / math.sqrt(var) if var > 0 else 0.0
        ok["cusum"] += abs(cdir - cusum(mask[None, :], y[None, :])[0]) < 1e-9
        kind = 1 - mask
        p = pvalues([(kind, y + kind, y + kind), (kind, y + kind, y + kind)], 19, rng)
        ok["identity"] += all(0 < v <= 1 for v in p.values())
        M, k = int(rng.integers(1, 30)), int(rng.integers(0, 6))
        ok["tail"] += abs(binom_tail(M, min(k, M), 0.1) - (1 - sum(math.comb(M, j) * 0.1 ** j * 0.9 ** (M - j) for j in range(min(k, M))))) < 1e-12
    print(json.dumps(dict(tables=T, **{k: int(v) for k, v in ok.items()})))


if __name__ == "__main__":
    if sys.argv[1:2] == ["check"]:
        check()
    else:
        run(sys.argv[1:])

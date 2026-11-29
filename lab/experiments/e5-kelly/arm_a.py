import numpy as np
p, b, N, T = 0.55, 1.0, 10_000, 1_000
kelly = (b*p - (1-p))/b
rng = np.random.default_rng(42)
wins = rng.random((N, T)) < p            # same outcomes for every strategy
print(f"Kelly fraction f* = {kelly:.4f}")
print(f"Theory g(f) per bet: " + ", ".join(
    f"{m}x={p*np.log(1+m*kelly*b)+(1-p)*np.log(1-m*kelly):+.6f}" for m in (0.5,1,2)))
print(f"{'strategy':10s} {'med logW':>9s} {'mean logW':>10s} {'P(W<0.1)':>9s} {'P(DD>50%)':>10s} {'P(DD>90%)':>10s} {'med maxDD':>10s}")
for name, m in [("half",0.5),("full",1.0),("2x",2.0)]:
    f = m*kelly
    logret = np.where(wins, np.log1p(f*b), np.log1p(-f))
    lw = np.cumsum(logret, axis=1)
    lw = np.concatenate([np.zeros((N,1)), lw], axis=1)
    peak = np.maximum.accumulate(lw, axis=1)
    mdd = 1 - np.exp((lw - peak).min(axis=1))
    print(f"{name:10s} {np.median(lw[:,-1]):9.3f} {lw[:,-1].mean():10.3f} "
          f"{(lw.min(axis=1)<np.log(0.1)).mean():9.4f} {(mdd>0.5).mean():10.4f} "
          f"{(mdd>0.9).mean():10.4f} {np.median(mdd):10.3f}")

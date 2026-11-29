import numpy as np
p, N, T = 0.55, 10_000, 1_000
fk = 2*p - 1
rng = np.random.default_rng(42)
wins = rng.random((N, T)) < p          # same bet outcomes for every strategy
def run(m):
    f = m*fk
    lr = np.where(wins, np.log1p(f), np.log1p(-f))
    lw = np.cumsum(lr, axis=1)
    lw0 = np.concatenate([np.zeros((N,1)), lw], axis=1)
    dd = 1 - np.exp(lw0 - np.maximum.accumulate(lw0, axis=1))  # drawdown from peak
    return lw[:, -1], dd.max(axis=1), lw0.min(axis=1)
print(f"Kelly f*={fk:.3f}; theory g(f)=p ln(1+f)+q ln(1-f)")
res = {}
for name, m in [("half-Kelly",0.5),("full-Kelly",1.0),("2x-Kelly",2.0)]:
    f = m*fk
    g = p*np.log1p(f)+(1-p)*np.log1p(-f)
    tl, mdd, minlw = run(m)
    res[name] = np.median(tl)
    print(f"{name:10s} f={f:.2f} theory g/bet={g:+.5f} theory T*g={T*g:+.2f} | median logW={np.median(tl):+.3f} "
          f"mean logW={tl.mean():+.3f} | median MaxDD={np.median(mdd):.1%} P(DD>=50%)={np.mean(mdd>=.5):.1%} "
          f"P(DD>=90%)={np.mean(mdd>=.9):.1%} P(wealth ever<=10% start)={np.mean(minlw<=np.log(.1)):.1%}")
print("median logW: full > half:", res["full-Kelly"]>res["half-Kelly"], "| full > 2x:", res["full-Kelly"]>res["2x-Kelly"])

"""Post-hoc (not registered): what a third member is worth on the items where
two strong incumbents disagree, by the third member's accuracy tier.

usage: weak_third.py <repo lab/team01 dir> <datadir> [open]

Incumbents: the ten pairs among the five most accurate members with readable
answers; a is the more accurate of the pair.  Default answer: a's.
  vote     plurality of a, b, c; ties go to a
  replace  on items where a and b disagree, take c's answer
Gains are in items per 1,000, against the default.
"""
import itertools, json, sys
import numpy as np
sys.path.insert(0, sys.argv[1])
import team01 as T

D = T.load(sys.argv[2])
want_open = len(sys.argv) > 3 and sys.argv[3] == "open"
X, ANS, sidx, is_open = D["X"], D["ANS"], D["sidx"], D["is_open"]
unread = np.array([[str(v).startswith("?") for v in row] for row in ANS])
M = X.shape[0]
# scenarios whose answers can be compared: at least eight of the ten best have 90% readable
cols = np.zeros(X.shape[1], bool)
for k in sorted(set(sidx)):
    c = (sidx == k) & (is_open == want_open)
    if c.sum() and ((1 - unread[:10][:, c].mean(1)) >= 0.90).sum() >= 8:
        cols |= c
elig = [j for j in range(M) if unread[j, cols].mean() <= 0.10]
Xc, Ac = X[elig][:, cols].astype(float), ANS[elig][:, cols]
n = len(elig); half = n // 2
tiers = {"ten_best": range(0, 10), "rest_of_upper_half": range(10, half), "lower_half": range(half, n)}
res = {t: [] for t in tiers}
routed, a_right, b_right = [], [], []
for a, b in itertools.combinations(range(5), 2):
    dis = Ac[a] != Ac[b]
    routed.append(dis.mean()); a_right.append(Xc[a][dis].mean()); b_right.append(Xc[b][dis].mean())
    for t, rng in tiers.items():
        for c in rng:
            if c in (a, b):
                continue
            sides_b = dis & (Ac[c] == Ac[b])
            vote = np.where(sides_b, Xc[b], Xc[a])
            repl = np.where(dis, Xc[c], Xc[a])
            res[t].append((1000 * (vote - Xc[a]).mean(), 1000 * (repl - Xc[a]).mean(), Xc[c][dis].mean(),
                           (dis & (Ac[c] == Ac[a])).sum() / dis.sum(), sides_b.sum() / dis.sum(),
                           Xc[b][sides_b].mean() if sides_b.sum() else np.nan, float(Xc[c].mean())))
out = {"items": int(cols.sum()), "members": n, "share_of_items_where_the_pair_disagrees": round(float(np.mean(routed)), 4),
       "a_right_when_they_disagree": round(float(np.mean(a_right)), 4), "b_right_when_they_disagree": round(float(np.mean(b_right)), 4)}
for t, v in res.items():
    v = np.array(v)
    out[t] = {"thirds": len(v) // 10, "third_accuracy_on_these_items": round(float(v[:, 6].mean()), 4),
              "vote_gain_per_1000": round(float(v[:, 0].mean()), 2),
              "share_of_thirds_with_negative_vote_gain": round(float((v[:, 0] < 0).mean()), 3),
              "replace_gain_per_1000": round(float(v[:, 1].mean()), 2),
              "third_right_when_pair_disagrees": round(float(v[:, 2].mean()), 4),
              "third_sides_with_a": round(float(v[:, 3].mean()), 4), "third_sides_with_b": round(float(v[:, 4].mean()), 4),
              "b_right_when_third_sides_with_b": round(float(np.nanmean(v[:, 5])), 4)}
print(json.dumps(out, indent=1))

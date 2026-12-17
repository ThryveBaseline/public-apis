#!/usr/bin/env python3
"""TEAM-01 instrument test: the analysis must give the right sign in worlds
whose structure is known.  No data is read.

  U  one ability per member, items differ only in difficulty.
     ACC is the best possible rule here, so RES-ACC and DOM-ACC must not be positive.
  D  members have a separate ability in each of four domains.
     DOM-ACC must be positive.
  C  members come in organisations whose members share item-level misses.
     RES-ACC must be positive and the family effect negative.
Predictability: nothing stable beyond accuracy in U; something in D and C, and
in C less of it once the family is taken out.  ROUTE-ACC positive in D only.
Also hand-checked small cases for the gain arithmetic and the alarm counts.
"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import team01 as T


def world(kind, rng, m=60, n=4000, nscen=12, ndom=4, norg=5):
    sidx = np.sort(rng.integers(0, nscen, n)); dom = sidx % ndom
    org = rng.integers(0, norg, m)
    a = rng.normal(0.8, 1.0, m); b = rng.normal(0, 1.2, n)
    eta = a[:, None] - b[None, :]
    if kind == "D":
        eta = eta + rng.normal(0, 2.0, (m, ndom))[:, dom]
    if kind == "C":
        eta = eta + 2.5 * rng.normal(0, 1.0, (norg, n))[org]
    X = (rng.random((m, n)) < 1 / (1 + np.exp(-eta))).astype(np.uint8)
    o = np.argsort(-X.mean(1), kind="stable")
    return X[o], sidx, org[o]


def hand_case():
    # incumbent = member 0 (misses items 2,3,4).  Calibration = items 0..2, test = 3,4.
    X = np.array([[1, 1, 0, 0, 0], [1, 1, 0, 1, 0], [0, 0, 1, 0, 1]] + [[0, 0, 0, 0, 0]] * 9, dtype=np.uint8)
    X = np.vstack([X, [[1, 0, 0, 0, 0]]])            # 13 members so that ten singles and a top five exist
    sidx = np.zeros(5, int); org = np.arange(13)
    cal = np.array([1, 1, 1, 0, 0], bool)
    G, P, RK = T.ladder(X, sidx, org, cal)
    r = {n: k for k, n in enumerate(T.RULES)}
    # team 0 is [member 0]: ACC picks member 1 (cal accuracy 2/3), RES picks member 2 (hits item 2).
    # Test items 3 and 4 are both missed by member 0; member 1 finds one, member 2 finds one.
    ok = (P[0, r["ACC"]] == 1 and P[0, r["RES"]] == 2 and abs(G[0, r["ACC"]] - 0.5) < 1e-12
          and abs(G[0, r["RES"]] - 0.5) < 1e-12 and abs(G[0, r["ORACLE"]] - 0.5) < 1e-12)
    # one scenario only: routing by scenario is the ACC pick, and the two oracles coincide
    ok = ok and abs(G[0, r["ROUTE"]] - G[0, r["ACC"]]) < 1e-12 and abs(G[0, r["ORACLE_S"]] - G[0, r["ORACLE"]]) < 1e-12
    return bool(ok)


def route_case():
    # two scenarios of two items; calibration = first item of each.  Incumbent 0 misses everything.
    # member 1 is right on scenario 0 only, member 2 on scenario 1 only, member 3 on one item of each.
    X = np.array([[0, 0, 0, 0], [1, 1, 0, 0], [0, 0, 1, 1], [1, 0, 0, 1]] + [[0, 0, 0, 0]] * 9, dtype=np.uint8)
    sidx = np.array([0, 0, 1, 1]); org = np.arange(13)
    cal = np.array([1, 0, 1, 0], bool)
    G, P, RK = T.ladder(X, sidx, org, cal)
    r = {n: k for k, n in enumerate(T.RULES)}
    # teams are built from calibration accuracy; find the team that is member 0 alone is not
    # guaranteed, so check the team made of the single member with index 4 (all zero, like 0).
    teams = T.teams_from(X[:, cal].mean(1), org)
    t = next(i for i, S in enumerate(teams) if len(S) == 1 and X[S[0]].sum() == 0)
    # test items: item 1 (scenario 0) and item 3 (scenario 1).  ROUTE sends scenario 0 to member 1
    # and scenario 1 to member 2: both found = 1.0.  Any single member finds at most one of the two
    # ... except member 3?  member 3 test hits: item 1 -> 0, item 3 -> 1 = 0.5.
    return bool(abs(G[t, r["ROUTE"]] - 1.0) < 1e-12 and abs(G[t, r["ORACLE_S"]] - 1.0) < 1e-12
                and abs(G[t, r["ORACLE"]] - 0.5) < 1e-12)


def alarm_case():
    # 12 members, 100 items; truth is 'a' on items 0..89 and 'b' on 90..99.
    # Members 0..4 answer 'a' everywhere (accuracy 0.9): every pair among them agrees on all
    # items, right on 90 and wrong on 10.  Member 5 answers 'b' on items 60..99 (accuracy 0.7):
    # it flags 30 of the 90 right items and all 10 wrong ones, and is right on those 10.
    # Members 6..11 give no readable answer and must not be counted.
    # For each of the ten pairs the third members are the other three of the best five (no flags)
    # and member 5, so over ten pairs: 400 wrong-pair cases with 100 flags, 3,600 right-pair
    # cases with 300 flags.
    n = 100
    truth = np.array(["a"] * 90 + ["b"] * 10, dtype=object)
    A = np.empty((12, n), dtype=object); A[:] = "a"
    A[5, 60:] = "b"
    for j in range(6, 12):
        A[j, :] = "?%d" % j
    X = (A == truth[None, :]).astype(np.uint8)
    e = T.alarm(X, A, np.arange(12), np.arange(n)).get("everyone", {})
    want = {"flags_when_pair_wrong": 0.25, "flags_when_pair_right": round(300 / 3600, 4),
            "likelihood_ratio_of_a_flag": 3.0,
            "share_of_flags_that_are_true": 0.25, "flags_checked_per_true_flag": 4.0,
            "third_right_when_pair_wrong": 0.25, "pair_wrong_share": 0.1, "pair_wrong_cases": 400}
    return e == want


def rescue_case():
    # 12 members, 10 items.  Members 0..4 miss items 8 and 9 only (accuracy 0.8): each of the ten
    # pairs is jointly wrong on those two items.  Member 5 gets item 8 right and nothing else
    # (rank 5, among the ten best); members 6..11 get nothing right.  Third members in the ten-best
    # tier per pair: three of the best five (0 of 2 each) and members 5..9 (member 5: 1 of 2).
    # Ten-best tier: 10 hits... per pair 1 hit out of (3 + 5) * 2 = 16 chances -> 1/16.
    X = np.zeros((12, 10), dtype=np.uint8)
    X[:5, :8] = 1
    X[5, 8] = 1
    r = T.rescue(X, np.arange(10))
    return bool(r["both_wrong_cases"] == 20 and abs(r["third_right.ten_best"] - round(1 / 16, 4)) < 1e-9
                and r["third_right.lower_half"] == 0.0)


def main_extra(kind, X, sidx, org, w):
    p = T.predictability(X, sidx, org, 6, 50 + w)
    return {k: float(np.nanmean(v)) for k, v in p.items()}


def main():
    out = {"hand_case": hand_case(), "route_case": route_case()}
    pred = {}
    for kind in "UDC":
        vals = {"RES-ACC": [], "DOM-ACC": [], "RES-DOM": [], "ROUTE-ACC": []}; fam = []; pr = []
        for w in range(10):
            rng = np.random.default_rng(1000 + 17 * w + ord(kind))
            X, sidx, org = world(kind, rng)
            G, _, _ = T.run_ladder(X, sidx, org, 20, 5 + w)
            c = T.contrasts(G)
            for k in vals:
                vals[k].append(float(c[k].mean()))
            fam.append(T.family_effect(X, org, 0, 1)["same_minus_other_residual_hit_rate"]) if kind != "D" else None
            pr.append(main_extra(kind, X, sidx, org, w))
        pred[kind] = {k: [round(float(np.mean([q[k] for q in pr])), 3),
                          round(float(np.std([q[k] for q in pr], ddof=1) / np.sqrt(len(pr))), 3)] for k in pr[0]}
        out[kind] = {k: [round(float(np.mean(v)), 2), round(float(np.std(v, ddof=1) / np.sqrt(len(v))), 2)] for k, v in vals.items()}
        if fam:
            out[kind]["family"] = round(float(np.nanmean(fam)), 4)
    out["predictability"] = pred
    sb, sf = "stable_beyond_accuracy", "stable_beyond_accuracy_and_family"
    se = lambda k, key: out[k][key][0] / max(out[k][key][1], 1e-9)
    checks = {"hand case": out["hand_case"],
              "U: RES-ACC not positive": out["U"]["RES-ACC"][0] <= 0 or se("U", "RES-ACC") < 2,
              "U: DOM-ACC not positive": out["U"]["DOM-ACC"][0] <= 0 or se("U", "DOM-ACC") < 2,
              "U: family effect near zero": abs(out["U"]["family"]) < 0.01,
              "D: DOM-ACC positive": se("D", "DOM-ACC") > 2,
              "C: RES-ACC positive": se("C", "RES-ACC") > 2,
              "C: family effect negative": out["C"]["family"] < -0.02,
              "route case": out["route_case"],
              "U: ROUTE-ACC not positive": out["U"]["ROUTE-ACC"][0] <= 0 or se("U", "ROUTE-ACC") < 2,
              "D: ROUTE-ACC positive": se("D", "ROUTE-ACC") > 2,
              "U: nothing stable beyond accuracy": abs(pred["U"][sb][0]) < 0.05,
              "U: accuracy predicts new finds": pred["U"]["accuracy_predicts_new_finds"][0] > 0.5,
              "D: something stable beyond accuracy": pred["D"][sb][0] > 0.15,
              "C: something stable beyond accuracy": pred["C"][sb][0] > 0.15,
              "C: less once the family is taken out": pred["C"][sf][0] < pred["C"][sb][0] - 0.05}
    out["alarm_case"] = alarm_case()
    out["rescue_case"] = rescue_case()
    checks["rescue case"] = out["rescue_case"]
    checks["alarm case"] = out["alarm_case"]
    out["checks"] = {k: bool(v) for k, v in checks.items()}
    print(json.dumps(out, indent=1))
    sys.exit(0 if all(checks.values()) else 1)


if __name__ == "__main__":
    main()

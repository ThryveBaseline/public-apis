"""ASM-01 section 45.2: when re-drawing the answers over the answered places is exact. Exact enumeration on tiny worlds.

Synthetic. No reader, no benchmark, no result of any study. Written after the other lab's review of 08b3f0e3, which gave a
counterexample to the condition stated in section 43.4.

Setting (section 40). n units with fixed answers are laid over n places by an order sigma drawn uniformly (sigma[t] is the unit
at place t). A mask m (m[t] = 1 where the read at place t was answered) is drawn from a law P(m | sigma). The test re-draws the
answered units over the answered places, every arrangement equally likely, and leaves the unanswered places as they were. The
re-draw is exact for a world when, for every mask and every arrangement of the unanswered places, the arrangement of the answered
units is uniform given them. Since sigma is uniform, that holds exactly when P(m | sigma) does not change under any permutation of
sigma within the answered places of m: conditional assignment invariance.

For each world the file computes, exactly (fractions):
  marginal_product   whether the table P(answered | unit u at place t) is a product a(u) b(t) (every 2 x 2 minor zero); this is
                     what a check of interaction on a table of voids by kind of unit and stretch of the pass looks at
  uniform            whether the conditional arrangement is uniform in every group (the condition above)
  worst              the largest conditional probability of one arrangement, beside one over the size of its group

Expectations, written before any run of this file. All follow from the argument (S); none is a prediction about data.
  J1 S  the review's example (n = 2): marginals a product, not uniform; given both places answered, order 01 is certain.
  J2 S  independent answers with chance a(u) b(t): uniform.
  J3 S  independent answers where long units fail late only: neither a product nor uniform.
  J4 S  voids that follow the clock alone, places dependent on each other (a stretch goes silent together): uniform.
  J5 S  voids that follow the unit alone, units dependent on each other: uniform.
  J6 S  a stretch-wide outage times independent failures of units, independent of each other: uniform.
  J7 S  three places whose voids are linked through the order: marginals a product, not uniform.
  J8 S  an even mixture of two independent product laws (a fast and a slow session): uniform, and the marginal table is NOT a
        product, so a check of interaction would flag a world in which the re-draw is exact.

usage: python3 answered_joint.py [OUT.json]
"""
import itertools
import json
import sys
from fractions import Fraction as Fr

H = Fr(1, 2)


def bern(p, x):
    return p if x else 1 - p


def independent(prob):
    """P(m | sigma) for independent answers with chance prob(u, t)."""
    def law(sigma, m):
        out = Fr(1)
        for t, u in enumerate(sigma):
            out *= bern(prob(u, t), m[t])
        return out
    return law


def analyse(n, law):
    orders = list(itertools.permutations(range(n)))
    masks = list(itertools.product((0, 1), repeat=n))
    ps = Fr(1, len(orders))
    for s in orders:
        total = sum(law(s, m) for m in masks)
        assert total == 1, ("law does not sum to one", s, total)
    # marginal table P(answered | unit u at place t)
    M = [[Fr(0)] * n for _ in range(n)]
    for s in orders:
        for m in masks:
            p = ps * law(s, m)
            for t, u in enumerate(s):
                if m[t]:
                    M[u][t] += p
    M = [[M[u][t] / Fr(1, n) for t in range(n)] for u in range(n)]      # P(sigma[t] = u) = 1/n
    product = all(M[u][t] * M[v][w] == M[u][w] * M[v][t]
                  for u in range(n) for v in range(n) for t in range(n) for w in range(n))
    # groups: (mask, units at the unanswered places); members: arrangements of the answered units over the answered places
    groups = {}
    for s in orders:
        for m in masks:
            p = ps * law(s, m)
            if p == 0:
                continue
            key = (m, tuple(u if not m[t] else None for t, u in enumerate(s)))
            groups.setdefault(key, {})[s] = p
    uniform, worst, where = True, Fr(0), None
    for key, mem in groups.items():
        m = key[0]
        size = 1
        for k in range(1, sum(m) + 1):
            size *= k
        tot = sum(mem.values())
        for s, p in mem.items():
            c = p / tot
            if c != Fr(1, size):
                uniform = False
            if c - Fr(1, size) > worst:
                worst, where = c - Fr(1, size), (list(m), list(s), str(c), f"1/{size}")
    return dict(n=n, marginal_product=product, uniform=uniform,
                marginal_table=[[str(x) for x in row] for row in M],
                largest_excess_over_uniform=str(worst), at=where)


def review_example(sigma, m):
    if sigma == (0, 1):
        return H if m in ((1, 1), (0, 0)) else Fr(0)
    return H if m in ((1, 0), (0, 1)) else Fr(0)


def linked_three(sigma, m):
    """m0 is a fair coin; m1 = m0 xor [sigma0 > sigma1]; m2 = m1 xor [sigma1 > sigma2]."""
    m0 = m[0]
    m1 = m0 ^ int(sigma[0] > sigma[1])
    m2 = m1 ^ int(sigma[1] > sigma[2])
    return H if m == (m0, m1, m2) else Fr(0)


def clock_only(sigma, m):
    """Four places; the last two go silent together with chance 1/3; place 0 is void alone with chance 1/5, independently."""
    pair = Fr(1, 3) if (m[2], m[3]) == (0, 0) else (Fr(2, 3) if (m[2], m[3]) == (1, 1) else Fr(0))
    return pair * bern(Fr(4, 5), m[0]) * (1 if m[1] == 1 else 0)


def unit_only(sigma, m):
    """Units 2 and 3 are void together with chance 1/4; unit 0 is void alone with chance 1/3; unit 1 is always answered."""
    ans = {u: m[t] for t, u in enumerate(sigma)}
    pair = Fr(1, 4) if (ans[2], ans[3]) == (0, 0) else (Fr(3, 4) if (ans[2], ans[3]) == (1, 1) else Fr(0))
    return pair * bern(Fr(2, 3), ans[0]) * (1 if ans[1] == 1 else 0)


def outage_times_units(sigma, m):
    """A stretch-wide outage C (places 2 and 3 silent together with chance 1/4) times independent unit failures D(u) with chance
    of an answer a(u); the read at t is answered when C(t) and D(sigma[t])."""
    a = (Fr(1), Fr(3, 4), Fr(1, 2), Fr(2, 3))
    total = Fr(0)
    for c23, pc in ((0, Fr(1, 4)), (1, Fr(3, 4))):
        c = (1, 1, c23, c23)
        p = pc
        for t, u in enumerate(sigma):
            if c[t] == 0:
                p *= 1 if m[t] == 0 else 0
            else:
                p *= bern(a[u], m[t])
        total += p
    return total


def mixture(sigma, m):
    a1, b1 = (Fr(1), Fr(9, 10), Fr(4, 5), Fr(3, 5)), (Fr(1), Fr(1), Fr(9, 10), Fr(4, 5))
    a2, b2 = (Fr(1), Fr(1, 2), Fr(2, 5), Fr(1, 5)), (Fr(1), Fr(3, 4), Fr(1, 2), Fr(1, 4))
    return H * independent(lambda u, t: a1[u] * b1[t])(sigma, m) + H * independent(lambda u, t: a2[u] * b2[t])(sigma, m)


A4, B4 = (Fr(1), Fr(3, 4), Fr(1, 2), Fr(2, 3)), (Fr(1), Fr(4, 5), Fr(3, 5), Fr(1, 2))
WORLDS = [
    ("J1 the review's example", 2, review_example),
    ("J2 independent, chance a(u) b(t)", 4, independent(lambda u, t: A4[u] * B4[t])),
    ("J3 independent, long units fail late only", 4, independent(lambda u, t: H if (u >= 2 and t >= 2) else Fr(1))),
    ("J4 clock only, places dependent", 4, clock_only),
    ("J5 unit only, units dependent", 4, unit_only),
    ("J6 stretch-wide outage times independent unit failures", 4, outage_times_units),
    ("J7 three places linked through the order", 3, linked_three),
    ("J8 even mixture of two independent product laws", 4, mixture),
]


def main(a):
    out = {name: analyse(n, law) for name, n, law in WORLDS}
    r = lambda k: out[next(x for x in out if x.startswith(k))]
    j1 = r("J1")
    expected = {
        "J1 S review's example: product marginals, not uniform, order 01 certain given both answered":
            bool(j1["marginal_product"] and not j1["uniform"] and j1["at"] is not None and j1["at"][0] == [1, 1]
                 and j1["at"][2] == "1"),
        "J2 S independent product: uniform": bool(r("J2")["uniform"] and r("J2")["marginal_product"]),
        "J3 S independent non-product: neither product nor uniform": bool(not r("J3")["uniform"] and not r("J3")["marginal_product"]),
        "J4 S clock only with dependent places: uniform": bool(r("J4")["uniform"]),
        "J5 S unit only with dependent units: uniform": bool(r("J5")["uniform"]),
        "J6 S outage times independent unit failures: uniform": bool(r("J6")["uniform"]),
        "J7 S three places linked through the order: product marginals, not uniform":
            bool(r("J7")["marginal_product"] and not r("J7")["uniform"]),
        "J8 S mixture of two product laws: uniform, marginals not a product":
            bool(r("J8")["uniform"] and not r("J8")["marginal_product"]),
    }
    for name, row in out.items():
        print(f"{name:58s} product marginals {str(row['marginal_product']):5s} uniform {str(row['uniform']):5s}"
              f" largest excess {row['largest_excess_over_uniform']}")
    print("expectations:", json.dumps(expected, indent=1))
    if a:
        json.dump(dict(post_hoc=True, expectations_written_before_this_run=expected, worlds=out), open(a[0], "w"), indent=1)
    return 0 if all(expected.values()) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

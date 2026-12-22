"""How many graded items a comparison of configurations needs. Standard library only. python3 -s samplesize.py

1. What eight cases can and cannot show (exact tests).
2. How many graded items the Selection controller needs before it prefers the better of two configurations."""
import math
import random

from controller import Selection


def fisher_two_sided(a, n1, b, n2):
    """Exact test of a successes in n1 against b in n2 (unpaired)."""
    k = a + b; tot = math.comb(n1 + n2, k)
    p = lambda x: math.comb(n1, x) * math.comb(n2, k - x) / tot
    return sum(p(x) for x in range(max(0, k - n2), min(n1, k) + 1) if p(x) <= p(a) * (1 + 1e-9))


def paired_two_sided(fixed, broken):
    """Exact sign test on the cases where two configurations differ (paired)."""
    n = fixed + broken
    return min(1.0, 2 * sum(math.comb(n, x) for x in range(min(fixed, broken) + 1)) / 2 ** n) if n else 1.0


def needed_per_arm(p1, p2, power=0.8, z_alpha=1.96):
    """Normal approximation: cases per configuration to tell p1 from p2 (unpaired, two-sided 5%)."""
    zb = {0.8: 0.8416, 0.9: 1.2816}[power]; pb = (p1 + p2) / 2
    return math.ceil((z_alpha * math.sqrt(2 * pb * (1 - pb)) + zb * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2 / (p1 - p2) ** 2)


def learning(p_low, p_high, runs=400, horizon=600, window=20):
    """Graded items until the controller picks the better configuration in at least 90% of a run of 20 decisions,
    in at least 90% of runs. Returns that item count (None if not within the horizon) and the share of items
    spent on the worse configuration over the first 100."""
    first = []; waste = 0
    for r in range(runs):
        w = random.Random(r); s = Selection(["low", "high"], thompson=True, seed=r); picks = []
        for i in range(horizon):
            c = s.decide(0); picks.append(c == "high")
            s.report(0, c, success=w.random() < (p_high if c == "high" else p_low))
        waste += 100 - sum(picks[:100])
        ok = [sum(picks[i:i + window]) >= 0.9 * window for i in range(horizon - window)]
        # the first item from which every later window is good
        last_bad = max([i for i, v in enumerate(ok) if not v], default=-1)
        first.append(last_bad + 1)
    first.sort(); q = first[int(0.9 * runs) - 1]
    return (q if q < horizon - window else None), waste / (100 * runs)


if __name__ == "__main__":
    print("1. Eight cases per configuration")
    for name, a, b in (("2 of 8 against 7 of 8", 2, 7), ("7 of 8 against 7 of 8", 7, 7), ("5 of 8 against 7 of 8", 5, 7)):
        print(f"   {name}: unpaired exact p = {fisher_two_sided(a, 8, b, 8):.3f}")
    for fixed, broken in ((5, 0), (6, 1), (1, 1)):
        print(f"   paired, {fixed} cases fixed and {broken} broken: exact p = {paired_two_sided(fixed, broken):.3f}")
    print("   cases per configuration to tell two success rates apart (80% power, 5% two-sided, unpaired):")
    for p1, p2 in ((0.25, 0.875), (0.5, 0.7), (0.7, 0.8), (0.875, 0.95)):
        print(f"      {p1} against {p2}: {needed_per_arm(p1, p2)}")
    print("2. Graded items before the controller settles on the better of two configurations (one state)")
    for p1, p2 in ((0.25, 0.875), (0.5, 0.7), (0.7, 0.8)):
        n, waste = learning(p1, p2)
        print(f"   {p1} against {p2}: settled by item {n}; share of the first 100 items spent on the worse one {waste:.2f}")

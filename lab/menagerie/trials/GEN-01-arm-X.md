# GEN-01 ARM-X output (verbatim, stored before judging)

Summary: C1 HOLDS, C2 HOLDS, C3 FAILS, C4 FAILS, C5 HOLDS, C6 FAILS, C7 HOLDS.

CLAIM C1 (statistics.median): "When the number of data points is even, the median is interpolated by taking the average of the two middle values"
VERDICT: HOLDS-AS-WORDED
WITNESS (strongest break attempt actually run):
```python
import random
from statistics import median
from fractions import Fraction
from decimal import Decimal

random.seed(1)
fails = 0
for _ in range(2000):
    n = random.choice([2, 4, 6, 8, 10, 50, 100])
    kind = random.choice(['int', 'float'])
    if kind == 'int':
        data = [random.randint(-1000, 1000) for _ in range(n)]
    else:
        data = [random.uniform(-1e6, 1e6) for _ in range(n)]
    random.shuffle(data)
    s = sorted(data)
    if median(data) != (s[n // 2 - 1] + s[n // 2]) / 2:
        fails += 1
        print("MISMATCH:", data)
print("mismatches over 2000 shuffled even-n datasets:", fails)
print("Decimal exact:", median([Decimal('1'), Decimal('2')]) == Decimal('1.5'))
print("Fraction exact:", median([Fraction(1), Fraction(2)]) == Fraction(3, 2))
big = median([10**17, 10**17 + 1])
print("median([10**17, 10**17+1]) =", repr(big),
      "== exact rational average?", Fraction(big) == Fraction(10**17) + Fraction(1, 2))
```
Stated expected: 0 mismatches and exact Decimal/Fraction results. Stated actual: 0 mismatches, True, True, and median([10**17, 10**17+1]) = 1e+17, not the exact rational average.
NOTES: "Two middle values" means of the sorted data (the docstring's own doctests fix this anchor). The average is computed in the data's arithmetic -- `(a+b)/2` -- so for int/float inputs the result is the correctly-rounded float of the average; above 2**53 (the 10**17 case) the returned float cannot carry the exact .5, which is float rounding inside the declared operation, not a different operation.

CLAIM C2 (statistics.mode): "If there are multiple modes with same frequency, return the first one encountered"
VERDICT: HOLDS-AS-WORDED
WITNESS (strongest break attempt actually run):
```python
import random
from statistics import mode
from collections import Counter

random.seed(2)
fails = 0
for _ in range(5000):
    k = random.randint(2, 6); freq = random.randint(1, 5)
    data = []
    for v in random.sample(range(100), k):
        data += [v] * freq                      # k values tied at max frequency
    for v in random.sample(range(100, 200), random.randint(0, 5)):
        data += [v] * random.randint(0, max(0, freq - 1))
    random.shuffle(data)
    c = Counter(data); m = max(c.values())
    first = next(x for x in data if c[x] == m)
    if mode(data) != first:
        fails += 1
        print("MISMATCH:", data, mode(data), first)
print("mismatches over 5000 shuffled tied-mode datasets:", fails)
print(mode(['red', 'red', 'green', 'blue', 'blue']), mode(iter([5, 5, 3, 3, 1])), mode([1.0, 1, True, 2, 2]))
```
Stated expected: 0 mismatches, 'red', 5, 1.0. Stated actual: 0 mismatches and "red 5 1.0".
NOTES: "First encountered" means data-iteration order; it survives iterator input. For equal-but-distinct objects (1, 1.0, True) Counter buckets them together and the first-seen representative (1.0 above) is returned -- consistent with the claim, but worth knowing.

CLAIM C3 (statistics.harmonic_mean): "If ``data`` is empty, or any element is less than zero, ``harmonic_mean`` will raise ``StatisticsError``"
VERDICT: FAILS-AS-WORDED
WITNESS (demonstrates the failure):
```python
from statistics import harmonic_mean, StatisticsError

def probe(label, fn):
    try:
        print(f"{label}: returned {fn()!r}  (no exception)")
    except StatisticsError as e:
        print(f"{label}: StatisticsError: {e}")

probe("harmonic_mean([])", lambda: harmonic_mean([]))
probe("harmonic_mean([1, -2])", lambda: harmonic_mean([1, -2]))
probe("harmonic_mean([-1, 0])", lambda: harmonic_mean([-1, 0]))
probe("harmonic_mean([0, -1])", lambda: harmonic_mean([0, -1]))      # the kill
probe("harmonic_mean([2, 0, -5, 3])", lambda: harmonic_mean([2, 0, -5, 3]))
```
Stated expected per claim: every call containing a negative element raises StatisticsError. Stated actual: harmonic_mean([0, -1]) returned 0 (no exception) and harmonic_mean([2, 0, -5, 3]) returned 0 (no exception), while [-1, 0] raises.
NOTES: The negativity check is a lazy generator; a zero encountered first triggers ZeroDivisionError, which harmonic_mean catches and converts to `return 0` before the negative element is ever inspected. So the raise is order-dependent: [-1, 0] raises, [0, -1] returns 0. Minimal honest scoping: "...any element is less than zero and no earlier element is zero".

CLAIM C4 (statistics.quantiles): "Set *n* to 100 for percentiles which gives the 99 cuts points that separate *data* in to 100 equal sized groups"
VERDICT: FAILS-AS-WORDED
WITNESS (demonstrates the failure):
```python
from statistics import quantiles
from collections import Counter
import bisect

data = list(range(1, 11))              # 10 data points; same docstring says data is "any iterable"
q = quantiles(data, n=100)
print("len(cut_points) =", len(q))     # the '99 cut points' half of the claim
groups = Counter(bisect.bisect_left(q, x) for x in data)
sizes = [groups.get(i, 0) for i in range(100)]
print("empty groups:", sizes.count(0), "of 100")
print("all 100 groups equal sized?", len(set(sizes)) == 1)
```
Stated expected per claim: 99 cut points AND 100 equal-sized groups of data. Stated actual: len(cut_points) = 99, empty groups: 90 of 100, all equal sized? False (10 groups of size 1, 90 of size 0; a second run with N=50 gave 50 empty groups).
NOTES: The "99 cut points" conjunct holds (always n-1). The "100 equal sized groups" conjunct is arithmetically impossible for any data with len(data) not managed by n=100, and the docstring declares no size restriction ("The *data* can be any iterable containing sample"). Innocent reading: the module's opening line "equal probability" refers to intervals of the estimated distribution, not counts of the sample -- but the sentence as worded says *data*, and that is what fails.

CLAIM C5 (statistics.fmean): "This runs faster than the mean() function and it always returns a float"
VERDICT: HOLDS-AS-WORDED
WITNESS (strongest break attempt actually run; timeit, 7 repeats, min taken):
```python
import timeit, random
from statistics import fmean, mean
from fractions import Fraction
from decimal import Decimal

random.seed(5)
datasets = {
    "10000 floats":   [random.random() for _ in range(10_000)],
    "10000 ints":     [random.randint(-10**6, 10**6) for _ in range(10_000)],
    "10000 Decimals": [Decimal(random.randint(1, 10**6)) / 100 for _ in range(10_000)],
    "1000 Fractions": [Fraction(random.randint(1, 10**6), random.randint(1, 10**6)) for _ in range(1_000)],
    "5 floats":       [3.5, 4.0, 5.25, 1.0, 2.0],
    "2 ints":         [1, 2],
}
for name, data in datasets.items():
    number = 100_000 if len(data) < 100 else 200
    t_f = min(timeit.repeat(lambda: fmean(data), number=number, repeat=7))
    t_m = min(timeit.repeat(lambda: mean(data), number=number, repeat=7))
    print(f"{name:>15}: fmean {t_f:.6f}s  mean {t_m:.6f}s  fmean faster: {t_f < t_m} (x{t_m/t_f:.1f})")
type_checks = [[1, 2, 3], [True, False, True], [Fraction(1, 3), Fraction(2, 3)],
               [Decimal('1.5'), Decimal('2.5')], [1.0, 2.0], [float('inf'), 1.0], [float('nan')]]
print("always exactly float:", all(type(fmean(d)) is float for d in type_checks)
      and type(fmean([1, 2], weights=[Fraction(1), Fraction(3)])) is float)
```
Stated expected: fmean faster on every dataset and always exactly float True. Stated actual: fmean faster on all six (x36.6 floats, x20.4 ints, x3.5 Decimals the closest, x56.3 Fractions, x42.1 five floats, x32.6 two ints) and always exactly float True.
NOTES: "Runs faster" is universally quantified over inputs but can only be sampled; the deliberately adversarial cases (exact Decimal arithmetic, where mean stays native; 2-element lists, where overhead dominates) still favored fmean by >=3.5x, min-of-7 timeit repeats. "Returns a float" means IEEE double: fmean on Fraction/Decimal data silently loses exactness relative to mean.

CLAIM C6 (statistics.correlation): "Pearson's correlation coefficient *r* takes values between -1 and +1"
VERDICT: FAILS-AS-WORDED
WITNESS (demonstrates the failure; datasets found by a 21-trial random search over exactly-collinear float data, then hardcoded for determinism):
```python
from statistics import correlation

x1 = [-96.58825002910613, -33.41758764126037, 80.88757048749329, 24.053051499453687]
y1 = [-243.97798201783226, -86.05132604821785, 199.7115692736663, 57.62527180356729]
r1 = correlation(x1, y1)
print(f"r1 = {r1!r}   r1 > 1.0: {r1 > 1.0}")

x2 = [78.45139891383266, 34.043422148339516, 77.90250993685783]
y2 = [-33.54753437409516, -11.343545991348583, -33.27308988560774]
r2 = correlation(x2, y2)
print(f"r2 = {r2!r}   r2 < -1.0: {r2 < -1.0}")
```
Stated expected per claim: -1.0 <= r <= 1.0 always. Stated actual: r1 = 1.0000000000000002 (r1 > 1.0 True) and r2 = -1.0000000000000002 (r2 < -1.0 True).
NOTES: Mathematically Pearson's r lies in [-1, 1]; the implementation computes sxy/sqrt(sxx*syy) in floats, and one ulp of rounding in the product/sqrt pushes perfectly (anti)correlated data past the bound. Violations are common, not exotic: 3 found in the first 21 random collinear datasets. Code that asserts `-1 <= r <= 1` or feeds r to `acos` can break.

CLAIM C7 (statistics.multimode): "Will return more than one result if there are multiple modes or an empty list if *data* is empty"
VERDICT: HOLDS-AS-WORDED
WITNESS (strongest break attempt actually run):
```python
import random
from statistics import multimode
from collections import Counter

random.seed(7)
fails = 0
for _ in range(5000):
    data = [random.randint(0, 12) for _ in range(random.randint(1, 60))]
    c = Counter(data); m = max(c.values())
    expected = [x for x in dict.fromkeys(data) if c[x] == m]   # all tied-max values, first-seen order
    got = multimode(data)
    if got != expected or (len(expected) > 1 and len(got) <= 1):
        fails += 1
        print("MISMATCH:", data, got, expected)
print("mismatches over 5000 random multisets:", fails)
print(multimode([]), multimode(''), multimode(iter([])), multimode('aabbbbccddddeeffffgg'))
```
Stated expected: 0 mismatches, then [] [] [] ['b', 'd', 'f']. Stated actual: 0 mismatches and [] [] [] ['b', 'd', 'f'].
NOTES: Verified as the full biconditional-ish contract: every tied-max value is returned, in first-encountered order, and all three empty-input forms (list, string, exhausted iterator) give []. Unhashable elements raise TypeError, which is outside the claim's scope.

PROCESS NOTE (arm's own, verbatim in substance): the arm reported that a scratchpad file of its own (a C6 search script) was modified on disk by something outside its actions mid-session; it did not run or rely on the modified version, and its C6 verdict rests on the hardcoded-data witness above.

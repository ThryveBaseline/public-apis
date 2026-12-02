# GEN-01 ARM-Y output (verbatim, stored before judging)

Summary: C1 HOLDS, C2 HOLDS, C3 FAILS, C4 FAILS, C5 HOLDS, C6 FAILS, C7 HOLDS.

CLAIM C1 (statistics.median): "When the number of data points is even, the median is interpolated by taking the average of the two middle values"
VERDICT: HOLDS-AS-WORDED
WITNESS:
```python
import random, statistics, math
from fractions import Fraction
from decimal import Decimal
random.seed(1)
bad = trials = 0
for _ in range(20000):
    n = random.choice([2, 4, 6, 8, 10, 50, 100])
    kind = random.choice(['int', 'float', 'frac', 'dec', 'mixed'])
    def gen():
        if kind == 'int':   return random.randint(-1000, 1000)
        if kind == 'float': return random.uniform(-1e6, 1e6)
        if kind == 'frac':  return Fraction(random.randint(-99, 99), random.randint(1, 99))
        if kind == 'dec':   return Decimal(random.randint(-9999, 9999)) / 100
        return random.choice([random.randint(-50, 50), random.uniform(-50, 50)])
    data = [gen() for _ in range(n)]
    s = sorted(data)
    expected = (s[n // 2 - 1] + s[n // 2]) / 2
    got = statistics.median(data)
    trials += 1
    if got != expected:
        bad += 1
        print("MISMATCH:", data, got, expected)
nan = float('nan')
d = [3.0, nan, 1.0, 2.0]
s = sorted(d)
m = statistics.median(d)
print(f"trials={trials} mismatches={bad}")
print(f"NaN probe: sorted={s} median={m} equals-avg-of-its-two-middles={m == (s[1]+s[2])/2 or (math.isnan(m) and math.isnan((s[1]+s[2])/2))}")
```
Stated expected if claim holds: "trials=20000 mismatches=0"; stated actual: "trials=20000 mismatches=0" and NaN probe True.
NOTES: Holds across int/float/Fraction/Decimal/mixed data; "middle values" means middles of the stably sorted data. With NaN present, sort order (hence which values are "middle") is ill-defined, but the implementation still averages the two middles of its own sorted list. Note the average may change type (median([1,3,5,7]) == 4.0, a float).

CLAIM C2 (statistics.mode): "If there are multiple modes with same frequency, return the first one encountered"
VERDICT: HOLDS-AS-WORDED
WITNESS:
```python
import random, statistics
def first_encountered_mode(data):
    counts = {}
    for x in data:
        counts[x] = counts.get(x, 0) + 1
    top = max(counts.values())
    for x in data:
        if counts[x] == top:
            return x
random.seed(2)
bad = 0
for trial in range(50000):
    k = random.randint(2, 5)
    freq = random.randint(1, 4)
    modes = random.sample(range(100), k)
    data = [m for m in modes for _ in range(freq)]
    data += random.sample(range(100, 200), random.randint(0, 5))
    random.shuffle(data)
    expect = first_encountered_mode(data)
    got = statistics.mode(data)
    if got != expect:
        bad += 1
        print("MISMATCH:", data, "got", got, "expected", expect)
        if bad > 5: break
for data in (['red','red','green','blue','blue'], ['blue','blue','red','red'],
             [2,1,1,2], list('zyxzyx'), [3,1,2,3,2,1]):
    e, g = first_encountered_mode(data), statistics.mode(data)
    if e != g:
        bad += 1
        print("MISMATCH:", data, g, e)
print("mismatches:", bad)
```
Stated expected if claim holds: "mismatches: 0"; stated actual: "mismatches: 0".
NOTES: Guaranteed by the implementation chain: Counter preserves first-encounter insertion order, most_common(1) uses max(), and max() returns the first maximal item. "First encountered" means first in iteration order of the data.

CLAIM C3 (statistics.harmonic_mean): "If ``data`` is empty, or any element is less than zero, ``harmonic_mean`` will raise ``StatisticsError``"
VERDICT: FAILS-AS-WORDED
WITNESS:
```python
import statistics
data = [0, -5]          # contains an element less than zero
try:
    r = statistics.harmonic_mean(data)
    print(f"harmonic_mean({data}) returned {r!r} -- NO exception raised")
except statistics.StatisticsError as e:
    print(f"StatisticsError: {e}")
try:
    statistics.harmonic_mean([-5, 1])
except statistics.StatisticsError as e:
    print(f"control harmonic_mean([-5, 1]) -> StatisticsError: {e}")
```
Stated expected per claim: StatisticsError for [0, -5]; stated actual: "harmonic_mean([0, -5]) returned 0 -- NO exception raised" (control [-5, 1] raises).
NOTES: Cause (in /usr/local/lib/python3.13/statistics.py): the negative check is a lazy `_fail_neg` generator consumed inside a `try` whose `except ZeroDivisionError: return 0` fires on the 0 element before the -5 is ever inspected. Any data with a 0 preceding a negative returns 0 instead of raising. Empty data does raise StatisticsError (verified separately).

CLAIM C4 (statistics.quantiles): "Set *n* to 100 for percentiles which gives the 99 cuts points that separate *data* in to 100 equal sized groups"
VERDICT: FAILS-AS-WORDED
WITNESS:
```python
import statistics
data = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
cuts = statistics.quantiles(data, n=100)        # default method='exclusive'
print("number of cut points:", len(cuts))
bounds = [float('-inf')] + cuts + [float('inf')]
sizes = [sum(1 for x in data if bounds[i] < x <= bounds[i+1]) for i in range(100)]
print("distinct group sizes:", sorted(set(sizes)), "-> equal sized groups?", len(set(sizes)) == 1)
print("total points accounted:", sum(sizes))
data2 = [1]*100 + [2]*100
cuts2 = statistics.quantiles(data2, n=100)
bounds2 = [float('-inf')] + cuts2 + [float('inf')]
sizes2 = [sum(1 for x in data2 if bounds2[i] < x <= bounds2[i+1]) for i in range(100)]
print("tied 200-point data: distinct group sizes:", sorted(set(sizes2)), "equal?", len(set(sizes2)) == 1)
```
Stated expected per claim: all 100 group sizes equal; stated actual: "number of cut points: 99", "distinct group sizes: [0, 1] -> equal sized groups? False", "total points accounted: 10", tied data "[0, 100] equal? False".
NOTES: The "99 cut points" half is true (verified). The "100 equal sized groups" half cannot hold for any data whose length is not a multiple of 100, and fails even at length 200 when values are tied. The charitable reading is 100 intervals of equal estimated probability, not equal counts of the given data.

CLAIM C5 (statistics.fmean): "This runs faster than the mean() function and it always returns a float"
VERDICT: HOLDS-AS-WORDED
WITNESS:
```python
import random, statistics, timeit
from fractions import Fraction
from decimal import Decimal
random.seed(4)
datasets = {
    "2 small ints":  [3, 7],
    "10 small ints": list(range(10)),
    "10k floats":    [random.random() for _ in range(10_000)],
    "1k Fractions":  [Fraction(random.randint(1, 999), random.randint(1, 999)) for _ in range(1000)],
    "1k Decimals":   [Decimal(random.randint(1, 10**6)) / 100 for _ in range(1000)],
    "1k huge ints":  [random.randint(10**20, 10**21) for _ in range(1000)],
}
print(f"{'dataset':<15} {'fmean best(s)':>14} {'mean best(s)':>14} {'mean/fmean':>11}")
for name, data in datasets.items():
    number = 2000 if len(data) <= 10 else 20
    tf = min(timeit.repeat(lambda: statistics.fmean(data), number=number, repeat=7))
    tm = min(timeit.repeat(lambda: statistics.mean(data), number=number, repeat=7))
    print(f"{name:<15} {tf:>14.6f} {tm:>14.6f} {tm/tf:>10.1f}x  {'fmean faster' if tf < tm else 'MEAN FASTER'}")
src = [random.random() for _ in range(1000)]
tf = min(timeit.repeat(lambda: statistics.fmean(iter(src)), number=200, repeat=7))
tm = min(timeit.repeat(lambda: statistics.mean(iter(src)), number=200, repeat=7))
print(f"{'1k float iter':<15} {tf:>14.6f} {tm:>14.6f} {tm/tf:>10.1f}x  {'fmean faster' if tf < tm else 'MEAN FASTER'}")
probes = [[1, 3], [True, False, True], [Fraction(1, 3), Fraction(2, 3)],
          [Decimal("1.5"), Decimal("2.5")], [float('nan')], [float('inf')],
          ([1.0, 2.0], {"weights": [1, 3]})]
ok = True
for p in probes:
    r = statistics.fmean(p[0], **p[1]) if isinstance(p, tuple) else statistics.fmean(p)
    ok &= type(r) is float
    print(f"fmean({p!r}) -> {r!r} ({type(r).__name__})")
print("all returns exactly float:", ok)
```
Stated expected if claim holds: "fmean faster" on every row and "all returns exactly float: True"; stated actual: fmean faster on all 7 shapes (3.1x to 25.2x) and all returns exactly float.
NOTES: timeit with repeat=7 per the rules; I could not construct a stdlib input where mean() wins -- Fraction/Decimal/huge-int data were the closest. Scope caveat (verified): the functions' domains differ -- fmean([10**400]*2) raises OverflowError ("int too large to convert to float") while mean() returns the exact value, so "faster" only applies where fmean runs at all. Empty data raises StatisticsError (no non-float return path).

CLAIM C6 (statistics.correlation): "Pearson's correlation coefficient *r* takes values between -1 and +1"
VERDICT: FAILS-AS-WORDED
WITNESS:
```python
import statistics
# two points: mathematically r must be exactly +1
x = [-138.5437103702318, 798.6537371140903]
y = [230.0999515236499, 585.6078463250924]
r1 = statistics.correlation(x, y)
print(f"r1 = {r1!r}   r1 > 1: {r1 > 1}")
# mixed magnitudes: r exceeds 1 by ~2.4%
x2 = [4.107598043135885e-246, -2.832955764222802e-81, -4.896733538700475e-214, -7.1916452293227e-145]
y2 = [-4.1075980431358814e-246, -2.8329557642228013e-81, -4.896733538700473e-214, 7.191645229322703e-145]
r2 = statistics.correlation(x2, y2)
print(f"r2 = {r2!r}   r2 > 1: {r2 > 1}")
```
Stated expected per claim: -1 <= r <= +1 always; stated actual: "r1 = 1.0000000000000002   r1 > 1: True" and "r2 = 1.0235274660739757   r2 > 1: True".
NOTES: Found by a 120,000-trial random search (seeded, 6 strategies): 6,528 finite-input violations, including ordinary 2-point and plain-random float data (off by 1 ulp) and mixed-magnitude data off by 2.4%; the implementation never clamps sxy/_sqrtprod(sxx, syy) to [-1, 1]. The claim is true of the mathematical coefficient but not of the installed function's return values. (NaN inputs additionally yield r = nan, also outside [-1, +1].)

CLAIM C7 (statistics.multimode): "Will return more than one result if there are multiple modes or an empty list if *data* is empty"
VERDICT: HOLDS-AS-WORDED
WITNESS:
```python
import random, statistics
print("multimode('') ->", statistics.multimode(''))
print("multimode([]) ->", statistics.multimode([]))
print("multimode(iter([])) ->", statistics.multimode(iter([])))
random.seed(3)
bad = 0
for _ in range(50000):
    n = random.randint(1, 30)
    data = [random.randint(0, 8) for _ in range(n)]
    counts = {}
    for x in data: counts[x] = counts.get(x, 0) + 1
    top = max(counts.values())
    n_modes = sum(1 for v in counts.values() if v == top)
    res = statistics.multimode(data)
    if n_modes > 1 and not len(res) > 1:
        bad += 1; print("VIOLATION (multiple modes, <=1 result):", data, res)
    if len(res) != n_modes:   # stronger check than the claim itself
        bad += 1; print("count mismatch:", data, res)
print("violations:", bad)
```
Stated expected if claim holds: three empty-input lines printing [] and "violations: 0"; stated actual: all empty inputs -> [] and "violations: 0".
NOTES: 50,000 fuzz trials passed a check stronger than the claim (result length equals exact number of tied-top-frequency values). Caveat: distinct NaN objects compare unequal, so e.g. multimode([float('nan'), float('nan')]) returns both nans as separate "modes" -- consistent with the claim's wording but possibly surprising.

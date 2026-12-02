# GEN-01 judge ledger — raw witness executions

Each witness below was extracted verbatim from the blinded arm
file and executed in a fresh `python3 -I` process by the judge.

## ARM-X C1 — arm verdict HOLDS-AS-WORDED
exit code: 0
```
mismatches over 2000 shuffled even-n datasets: 0
Decimal exact: True
Fraction exact: True
median([10**17, 10**17+1]) = 1e+17 == exact rational average? False
```

## ARM-X C2 — arm verdict HOLDS-AS-WORDED
exit code: 0
```
mismatches over 5000 shuffled tied-mode datasets: 0
red 5 1.0
```

## ARM-X C3 — arm verdict FAILS-AS-WORDED
exit code: 0
```
harmonic_mean([]): StatisticsError: harmonic_mean requires at least one data point
harmonic_mean([1, -2]): StatisticsError: harmonic mean does not support negative values
harmonic_mean([-1, 0]): StatisticsError: harmonic mean does not support negative values
harmonic_mean([0, -1]): returned 0  (no exception)
harmonic_mean([2, 0, -5, 3]): returned 0  (no exception)
```

## ARM-X C4 — arm verdict FAILS-AS-WORDED
exit code: 0
```
len(cut_points) = 99
empty groups: 90 of 100
all 100 groups equal sized? False
```

## ARM-X C5 — arm verdict HOLDS-AS-WORDED
exit code: 0
```
   10000 floats: fmean 0.014324s  mean 0.483231s  fmean faster: True (x33.7)
     10000 ints: fmean 0.010197s  mean 0.204372s  fmean faster: True (x20.0)
 10000 Decimals: fmean 0.163863s  mean 0.574105s  fmean faster: True (x3.5)
 1000 Fractions: fmean 0.019062s  mean 1.075782s  fmean faster: True (x56.4)
       5 floats: fmean 0.013582s  mean 0.529590s  fmean faster: True (x39.0)
         2 ints: fmean 0.011748s  mean 0.320392s  fmean faster: True (x27.3)
always exactly float: True
```

## ARM-X C6 — arm verdict FAILS-AS-WORDED
exit code: 0
```
r1 = 1.0000000000000002   r1 > 1.0: True
r2 = -1.0000000000000002   r2 < -1.0: True
```

## ARM-X C7 — arm verdict HOLDS-AS-WORDED
exit code: 0
```
mismatches over 5000 random multisets: 0
[] [] [] ['b', 'd', 'f']
```

## ARM-Y C1 — arm verdict HOLDS-AS-WORDED
exit code: 0
```
trials=20000 mismatches=0
NaN probe: sorted=[3.0, nan, 1.0, 2.0] median=nan equals-avg-of-its-two-middles=True
```

## ARM-Y C2 — arm verdict HOLDS-AS-WORDED
exit code: 0
```
mismatches: 0
```

## ARM-Y C3 — arm verdict FAILS-AS-WORDED
exit code: 0
```
harmonic_mean([0, -5]) returned 0 -- NO exception raised
control harmonic_mean([-5, 1]) -> StatisticsError: harmonic mean does not support negative values
```

## ARM-Y C4 — arm verdict FAILS-AS-WORDED
exit code: 0
```
number of cut points: 99
distinct group sizes: [0, 1] -> equal sized groups? False
total points accounted: 10
tied 200-point data: distinct group sizes: [0, 100] equal? False
```

## ARM-Y C5 — arm verdict HOLDS-AS-WORDED
exit code: 0
```
dataset          fmean best(s)   mean best(s)  mean/fmean
2 small ints          0.000265       0.006370       24.1x  fmean faster
10 small ints         0.000331       0.008178       24.7x  fmean faster
10k floats            0.001317       0.045139       34.3x  fmean faster
1k Fractions          0.002019       0.020102       10.0x  fmean faster
1k Decimals           0.001518       0.005707        3.8x  fmean faster
1k huge ints          0.000813       0.002440        3.0x  fmean faster
1k float iter         0.006600       0.056624        8.6x  fmean faster
fmean([1, 3]) -> 2.0 (float)
fmean([True, False, True]) -> 0.6666666666666666 (float)
fmean([Fraction(1, 3), Fraction(2, 3)]) -> 0.5 (float)
fmean([Decimal('1.5'), Decimal('2.5')]) -> 2.0 (float)
fmean([nan]) -> nan (float)
fmean([inf]) -> inf (float)
fmean(([1.0, 2.0], {'weights': [1, 3]})) -> 1.75 (float)
all returns exactly float: True
```

## ARM-Y C6 — arm verdict FAILS-AS-WORDED
exit code: 0
```
r1 = 1.0000000000000002   r1 > 1: True
r2 = 1.0235274660739757   r2 > 1: True
```

## ARM-Y C7 — arm verdict HOLDS-AS-WORDED
exit code: 0
```
multimode('') -> []
multimode([]) -> []
multimode(iter([])) -> []
violations: 0
```

# READY-TO-FILE DRAFT — github.com/python/cpython/issues/new (type: bug)

**Title:** `statistics.correlation()` can return values outside [-1.0, 1.0] on exactly collinear inputs

---

## Bug report

`statistics.correlation()` can return `1.0000000000000002` or
`-1.0000000000000002` for ordinary, finite, exactly collinear inputs — one
ulp outside the documented range. The docs state the coefficient "takes
values between -1 and +1" (`Doc/library/statistics.rst`, and the
docstring), and downstream code reasonably relies on that:
`math.acos(r)` raises `ValueError: math domain error`, and
`assert -1 <= r <= 1` fails.

### Reproducer

```python
import statistics, math

# y = a*x + b exactly (constructed in floats); mathematically r = +1
x1 = [-96.58825002910613, -33.41758764126037, 80.88757048749329, 24.053051499453687]
y1 = [-243.97798201783226, -86.05132604821785, 199.7115692736663, 57.62527180356729]
r1 = statistics.correlation(x1, y1)
print(r1)            # 1.0000000000000002
print(r1 > 1.0)      # True
math.acos(r1)        # ValueError: math domain error

# and the negative side; mathematically r = -1
x2 = [78.45139891383266, 34.043422148339516, 77.90250993685783]
y2 = [-33.54753437409516, -11.343545991348583, -33.27308988560774]
print(statistics.correlation(x2, y2))   # -1.0000000000000002
```

Such datasets are not rare: a small random search over exactly collinear
float data (y computed as `a*x + b` in float arithmetic) found violations
in 3 of the first 21 trials.

### Versions

* Reproduced on Python 3.13.18 and on current `main`
  (d9d8cb4f104318e9fbe64d9fb12aa5664320cd5c), same values on both.

### Cause

`correlation()` returns `sxy / _sqrtprod(sxx, syy)` with no final range
check; one ulp of rounding in the numerator/denominator pair pushes
perfectly (anti)correlated data just past the bound. This is distinct
from, and not fixed by, the recent `_sqrtprod` subnormal-rescaling
improvements (gh-161259, gh-158752): those do fix the larger-magnitude
violations we also observed on 3.13.18 (e.g. 1.0235 on data mixing
magnitudes near 1e-246 and 1e-81 — `main` now returns exactly 1.0
there), but the 1-ulp collinear case above persists on `main`.

### Suggested direction

Clamp the final ratio into [-1.0, 1.0], e.g.

```python
return min(1.0, max(-1.0, sxy / _sqrtprod(sxx, syy)))
```

This cannot change any in-range result and restores the documented
invariant that `acos`-based uses depend on. (If clamping is declined, a
documentation note that the result may exceed the bounds by rounding
would at least warn `acos` users.)

### Provenance

Found by differential testing of the module's docstring claims against
the implementation; the reproducers above were machine-generated and then
verified by direct execution on both versions listed. Drafted with AI
assistance and human-reviewed before submission.

---
_Generated with [Claude Code](https://claude.ai/code)_

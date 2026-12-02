# READY-TO-FILE DRAFT — github.com/python/cpython/issues/new (type: docs)

**Title:** doc: `statistics.quantiles()` "100 equal sized groups" overstates what the cut points do to *data*

---

## Documentation issue

Both `Doc/library/statistics.rst` and the `quantiles()` docstring say:

> Set *n* to 100 for percentiles which gives the 99 cuts points that
> separate *data* into 100 equal sized groups.

Read as a statement about the supplied *data*, this cannot hold except
when `len(data)` cooperates with *n*, and it fails even then under ties:

```python
import statistics
data = list(range(1, 11))                 # 10 data points
cuts = statistics.quantiles(data, n=100)  # 99 cut points, as promised
# but 90 of the 100 groups are empty and 10 contain one point each

data2 = [1]*100 + [2]*100                 # 200 points, n divides len
cuts2 = statistics.quantiles(data2, n=100)
# group sizes are 0 and 100 — nowhere near equal
```

The opening line of the same entry already has the accurate framing:
"Divide *data* into *n* continuous intervals with **equal probability**"
— i.e. equal probability under the estimated distribution, not equal
counts of the sample.

### Suggested rewording

> Set *n* to 100 for percentiles which gives the 99 cut points that
> divide the estimated distribution into 100 intervals of equal
> probability.

(Also fixes the standing typo "cuts points". The parallel sentence in
`NormalDist.quantiles()` is fine as-is: a continuous distribution really
is divided into equal-probability groups.)

### Versions

Wording present on current `main`
(d9d8cb4f104318e9fbe64d9fb12aa5664320cd5c) in both
`Doc/library/statistics.rst` and `Lib/statistics.py`.

### Provenance

Found by differential testing of the module's docstring claims against
the implementation; verified by direct execution. Drafted with AI
assistance and human-reviewed before submission.

---
_Generated with [Claude Code](https://claude.ai/code)_

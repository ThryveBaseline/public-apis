# Upstream status — GEN-01 CPython findings (2026-12-02)

Chris authorized upstream reporting ("Go ahead"). Due diligence performed
before any filing:

| GEN-01 finding | On main (d9d8cb4)? | Existing upstream issue | Action |
|---|---|---|---|
| `harmonic_mean([0, -1])` returns 0, no raise (order-dependent guard) | Still present | **gh-82563 / bpo-38382, closed 2019 as "not a bug"** by a core developer after 23 messages and 3 PRs | **Withdrawn from filing** — independently rediscovered a settled upstream decision; relitigating would be noise |
| `correlation()` outside [-1, 1]: 1-ulp on collinear data | **Still present** (both signs; `math.acos` raises) | None found (searched; gh-161259/gh-158752 are the tiny-input accuracy fixes, gh-162743 is a sign error — different) | **File**: draft in `cpython-correlation-issue.md` |
| `correlation()` outside [-1, 1]: 2.4% on mixed magnitudes | **Fixed on main** (returns exactly 1.0; `_sqrtprod` subnormal rescaling) | gh-161259 / gh-158752 (closed) | Credited in the correlation draft as already fixed; no separate filing |
| `quantiles` "100 equal sized groups" doc overstatement | Unchanged on main (`statistics.rst` + docstring) | None found | **File**: draft in `cpython-quantiles-docs-issue.md` |

Filing mechanics: this session's GitHub credentials are scoped to the lab
repository; attaching python/cpython with write access was denied by the
permission layer, and the denial was not worked around. Both drafts are
complete and ready to paste at github.com/python/cpython/issues/new, or
can be filed by this session if the permission is granted later. Each
draft carries a provenance section (differential testing, AI-assisted,
human-reviewed) per upstream norms for AI-assisted reports.

Verification trail: witnesses executed against the installed 3.13.18 and
against a standalone copy of main's `Lib/statistics.py`
(dev-only `sinpi`-family imports stubbed; untouched code paths exercised).
Duplicate search via the GitHub search API (issue bodies retrieved for
the decisive case). CPython checkout: blobless sparse clone, `Lib/` and
`Doc/library/` only.

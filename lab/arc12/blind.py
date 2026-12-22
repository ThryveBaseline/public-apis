"""ARC-12: loader for the blind authors' rules, with the registered vetting (PREREG.md section 4).

Reads blind/author1.py, blind/author2.py, ... in that order. Each file is an author's code block, verbatim,
under the single line "import numpy as np", and defines WORLDS = [(name, lambda x, y, u, a, c: ...), ...].
A rule is kept unless:
  1. it raises, or returns something other than integers, or gives different values with Python integers and
     with integer arrays, anywhere on the domain (x, y, u in 0..6; a, c in 1..6);
  2. it ignores u for every (a, c), or ignores both x and y for every (a, c);
  3. it is affine in x and u alone for every (a, c) (the brief excludes these);
  4. its table is identical to that of a rule kept earlier.
Nothing else is judged. Kept rules are named b<author><position>_<author's name> and exposed as WORLDS.
REPORT lists every rule with its fate. Run this file to print the report. The folder is blind/ unless the
environment variable ARC12_BLIND names another (used for rehearsal and for later labelled additions)."""
import glob
import importlib.util
import os
import re

import numpy as np

M = 7
HERE = os.path.dirname(os.path.abspath(__file__))


def table(fn):
    """Values on the whole domain, indexed [a-1, c-1, x, y, u], or the reason the rule cannot be used."""
    g = np.meshgrid(np.arange(1, M), np.arange(1, M), np.arange(M), np.arange(M), np.arange(M), indexing="ij")
    a, c, x, y, u = (v.ravel() for v in g)
    try:
        with np.errstate(all="raise"):
            arr = np.asarray(fn(x, y, u, a, c))
    except Exception as e:                                               # noqa: BLE001
        return None, f"raises on integer arrays ({type(e).__name__})"
    if arr.shape != x.shape or not np.issubdtype(arr.dtype, np.integer):
        return None, "does not return an integer for every input"
    try:
        one = [fn(int(xx), int(yy), int(uu), int(aa), int(cc)) for xx, yy, uu, aa, cc in zip(x, y, u, a, c)]
        one = [int(v) for v in one if float(v) == int(v)]
    except Exception as e:                                               # noqa: BLE001
        return None, f"raises on plain integers ({type(e).__name__})"
    if len(one) != len(x) or not (np.array([v % M for v in one]) == arr % M).all():
        return None, "plain integers and integer arrays disagree"
    return (arr % M).reshape(M - 1, M - 1, M, M, M).astype(np.int8), ""


def affine(t):
    """True where the table for one (a, c), indexed [x, y, u], is k1*x + k2*u + k3 mod 7."""
    k3 = int(t[0, 0, 0]); k1 = int(t[1, 0, 0]) - k3; k2 = int(t[0, 0, 1]) - k3
    X, Y, U = np.meshgrid(np.arange(M), np.arange(M), np.arange(M), indexing="ij")
    return bool((t == (k1 * X + k2 * U + k3) % M).all())


def vet(fn, kept):
    t, why = table(fn)
    if t is None:
        return None, why
    if (t == t[..., :1]).all():
        return None, "ignores u"
    if (t == t[:, :, :1, :1, :]).all():
        return None, "ignores both x and y"
    if all(affine(t[i, j]) for i in range(M - 1) for j in range(M - 1)):
        return None, "affine in x and u alone"
    if any((t == k).all() for k in kept):
        return None, "identical to a rule kept earlier"
    return t, "kept"


def load(folder=os.path.join(HERE, os.environ.get("ARC12_BLIND", "blind"))):
    worlds, report, kept = [], [], []
    for path in sorted(glob.glob(os.path.join(folder, "author*.py"))):
        n = re.search(r"author(\d+)\.py$", path).group(1)
        spec = importlib.util.spec_from_file_location(f"author{n}", path); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        for i, (name, fn) in enumerate(mod.WORLDS, 1):
            nm = f"b{n}{i}_" + re.sub(r"[^a-z0-9_]", "_", str(name).lower())[:24]
            t, fate = vet(fn, kept); report.append((nm, fate))
            if t is not None:
                kept.append(t); worlds.append((nm, fn))
    return worlds, report


WORLDS, REPORT = load()

if __name__ == "__main__":
    for nm, fate in REPORT:
        print(f"{nm:<34} {fate}")
    print(f"{len(WORLDS)} of {len(REPORT)} rules kept")

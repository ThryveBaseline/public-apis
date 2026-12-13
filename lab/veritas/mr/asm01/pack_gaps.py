"""ASM-01 design check: how often a resample of whole packs has no core pack
where one is needed, when some participants read the core only. EXACT; no
sampling, no benchmark, no reader.

Section 9.2 resamples whole packs within each program. Section 9.1 (agreed
2026-12-13) chooses the stronger member of a pair on the units of the other
programs that both members read. For a pair with a member that read only the
core, those units are core units. A resample of a program's packs that holds
no core pack therefore leaves the choice undefined for every such pair
scored on another program, and analysis.py counts that resample at the worst
value for each end of the interval. Once the share of such resamples reaches
the level of the interval (5%), each end is the end of the score's range and
no verdict is possible.

With P programs, each of c core packs and x extension packs, G = c + x, and
a = (x / G) ** G the chance that one program's resample holds no core pack,
a resample is undefined exactly when one program holds a core pack and no
other program does: P * a ** (P - 1) * (1 - a).

The script gives that figure for a list of layouts and, for the smaller
ones, checks it by going through every possible resample with analysis.py
itself: every vector of pack counts, with its exact multinomial probability,
passed to H1.boot as weights.

Usage: pack_gaps.py            writes pack_gaps.json
"""
import itertools
import json
import math

import numpy as np

import analysis

LEVEL = analysis.LEVELS[0]


def formula(P, c, x):
    G = c + x
    a = (x / G) ** G
    return P * a ** (P - 1) * (1 - a)


def count_vectors(G):
    """Every way G draws can fall on G packs, with its probability."""
    out = []
    for cut in itertools.combinations(range(2 * G - 1), G - 1):
        k = np.diff((-1,) + cut + (2 * G - 1,)) - 1
        prob = math.factorial(G) / math.prod(math.factorial(int(v)) for v in k) / G ** G
        out.append((k, prob))
    assert abs(sum(p for _, p in out) - 1) < 1e-12
    return out


def through_the_module(P, c, x, units_per_pack=2):
    """Three participants of three vendors; the third read the core only.
    Packs alternate core, extension inside a program, core first."""
    G = c + x
    prog = np.repeat(np.arange(P), G * units_per_pack)
    pack = np.repeat(np.arange(P * G), units_per_pack)
    is_core = np.array([j < c for _ in range(P) for j in range(G)])       # per pack
    half = np.where(is_core[pack], 0, 1)
    rng = np.random.default_rng(1)
    X = (rng.random((3, 2, prog.size)) < 0.5).astype(float)
    X[2][:, half == 1] = np.nan
    st = analysis.H1(X, [0, 1, 2], prog, "mean")
    vecs = count_vectors(G)
    total = 0.0
    rows, probs = [], []
    for combo in itertools.product(range(len(vecs)), repeat=P):
        counts = np.concatenate([vecs[i][0] for i in combo])
        rows.append(counts[pack].astype(float))
        probs.append(math.prod(vecs[i][1] for i in combo))
        if len(rows) == 20000:
            total += float(np.asarray(probs)[np.isnan(st.boot(np.asarray(rows)))].sum())
            rows, probs = [], []
    if rows:
        total += float(np.asarray(probs)[np.isnan(st.boot(np.asarray(rows)))].sum())
    return total, len(vecs) ** P


def left_out(P, c, x):
    """Is the statistic undefined with one core pack left out?"""
    return P == 2 and c == 1


def main():
    out = {}
    for P, c, x in ((2, 1, 1), (2, 2, 1), (2, 2, 2), (2, 3, 2), (2, 3, 3), (2, 4, 4), (2, 5, 5),
                    (3, 1, 1), (3, 2, 1), (3, 2, 2), (3, 3, 3)):
        f = formula(P, c, x)
        row = dict(programs=P, core_packs_per_program=c, extension_packs_per_program=x, packs_in_all=P * (c + x),
                   packs_are_resampled=P * (c + x) >= analysis.MIN_PACKS_TO_RESAMPLE,
                   share_of_pack_resamples_undefined=round(f, 6),
                   interval_is_the_whole_range=bool(f >= LEVEL),
                   undefined_with_a_core_pack_left_out=left_out(P, c, x))
        if (math.comb(2 * (c + x) - 1, c + x)) ** P <= 250000:
            got, n = through_the_module(P, c, x)
            assert abs(got - f) < 1e-12, (P, c, x, got, f)
            row.update(checked_through_the_module_over_every_resample=True, resamples_enumerated=n)
        else:
            row.update(checked_through_the_module_over_every_resample=False)
        key = f"{P} programs, {c} core and {x} extension packs each"
        out[key] = row
        print(f"{key:48s} undefined {f:.4f}  whole range {row['interval_is_the_whole_range']!s:5s} "
              f"resampled {row['packs_are_resampled']!s:5s} enumerated {row.get('resamples_enumerated', '-')}")
    json.dump(dict(what="exact share of whole-pack resamples within program in which the choice of the stronger member "
                        "is undefined, when at least one participant read the core only",
                   level=LEVEL, results=out), open("pack_gaps.json", "w"), indent=1)


if __name__ == "__main__":
    main()

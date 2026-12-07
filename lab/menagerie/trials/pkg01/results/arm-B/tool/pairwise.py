"""Generic deterministic pairwise (2-way) covering design with invalid levels.

factors: list of (name, [(label, is_valid), ...]).
forbid(partial_row: dict name -> label) -> True when that assignment cannot
be realised.

Returns rows (dict name -> label) of two kinds:
  * valid rows (no invalid level) that together contain every feasible pair
    of valid levels of two different factors;
  * for every invalid level x of factor F, rows that hold x (and no other
    invalid level) and together pair x with every feasible valid level of
    every other factor.
Valid-valid pairs are only counted in valid rows, so a "both valid
extremes" combination is never hidden behind a violation.
"""
import random


def cover(factors, forbid=None, seed=1, tries=40):
    rnd = random.Random(seed)
    names = [f for f, _ in factors]
    rank = {f: i for i, f in enumerate(names)}
    valid = {f: [l for l, ok in ls if ok] for f, ls in factors}
    invalid = {f: [l for l, ok in ls if not ok] for f, ls in factors}
    forbid = forbid or (lambda row: False)

    def key(f, a, g, b):
        return ((f, a), (g, b)) if rank[f] < rank[g] else ((g, b), (f, a))

    def build(fixed, score):
        order = [f for f in names if f not in fixed]
        rnd.shuffle(order)
        row = dict(fixed)
        for f in order:
            best, best_s = [], -1
            for lab in valid[f]:
                trial = dict(row)
                trial[f] = lab
                if forbid(trial):
                    continue
                s = sum(score(f, lab, g, row[g]) for g in row)
                if s > best_s:
                    best, best_s = [lab], s
                elif s == best_s:
                    best.append(lab)
            if not best:
                return None
            row[f] = rnd.choice(best)
        return row

    rows, dropped = [], []

    # Phase A: valid x valid
    need_list = []
    for i, f in enumerate(names):
        for g in names[i + 1:]:
            for a in valid[f]:
                for b in valid[g]:
                    if not forbid({f: a, g: b}):
                        need_list.append(((f, a), (g, b)))
    need = set(need_list)
    while need:
        (f, a), (g, b) = next(p for p in need_list if p in need)
        best, best_c = None, 0
        for _ in range(tries):
            r = build({f: a, g: b}, lambda f1, a1, g1, b1: key(f1, a1, g1, b1) in need)
            if r is None:
                continue
            c = sum(1 for i, x in enumerate(names) for y in names[i + 1:]
                    if ((x, r[x]), (y, r[y])) in need)
            if c > best_c:
                best, best_c = r, c
        if best is None:
            dropped.append(((f, a), (g, b)))
            need.discard(((f, a), (g, b)))
            continue
        rows.append(best)
        for i, x in enumerate(names):
            for y in names[i + 1:]:
                need.discard(((x, best[x]), (y, best[y])))

    # Phase B: each invalid level x valid levels of the other factors
    for f in names:
        for x in invalid[f]:
            need_list = [(g, b) for g in names if g != f for b in valid[g]
                         if not forbid({f: x, g: b})]
            need = set(need_list)
            while need:
                g0, b0 = next(p for p in need_list if p in need)
                best, best_c = None, 0
                for _ in range(tries):
                    r = build({f: x, g0: b0},
                              lambda f1, a1, g1, b1: (g1 == f and (f1, a1) in need) or
                              (f1 == f and (g1, b1) in need))
                    if r is None:
                        continue
                    c = sum(1 for g in names if g != f and (g, r[g]) in need)
                    if c > best_c:
                        best, best_c = r, c
                if best is None:
                    dropped.append(((f, x), (g0, b0)))
                    need.discard((g0, b0))
                    continue
                rows.append(best)
                for g in names:
                    if g != f:
                        need.discard((g, best[g]))
    return rows, dropped


def invalid_factor(row, factors):
    """Name of the factor holding an invalid level in row, or None."""
    for f, ls in factors:
        for lab, ok in ls:
            if lab == row[f] and not ok:
                return f
    return None

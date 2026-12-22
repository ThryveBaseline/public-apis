"""ARC-14: what does each rule need, from the rule alone? python3 -s reach14.py  (prints a table; importable)

A rule instance is a rule with its constants (a, c) fixed, 36 instances to a rule. From the rule's own table:
  base      the law is within the ladder ARC-12 and ARC-13 used (reach12);
  term      it is not, but it equals  a1 x + m u + c + b h  for a candidate term h (enum14): one invented term
            brings it within reach. The term is the instance's "direction";
  beyond    neither.
The class of a rule:
  language  every instance is base;
  shared    every instance is base or term, and at most two directions cover all the term instances;
  split     every instance is base or term, over three or more directions;
  mixed     some instances are beyond and some are not;
  beyond    every instance is beyond (or base for fewer than half, beyond for the rest).
A rule with a single distinct law is marked `single`; if that law also ignores the earlier state the rule is
`tabular`: ARC-13's tables can hold it without any term."""
import numpy as np

import enum14

M = 7


def classify(rules, tabs_by_rung, H, rung_of):
    """rules: {name: fn(x, y, u, a, c)}. H: canonical candidate tables [K, 343]."""
    have = {h.tobytes(): i for i, h in enumerate(np.asarray(H, np.int8))}; out = {}
    for name, fn in rules.items():
        kinds = []; dirs = {}; laws = set(); first = True
        for a in range(1, M):
            for c in range(1, M):
                tb = (np.asarray(fn(enum14.X, enum14.Y, enum14.U, a, c)) % M).astype(np.int64); laws.add(tb.tobytes()); t3 = tb.reshape(M, M, M); first = first and bool((t3 == t3[:, :1, :]).all())
                if rung_of(fn, a, c, tabs_by_rung) is not None:
                    kinds.append("base"); continue
                d = enum14.canon(tb); j = have.get(d.astype(np.int8).tobytes()) if d is not None else None
                if j is None:
                    kinds.append("beyond")
                else:
                    kinds.append("term"); dirs[j] = dirs.get(j, 0) + 1
        nb, nt, ny = kinds.count("base"), kinds.count("term"), kinds.count("beyond"); top2 = sum(sorted(dirs.values())[-2:])
        if nb == 36:
            cl = "language"
        elif ny == 0:
            cl = "shared" if top2 == nt else "split"
        elif nt + nb >= 18 or nt > 0:
            cl = "mixed"
        else:
            cl = "beyond"
        out[name] = {"class": cl, "base": nb, "term": nt, "beyond": ny, "directions": len(dirs), "largest": max(dirs.values()) if dirs else 0,
                     "single": len(laws) == 1, "first_order": first, "tabular": len(laws) == 1 and first, "dirs": sorted(dirs, key=lambda j: -dirs[j])}
    return out

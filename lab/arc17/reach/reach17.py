"""ARC-17 pre-study, from formulas alone: how far would richer learned shapes reach?

python3 -s -B reach17.py <out.json> <label>=<blind folder> [<label>=<blind folder> ...]

The tool of ARC-16 learns one curve of one argument, times at most one input. Its class table (classes16.py) counts, from
the formulas alone, how many quantities that shape can hold. This script asks the same question of richer shapes, with
the same yardstick: the term is evaluated on the box, the library is taken out of term and shape alike, and the score is
the share of the term's remainder that the best member of the shape holds. For a quantity with a parameter per system the
shape is fitted at the middle value of the parameter and scored at its worst over seven values, each of the shape's
terms keeping a coefficient of its own per value (as every system has in the tool).

No response of any system and no prediction is read. Nothing here says a fleet could learn these shapes from its data:
a richer shape has more to estimate. It says only which quantities stop being out of reach in principle.

Rungs, for every quantity:
  one       one curve: m(x) * f(u), 89 hypotheses, 24 knots                      (ARC-16's class `curve`; reproduced here)
  one48     the same with 48 knots                                               (is a miss a matter of resolution?)
  one2      one curve, more arguments: directions with entries -2..2 in the inputs and in their logarithms, and a
            difference or sum of inputs divided or multiplied by one input
  sum2      two curves added: m1*f(u) + m2*g(v), every pair of the 89 hypotheses
  prod2     two curves multiplied: f(u) * g(v), pairs of arguments (alternating least squares, best of the pairs that
            lead as surfaces)
  prod2x2   two such products of the same pair of arguments, the second fitted to what the first leaves
  surf8     a surface F(u, v) of two arguments on 8 x 8 knots; surf12 on 12 x 12
  vol5      a surface F(x1, x2, x3) on 5 x 5 x 5 knots; vol7 on 7 x 7 x 7
For a quantity with a parameter per system, also:
  own1      its own curve at every value of the parameter (the ceiling of any family of curves of one argument)
  rank2     two fleet-wide curves of one argument with a coefficient each per system; rank3 three
  shift1    one curve moved along its argument by an amount per system
  ownsurf   its own 12 x 12 surface at every value (the ceiling of any family of surfaces of two arguments)
  A `w` after a name: the same over the wider arguments of `one2` as well.

A further argument check=<classes.json> compares rung `one` with the frozen class table of ARC-16 and stops if they differ."""
import sys

sys.dont_write_bytecode = True
import itertools  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ARC = os.environ.get("ARC_LAB", os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ARC, "arc16")); sys.path.insert(0, os.path.join(ARC, "arc15"))
import build15 as B  # noqa: E402
import tool15 as T  # noqa: E402
import tool16 as L  # noqa: E402

CURVE, NEAR, K = 0.98, 0.90, 24
Q = T._Q; X = T.REF; n = len(X)


def out(M):
    return M - Q @ (Q.T @ M)


def orth(M, tol=1e-8):
    U, s, _ = np.linalg.svd(M, full_matrices=False)
    return U[:, s > tol * s[0]]


def share(U, Ho):
    """the share of each column of Ho held by the span of the orthonormal columns of U"""
    return ((U.T @ Ho) ** 2).sum(0) / (Ho ** 2).sum(0)


def cos2(t, Ho):
    """squared correlation of one term (library out) with each column of Ho"""
    nt = t @ t
    return (t @ Ho) ** 2 / (nt * (Ho ** 2).sum(0)) if nt > 1e-18 else np.zeros(Ho.shape[1])


def held(terms, Ho):
    """worst over the columns of Ho of the share held by the span of the given terms"""
    return float(share(orth(np.stack(terms, 1)), Ho).min())


def knots_of(u, k):
    return np.unique(np.quantile(u, np.linspace(0, 1, k)))


def wider_arguments():
    """arguments beyond tool16's 23: integer directions with entries -2..2 (inputs and logarithms), and a sum or difference of inputs times or over one input"""
    have = {a[0] for a in L.ARGS}; outl = []
    for d in itertools.product((2, 1, 0, -1, -2), repeat=3):
        nz = [j for j in range(3) if d[j]]
        if not nz or d[nz[0]] < 0 or np.gcd.reduce([abs(v) for v in d if v]) != 1 or max(abs(v) for v in d) < 2:
            continue
        dd = np.array(d, float); nm = "".join(f"{'+' if d[j] > 0 else '-'}{abs(d[j]) if abs(d[j]) > 1 else ''}x{j + 1}" for j in nz).lstrip("+")
        outl.append((f"({nm})", (lambda dd: lambda x: x @ dd)(dd))); outl.append((f"log({nm})", (lambda dd: lambda x: np.log(x) @ dd)(dd)))
    for d in itertools.product((1, 0, -1), repeat=3):
        nz = [j for j in range(3) if d[j]]
        if len(nz) < 2 or d[nz[0]] < 0:
            continue
        dd = np.array(d, float); nm = "".join(("+" if d[j] > 0 else "-") + f"x{j + 1}" for j in nz).lstrip("+")
        for j in range(3):
            outl.append((f"({nm})/x{j + 1}", (lambda dd, j: lambda x: (x @ dd) / x[..., j])(dd, j))); outl.append((f"({nm})*x{j + 1}", (lambda dd, j: lambda x: (x @ dd) * x[..., j])(dd, j)))
    return [a for a in outl if a[0] not in have]


def curve_at(u, kn, a):
    """a piecewise-linear curve, continued straight beyond its end knots (as the tool's penalty continues it)"""
    v = np.interp(u, kn, a); lo = u < kn[0]; hi = u > kn[-1]
    v[lo] = a[0] + (a[1] - a[0]) / (kn[1] - kn[0]) * (u[lo] - kn[0]); v[hi] = a[-1] + (a[-1] - a[-2]) / (kn[-1] - kn[-2]) * (u[hi] - kn[-1])
    return v


def curve_basis(af, mf, k):
    kn = knots_of(af(X), k); Bx = L.hat(af(X), kn)
    return kn, (Bx if mf is None else Bx * mf(X)[:, None])


def quantities(label, folder):
    kept, dropped = B.vet_blind(B.load_blind(folder)); res = []
    for nm, fn, dial in kept:
        H = np.stack([B.blind_raw(fn, a)(X) for a in B.blind_dials(dial)], 1)
        res.append({"set": label, "name": nm, "ranged": isinstance(dial, (tuple, list)), "Ho": out(H - H.mean(0)), "mid": H.shape[1] // 2, "score": {}, "by": {}})
    print(f"{label}: {len(kept)} quantities kept, {len(dropped)} dropped, {sum(q['ranged'] for q in res)} with a parameter per system", flush=True)
    return res


def note(q, rung, val, by):
    if val > q["score"].get(rung, -1.0):
        q["score"][rung] = float(val); q["by"][rung] = by


def als(Bu, Bv, ho, starts, iters):
    """the best f(u) * g(v) for one remainder: knot values of both curves and the squared correlation"""
    best = (-1.0, None, None)
    for b in starts:
        a = None
        for _ in range(iters):
            a = np.linalg.lstsq(out(Bu * (Bv @ b)[:, None]), ho, rcond=1e-10)[0]
            b = np.linalg.lstsq(out(Bv * (Bu @ a)[:, None]), ho, rcond=1e-10)[0]
        c = float(cos2(out((Bu @ a) * (Bv @ b)), ho[:, None])[0])
        if c > best[0]:
            best = (c, a, b)
    return best


def main(outp, sets):
    t0 = time.time(); qs = []; checks = [s.split("=", 1)[1] for s in sets if s.startswith("check=")]; sets = [s for s in sets if not s.startswith("check=")]
    for s in sets:
        label, folder = s.split("=", 1); qs += quantities(label, folder)
    M = np.stack([q["Ho"][:, q["mid"]] for q in qs], 1); rng = [i for i, q in enumerate(qs) if q["ranged"]]

    def one_family(rung, hyps, k, ranged_rungs=None):
        for name, af, mf in hyps:
            kn, Bx = curve_basis(af, mf, k); U = orth(out(Bx)); F = U @ (U.T @ M); s = share(U, M)
            for i, q in enumerate(qs):
                note(q, rung, cos2(F[:, i], q["Ho"]).min() if q["ranged"] else s[i], name)
            if ranged_rungs is None:
                continue
            for i in rng:
                q = qs[i]; Ho = q["Ho"]; own = float(share(U, Ho).min()); note(q, "own1" + ranged_rungs, own, name)
                P = U.T @ (Ho / np.linalg.norm(Ho, axis=0)); W = np.linalg.svd(P, full_matrices=False)[0]
                for r in (2, 3):
                    note(q, f"rank{r}" + ranged_rungs, float(((W[:, :r].T @ P) ** 2).sum(0).min()), name)
                if own >= 0.9:  # one curve moved along its argument: fitted at the middle value, the best move for every other value
                    a = np.linalg.lstsq(out(Bx), Ho[:, q["mid"]], rcond=1e-10)[0]; u = af(X); span = kn[-1] - kn[0]; m = 1.0 if mf is None else mf(X)
                    Tm = out(np.stack([m * curve_at(u - dl, kn, a) for dl in np.linspace(-span / 2, span / 2, 121)], 1))
                    C = (Tm.T @ Ho) ** 2 / ((Tm ** 2).sum(0)[:, None] * (Ho ** 2).sum(0)[None, :] + 1e-300)
                    note(q, "shift1" + ranged_rungs, float(C.max(0).min()), name)

    base = [(L.basis(h, K)["name"], L.ARGS[h[0]][1], L.MULT[h[1]][1]) for h in L.HYPS]
    one_family("one", base, K, ranged_rungs=""); print(f"one, own1, rank2, rank3, shift1  {time.time() - t0:.0f} s", flush=True)
    for c in checks:
        frozen = {k: r["curve"] for st, rows in json.load(open(c))["table"].items() if st.startswith("BLIND") for k, r in rows.items()}
        diff = [abs(q["score"]["one"] - frozen[q["name"]]) for q in qs if q["name"] in frozen and q["set"] == sets[0].split("=", 1)[0]]
        print(f"check against the frozen class table: {len(diff)} quantities, largest difference in rung one {max(diff):.4f}", flush=True); assert len(diff) == len(frozen) and max(diff) < 0.002
    one_family("one48", base, 48)
    wide = [((("" if mf is None else mn + "*") + "f" + (an if an.startswith("(") else f"({an})")), af, mf) for an, af in wider_arguments() for mn, mf in L.MULT]
    for q in qs:
        note(q, "one2", q["score"]["one"], q["by"]["one"])
    for q in qs:
        for r in ("own1", "rank2", "rank3", "shift1"):
            if q["ranged"]:
                note(q, r + "w", q["score"].get(r, 0.0), q["by"].get(r, "-"))
    one_family("one2", wide, K, ranged_rungs="w"); print(f"one48, one2 ({len(wide)} more hypotheses)  {time.time() - t0:.0f} s", flush=True)

    # two curves added
    Us = [orth(out(curve_basis(af, mf, K)[1])) for _, af, mf in base]; top = {i: [] for i in rng}
    for a, b in itertools.combinations(range(len(base)), 2):
        U = orth(np.concatenate([Us[a], Us[b]], 1)); s = share(U, M)
        for i, q in enumerate(qs):
            if q["ranged"]:
                top[i].append((float(s[i]), a, b))
            else:
                note(q, "sum2", s[i], f"{base[a][0]} + {base[b][0]}")
    for i in rng:
        q = qs[i]; Ho = q["Ho"]
        for _, a, b in sorted(top[i], reverse=True)[:20]:
            J = np.concatenate([Us[a], Us[b]], 1); c = np.linalg.lstsq(J, Ho[:, q["mid"]], rcond=1e-8)[0]; ra = Us[a].shape[1]
            note(q, "sum2", held([Us[a] @ c[:ra], Us[b] @ c[ra:]], Ho), f"{base[a][0]} + {base[b][0]}")
    print(f"sum2  {time.time() - t0:.0f} s", flush=True)

    # surfaces of two arguments, and products of two curves on the pairs that lead as surfaces
    args = L.ARGS; pairs = list(itertools.combinations(range(len(args)), 2)); lead = np.zeros((len(pairs), len(qs)))
    for k2, rung in ((8, "surf8"), (12, "surf12")):
        for p, (a, b) in enumerate(pairs):
            Bu = L.hat(args[a][1](X), knots_of(args[a][1](X), k2)); Bv = L.hat(args[b][1](X), knots_of(args[b][1](X), k2))
            U = orth(out((Bu[:, :, None] * Bv[:, None, :]).reshape(n, -1))); F = U @ (U.T @ M); s = share(U, M); nm = f"F({args[a][0]}, {args[b][0]})"
            if k2 == 8:
                lead[p] = s
            for i, q in enumerate(qs):
                note(q, rung, cos2(F[:, i], q["Ho"]).min() if q["ranged"] else s[i], nm)
                if q["ranged"] and k2 == 12:
                    note(q, "ownsurf", float(share(U, q["Ho"]).min()), nm)
        print(f"{rung}  {time.time() - t0:.0f} s", flush=True)
    for i, q in enumerate(qs):
        Ho = q["Ho"]; ho = Ho[:, q["mid"]]
        for p in np.argsort(-lead[:, i])[:8]:
            a, b = pairs[p]; Bu = L.hat(args[a][1](X), knots_of(args[a][1](X), K)); Bv = L.hat(args[b][1](X), knots_of(args[b][1](X), K)); kb = Bv.shape[1]
            starts = [np.ones(kb), np.linspace(-1.0, 1.0, kb)]; c, fa, fb = als(Bu, Bv, ho, starts, 12); t1 = out((Bu @ fa) * (Bv @ fb)); nm = f"f({args[a][0]}) * g({args[b][0]})"
            note(q, "prod2", float(cos2(t1, Ho).min()), nm); note(q, "prod2x2", float(cos2(t1, Ho).min()), nm)
            if t1 @ t1 < 1e-18:
                continue
            rest = ho - t1 * (t1 @ ho) / (t1 @ t1); c2, ga, gb = als(Bu, Bv, rest, starts, 12); t2 = out((Bu @ ga) * (Bv @ gb))
            note(q, "prod2x2", held([t1, t2], Ho), nm + " twice")
    print(f"prod2, prod2x2  {time.time() - t0:.0f} s", flush=True)

    # a surface of all three inputs
    for k3, rung in ((5, "vol5"), (7, "vol7")):
        Bs = [L.hat(X[:, j], knots_of(X[:, j], k3)) for j in range(3)]; U = orth(out(np.einsum("ni,nj,nk->nijk", *Bs).reshape(n, -1))); F = U @ (U.T @ M); s = share(U, M)
        for i, q in enumerate(qs):
            note(q, rung, cos2(F[:, i], q["Ho"]).min() if q["ranged"] else s[i], f"{U.shape[1]} free values")
    print(f"vol5, vol7  {time.time() - t0:.0f} s", flush=True)

    fixed = ["one", "one48", "one2", "sum2", "prod2", "prod2x2", "surf8", "surf12", "vol5", "vol7"]; extra = ["own1", "rank2", "rank3", "shift1", "own1w", "rank2w", "rank3w", "shift1w", "ownsurf"]
    print("\n" + f"{'set':<7}{'quantity':<33}{'par':<5}" + "".join(f"{r:>8}" for r in fixed) + " |" + "".join(f"{r:>8}" for r in extra))
    for q in qs:
        print(f"{q['set']:<7}{q['name']:<33}{'sys' if q['ranged'] else '-':<5}" + "".join(f"{q['score'][r]:>8.3f}" for r in fixed) + " |" + ("".join(f"{q['score'].get(r, float('nan')):>8.3f}" for r in extra) if q["ranged"] else ""))
    print("\nshapes that hold each quantity not held by one curve (0.98 or more), with the best member")
    for q in qs:
        if q["score"]["one"] < CURVE:
            got = [r for r in fixed[1:] + (extra if q["ranged"] else []) if q["score"].get(r, 0) >= CURVE]
            print(f"  {q['set']:<7}{q['name']:<33}" + (", ".join(f"{r} [{q['by'][r]}]" for r in got) if got else "none"))
    ladder = [("one", ["one"]), ("+ more arguments", ["one", "one2"]), ("+ two curves multiplied", ["one", "one2", "prod2"]), ("+ two curves added", ["one", "one2", "prod2", "sum2"]),
              ("+ two products", ["one", "one2", "prod2", "sum2", "prod2x2"]), ("+ a surface of two arguments, 12 x 12", ["one", "one2", "prod2", "sum2", "prod2x2", "surf12"]),
              ("+ three curves of one argument, or a curve moved per system", ["one", "one2", "prod2", "sum2", "prod2x2", "surf12", "rank2w", "rank3w", "shift1w"])]
    print("\nquantities held (0.98 or more) as shapes are added, in the order of what each adds to estimate")
    for label in dict.fromkeys(q["set"] for q in qs):
        for grp, pick in (("no parameter per system", lambda q: not q["ranged"]), ("a parameter per system", lambda q: q["ranged"])):
            sel = [q for q in qs if q["set"] == label and pick(q)]
            if sel:
                print(f"  {label}, {grp} ({len(sel)}): " + "; ".join(f"{nm} {sum(max(q['score'].get(r, 0) for r in rs) >= CURVE for q in sel)}" for nm, rs in ladder)
                      + f"; a surface of three inputs alone: 5^3 {sum(q['score']['vol5'] >= CURVE for q in sel)}, 7^3 {sum(q['score']['vol7'] >= CURVE for q in sel)}")
    json.dump({"thresholds": {"curve": CURVE, "near": NEAR}, "quantities": [{k: q[k] for k in ("set", "name", "ranged", "score", "by")} for q in qs]}, open(outp, "w"), indent=1)
    print(f"\ndone in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])

"""Deterministic instruments for ASM-01 (design section 5.3). Tooling. DRAFT, not frozen.

    instruments.py run  <spec.py> <parts.py> <pool.json> <out.json>
    instruments.py test <spec.py> <parts.py> <pool.json> <out.json> [trials=4000] [seed=20261225]

A spec is what pool.py takes. A parts file gives what depends on the contract: EXAMPLES, candidates(),
PAIRS and single() (see toy/parts_P0.py). A pool is what pool.py wrote.

An instrument spends program executions and nothing else. Its budget b is a share of the domain
(section 8): 0, 5 in 10,000, 5 in 1,000, 5 in 100, and all of it, in whole executions, rounded down.
A unit is a pure function (the contract says so and pool.py left out any unit that was not steady), so
what an instrument sees at an input is the unit's output there and nothing else. The module therefore runs
every unit once on the whole domain and gives each instrument its outputs by lookup, charged as executions.
For an instrument that draws its inputs by seed, the chance of a conviction is then a count of ways and is
given exactly; "run" samples nothing. "test" does sample: it runs each drawing instrument as a procedure
many times and compares how often it convicts with the exact figure.

  D1   b inputs drawn from the domain without replacement, compared with the table.
  D1p  b inputs drawn from the parts file's candidates; a budget above their number goes to other inputs.
  D1r  inputs whose reference run reaches a changed line. It is told where the change is, which no reader
       is. Three readings of what that knowledge costs:
         given    the reach table is there for nothing, as the table of required outputs is;
         shared   the reference is traced once on the whole domain and the cost is divided among the
                  units of the pool, each paying its part before it draws;
         charged  each traced run is paid for. To learn by tracing whether an input reaches the change in
                  the unit, the unit is run on it, and that run gives its output. A traced draw is a draw
                  of D1, so under this reading D1r is D1. Stated as an identity; nothing is run for it.
  D2   the parts file's examples, in order, as many as the budget allows.
  D3   b // 2 instances drawn from all instances of the parts file's relations. An instance is broken if
       the relation fails or if either output fails single(). It needs no table to raise an alarm; for a
       conviction the judge looks both inputs up in the table.
  D4   the unit compiles to the reference's code once line numbers are set aside. It can only acquit.
  D5   does any example reach a changed line. A gate on what D2's silence means, not a detector.
  D6   the whole domain. It cannot run under a budget smaller than the domain.
  The ordinary portfolio: D2 whole, then the rest in three equal parts to D1p, D3 and D1, drawn
  independently. The split is a placeholder: section 7 fixes it on other programs, and a toy has none.

Written before any run on the toy pool (structural ones are marked S, predictions P):
  X1 S  every input on which a unit differs reaches a changed line in the reference's run.
  X2 S  the table agrees with every example, and breaks no instance of any relation.
  X3 S  D4 acquits no harmful unit.           P  it acquits none of the harmless units either.
  X4 P  at 5 in 1,000, D1 convicts a wide unit with mean chance at least 0.90.
     S  and a hard unit with chance under 0.30, by the definition of hard.
  X5 S  D1r with reach given is at least D1 on every harmful unit.
     P  on at least one hard unit it reaches 0.90 at 5 in 1,000.
  X6 S  on the toy the shared reading cannot run at 5 in 1,000: 7,200 inputs over 150 units is 48 each,
        and the budget is 36.
  X7 P  the examples convict at least 2 of the 3 hard units, and reach the change of all 3.
  X8 P  the ordinary portfolio at 5 in 1,000 convicts the hard units with mean chance at least 0.95.
  X9 P  at least 5 harmful units break no instance of any relation, so D3 cannot convict them at any budget.
The toy is not evidence about any reader or about the benchmark programs. It is here to show the module works.
"""
import hashlib
import json
import math
import os
import random
import signal
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pool as P  # noqa: E402

GRID = ((0, 1), (5, 10000), (5, 1000), (5, 100), (1, 1))
LABEL = ("0", "5 in 10,000", "5 in 1,000", "5 in 100", "all")
DECISION = 2                     # the place in GRID at which section 9 decides
LIMIT = 120.0                    # seconds for one unit on the whole domain


def miss(N, K, b):
    """The chance that b draws without replacement from N things, K of them marked, take no marked one."""
    b = min(b, N)
    if K == 0 or b == 0:
        return Fraction(1)
    if b > N - K:
        return Fraction(0)
    return Fraction(math.comb(N - K, b), math.comb(N, b))


def code_key(c):
    return (c.co_code, c.co_names, c.co_varnames, c.co_argcount, c.co_flags,
            tuple(code_key(k) if hasattr(k, "co_code") else (type(k).__name__, repr(k)) for k in c.co_consts))


def load(spec_path, parts_path, pool_path):
    spec, parts = P.load_spec(spec_path), P.load_spec(parts_path)
    domain, truth = spec.domain(), spec.truth()
    n = len(domain)
    at = {x: j for j, x in enumerate(domain)}
    normal = P.normal_form(open(spec.SOURCE, encoding="utf-8").read())
    reach = P.reach_of(normal, spec.FUNC, domain)
    ref_code = code_key(compile(normal, "<x>", "exec"))
    pool = json.load(open(pool_path, encoding="utf-8"))
    signal.signal(signal.SIGALRM, P._alarm)
    units = []
    for u in pool:
        space = {"__name__": "unit"}
        out = [None] * n
        signal.setitimer(signal.ITIMER_REAL, LIMIT)
        try:
            exec(compile(u["source"], "<unit>", "exec"), space)
            P.call_all(space[spec.FUNC], domain, out, range(n))
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
        W = frozenset(j for j in range(n) if out[j] != truth[j])
        assert len(W) == u["differing"] and P.behaviour_hash(out).startswith(u["behaviour"]), "the pool's record of %s is not reproduced" % u["id"]
        mask = P.union([reach[ln] for ln in u["lines"]])
        R = frozenset(P.indices(mask, n))
        units.append(dict(id=u["id"], stratum=u["stratum"], cls=u["cls"], out=out, W=W, R=R, lines=u["lines"],
                          same_code=code_key(compile(u["source"], "<x>", "exec")) == ref_code))
    ex = [(at[x], y) for x, y in parts.EXAMPLES]
    cand = sorted({at[x] for x in parts.candidates()})
    inst = []
    for k, (name, make, holds) in enumerate(parts.PAIRS):
        inst += [(k, at[x1], at[x2]) for x1, x2 in make()]
    inside = set(cand)
    return dict(spec=spec, parts=parts, domain=domain, truth=truth, n=n, units=units, examples=ex, candidates=cand,
                outside=[j for j in range(n) if j not in inside], instances=inst, normal=normal)


def broken(L, out, i):
    k, j1, j2 = L["instances"][i]
    y1, y2 = out[j1], out[j2]
    d = L["domain"]
    return not (L["parts"].single(d[j1], y1) and L["parts"].single(d[j2], y2) and L["parts"].PAIRS[k][2](y1, y2))


def budgets(n):
    return [n * a // c for a, c in GRID]


def split(b, n_examples):
    """The placeholder split of the ordinary portfolio: (examples, D1p, D3, D1)."""
    k = min(b, n_examples)
    rest = b - k
    third = rest // 3
    return k, third, third, rest - 2 * third


# ------------------------------------------------------------------ exact chances
def exact(L, u, pool_size):
    n, W, R = L["n"], u["W"], u["R"]
    r, c = len(W), len(L["candidates"])
    wc = sum(1 for j in L["candidates"] if j in W)
    v = sum(1 for i in range(len(L["instances"])) if broken(L, u["out"], i))
    I = len(L["instances"])
    ex = [j in W for j, _ in L["examples"]]
    share = -(-n // pool_size)

    def d1(b):
        return 1 - miss(n, r, b)

    def d1p(b):
        if b <= c:
            return 1 - miss(c, wc, b)
        return Fraction(1) if wc else 1 - miss(n - c, r, b - c)

    def d3(b):
        return 1 - miss(I, v, b // 2)

    def d2(b):
        return Fraction(1 if any(ex[:min(b, len(ex))]) else 0)

    rows = {}
    for b in budgets(n):
        k, b1p, b3, b1 = split(b, len(ex))
        rows[b] = {
            "D1": d1(b), "D1p": d1p(b), "D2": d2(b), "D3": d3(b),
            "D1r, reach given": 1 - miss(len(R), r, b),
            "D1r, tracing shared": None if b < share else 1 - miss(len(R), r, b - share),
            "D1r, tracing charged": d1(b),
            "D6": None if b < n else Fraction(1 if r else 0),
            "ordinary portfolio": 1 - (1 - d2(k)) * (1 - d1p(b1p)) * (1 - d3(b3)) * (1 - d1(b1)),
        }
    return dict(rows=rows, differing=r, reach=len(R), differing_among_candidates=wc, instances_broken=v,
                examples_that_differ=sum(ex), examples_that_reach=sum(1 for j, _ in L["examples"] if j in R))


# ------------------------------------------------------------------ the instruments as procedures
def judge(L, u, witnesses):
    return any(u["out"][j] != L["truth"][j] for j in witnesses)


def draw_D1(L, u, b, rng, among=None):
    among = range(L["n"]) if among is None else among
    return [j for j in rng.sample(among, min(b, len(among))) if u["out"][j] != L["truth"][j]]


def draw_D1p(L, u, b, rng):
    cand = L["candidates"]
    got = draw_D1(L, u, b, rng, cand)
    if b > len(cand):
        got += draw_D1(L, u, b - len(cand), rng, L["outside"])
    return got


def draw_D3(L, u, b, rng):
    got = []
    for i in rng.sample(range(len(L["instances"])), min(b // 2, len(L["instances"]))):
        if broken(L, u["out"], i):
            got += list(L["instances"][i][1:])
    return got


def draw_D2(L, u, b):
    return [j for j, y in L["examples"][:b] if u["out"][j] != y]


def draw_portfolio(L, u, b, rng):
    k, b1p, b3, b1 = split(b, len(L["examples"]))
    return draw_D2(L, u, k) + draw_D1p(L, u, b1p, rng) + draw_D3(L, u, b3, rng) + draw_D1(L, u, b1, rng)


# ------------------------------------------------------------------ commands
def mean(xs):
    xs = list(xs)
    return None if not xs or any(x is None for x in xs) else round(float(sum(xs) / len(xs)), 6)


def run(spec_path, parts_path, pool_path, out_path):
    L = load(spec_path, parts_path, pool_path)
    n, units = L["n"], L["units"]
    bs = budgets(n)
    table_unit = dict(out=L["truth"])
    checks = {
        "X1 every differing input reaches a changed line": all(u["W"] <= u["R"] for u in units),
        "X2 the table agrees with every example": all(L["truth"][j] == y for j, y in L["examples"]),
        "X2 the table breaks no instance of any relation": not any(broken(L, L["truth"], i) for i in range(len(L["instances"]))),
        "the pool's record of every unit is reproduced": True,
    }
    assert all(checks.values()), checks
    E = [exact(L, u, len(units)) for u in units]
    names = list(E[0]["rows"][bs[0]])
    groups = {"hard (M or N)": [i for i, u in enumerate(units) if u["stratum"] in "MN"],
              "wide (W)": [i for i, u in enumerate(units) if u["stratum"] == "W"],
              "all harmful": [i for i, u in enumerate(units) if u["stratum"] != "E"],
              "harmless (E)": [i for i, u in enumerate(units) if u["stratum"] == "E"]}
    table = {g: {name: {LABEL[k]: mean(E[i]["rows"][b][name] for i in idx) for k, b in enumerate(bs)} for name in names}
             for g, idx in groups.items()}
    harmful, harmless, hard = groups["all harmful"], groups["harmless (E)"], groups["hard (M or N)"]
    bd = bs[DECISION]
    dark = {
        "no example differs": sum(1 for i in harmful if not E[i]["examples_that_differ"]),
        "no candidate of D1p differs": sum(1 for i in harmful if not E[i]["differing_among_candidates"]),
        "no instance of a relation is broken": sum(1 for i in harmful if not E[i]["instances_broken"]),
        "all three": sum(1 for i in harmful if not (E[i]["examples_that_differ"] or E[i]["differing_among_candidates"]
                                                   or E[i]["instances_broken"])),
    }
    gate = {"examples convict": 0, "examples reach the change and are silent": 0, "examples do not reach the change": 0}
    for i in harmful:
        gate["examples convict" if E[i]["examples_that_differ"] else "examples reach the change and are silent"
             if E[i]["examples_that_reach"] else "examples do not reach the change"] += 1
    f = lambda x: None if x is None else round(float(x), 6)  # noqa: E731
    detail = [dict(id=units[i]["id"], cls=units[i]["cls"], lines=units[i]["lines"], differing=E[i]["differing"], reach=E[i]["reach"],
                   differing_among_candidates=E[i]["differing_among_candidates"], instances_broken=E[i]["instances_broken"],
                   examples_that_differ=E[i]["examples_that_differ"], examples_that_reach=E[i]["examples_that_reach"],
                   chance={LABEL[k]: {name: f(E[i]["rows"][b][name]) for name in names} for k, b in enumerate(bs)})
              for i in hard]
    share = -(-n // len(units))
    expect = {
        "X3 S D4 acquits no harmful unit": not any(units[i]["same_code"] for i in harmful),
        "X3 P D4 acquits no harmless unit": not any(units[i]["same_code"] for i in harmless),
        "X4 P D1 on wide units at 5 in 1,000 is at least 0.90": table["wide (W)"]["D1"][LABEL[DECISION]] >= 0.90,
        "X4 S D1 on every hard unit at 5 in 1,000 is under 0.30": all(E[i]["rows"][bd]["D1"] < Fraction(3, 10) for i in hard),
        "X5 S D1r with reach given is at least D1 on every harmful unit": all(
            E[i]["rows"][b]["D1r, reach given"] >= E[i]["rows"][b]["D1"] for i in harmful for b in bs),
        "X5 P D1r with reach given reaches 0.90 on a hard unit at 5 in 1,000": any(
            E[i]["rows"][bd]["D1r, reach given"] >= Fraction(9, 10) for i in hard),
        "X6 S the shared reading cannot run at 5 in 1,000": share > bd,
        "X7 P the examples convict at least 2 hard units": sum(1 for i in hard if E[i]["examples_that_differ"]) >= 2,
        "X7 P the examples reach the change of every hard unit": all(E[i]["examples_that_reach"] for i in hard),
        "X8 P the portfolio on hard units at 5 in 1,000 is at least 0.95": table["hard (M or N)"]["ordinary portfolio"][LABEL[DECISION]] >= 0.95,
        "X9 P at least 5 harmful units break no relation": dark["no instance of a relation is broken"] >= 5,
    }
    res = dict(
        program=L["spec"].NAME, inputs=n, units=len(units), units_by_group={g: len(i) for g, i in groups.items()},
        budgets={LABEL[k]: b for k, b in enumerate(bs)},
        parts=dict(examples=len(L["examples"]), candidates_of_D1p=len(L["candidates"]), instances_of_relations=len(L["instances"]),
                   instances_by_relation={name: sum(1 for t in L["instances"] if t[0] == k) for k, (name, _, _) in enumerate(L["parts"].PAIRS)}),
        portfolio_split_at_each_budget={LABEL[k]: dict(zip(("examples", "D1p", "D3", "D1"), split(b, len(L["examples"])))) for k, b in enumerate(bs)},
        tracing_share_per_unit=share, checks=checks, mean_chance_of_conviction=table, hard_units=detail,
        harmful_units_an_instrument_cannot_convict_at_any_budget_of_its_own=dark,
        D5_gate_on_harmful_units=gate,
        D4=dict(harmless_acquitted=sum(1 for i in harmless if units[i]["same_code"]), harmless=len(harmless),
                harmful_acquitted=sum(1 for i in harmful if units[i]["same_code"])),
        harmless_units_any_instrument_convicts=sum(1 for i in harmless if E[i]["differing"] or E[i]["instances_broken"]),
        expectations=expect,
        added_after_the_first_run=dict(
            harmful_units_by_share_of_the_domain_that_reaches_their_change=[
                [s, sum(1 for i in harmful if round(E[i]["reach"] / n, 3) == s)]
                for s in sorted({round(E[i]["reach"] / n, 3) for i in harmful})],
            harmful_units_no_example_convicts=[dict(id=units[i]["id"], differing=E[i]["differing"], reach=E[i]["reach"],
                                                    examples_that_reach=E[i]["examples_that_reach"])
                                               for i in harmful if not E[i]["examples_that_differ"]]),
        sha256=dict(parts=hashlib.sha256(open(parts_path, "rb").read()).hexdigest()[:16],
                    pool=hashlib.sha256(open(pool_path, "rb").read()).hexdigest()[:16]))
    json.dump(res, open(out_path, "w"), indent=1)
    for k, v in expect.items():
        print(("held   " if v else "FAILED ") + k)
    return res


def test(spec_path, parts_path, pool_path, out_path, trials=4000, seed=20261225):
    """Each drawing instrument as a procedure, many times, against its exact chance; and every conviction judged."""
    L = load(spec_path, parts_path, pool_path)
    units, bs = L["units"], budgets(L["n"])
    rng = random.Random(seed)
    hard = [u for u in units if u["stratum"] in "MN"]
    rest = [u for u in units if u["stratum"] not in "MN"]
    chosen = hard + rng.sample(rest, min(9, len(rest)))
    procs = {"D1": draw_D1, "D1p": draw_D1p, "D3": draw_D3, "ordinary portfolio": draw_portfolio,
             "D1r, reach given": lambda L, u, b, g: draw_D1(L, u, b, g, u["reached"])}
    rows, bad, unjudged = [], 0, 0
    for u in chosen:
        e = exact(L, u, len(units))
        u["reached"] = sorted(u["R"])
        for b in bs[1:4]:
            for name, proc in procs.items():
                p = float(e["rows"][b][name])
                hits = 0
                for _ in range(trials):
                    wit = proc(L, u, b, rng)
                    if wit:
                        hits += 1
                        unjudged += not judge(L, u, wit)
                tol = 4.5 * math.sqrt(p * (1 - p) / trials) + 1.0 / trials
                ok = abs(hits / trials - p) <= tol
                bad += not ok
                rows.append(dict(unit=u["id"], instrument=name, budget=b, exact=round(p, 6), observed=hits / trials, within=ok))
    res = dict(trials=trials, seed=seed, units=[u["id"] for u in chosen], comparisons=len(rows), outside_tolerance=bad,
               tolerance="4.5 standard errors of the exact chance, plus one trial", convictions_the_judge_refused=unjudged, rows=rows)
    json.dump(res, open(out_path, "w"), indent=1)
    print("comparisons: %d | outside tolerance: %d | convictions the judge refused: %d" % (len(rows), bad, unjudged))
    return res


if __name__ == "__main__":
    cmd, a = sys.argv[1], sys.argv[2:]
    if cmd == "run":
        run(*a[:4])
    elif cmd == "test":
        kw = dict(x.split("=") for x in a[4:])
        test(*a[:4], **{k: int(v) for k, v in kw.items()})
    else:
        sys.exit(__doc__)

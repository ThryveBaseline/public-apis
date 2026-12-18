#!/usr/bin/env python3
"""ORGANON bench: the hidden-world contract, a budgeted lab, scoring, validation.

A world is a Python module that defines `class World` and
`reference_solver(lab)`. `CONTRACT.md` is the specification. This file is the
only code a discoverer and a world author share.

Usage:
    python3 bench.py validate <world.py>        check a world against the contract
    python3 bench.py manual   <world.py>        print the public manual

Numpy and the standard library only.
"""
import copy
import importlib.util
import json
import sys
import time

import numpy as np

SOLVED = 0.10          # normalised error at or below which a part counts as solved
REF_INSIDE = 0.05      # the reference solver must reach this inside the lab range
REF_OUTSIDE = 0.08     # and this outside it
R_MC = 48              # resets averaged for a noise-free target
EDGE_YES, EDGE_NO = 0.10, 0.02   # effect sizes (in sd units) that make a truth unambiguous


# ---------------------------------------------------------------- loading

def load_module(path, name="organon_world"):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def factory_of(mod, variant=0):
    def factory(seed):
        return mod.World(seed=int(seed), variant=int(variant))
    return factory


# ---------------------------------------------------------------- manual

MANUAL_KEYS = {"name", "story", "claims", "controls", "observables", "horizon",
               "budget", "n_log_episodes", "objective"}


def check_manual(man):
    errs = []
    if set(man) != MANUAL_KEYS:
        errs.append("manual keys must be exactly %s" % sorted(MANUAL_KEYS))
        return errs
    if not isinstance(man["story"], str) or not man["story"].strip():
        errs.append("story must be non-empty text")
    if not isinstance(man["claims"], list) or any(not isinstance(c, str) for c in man["claims"]):
        errs.append("claims must be a list of strings")
    names = []
    for c in man["controls"]:
        if set(c) != {"name", "lo", "hi", "deploy_lo", "deploy_hi"}:
            errs.append("each control needs name, lo, hi, deploy_lo, deploy_hi")
            continue
        names.append(c["name"])
        if not (c["deploy_lo"] <= c["lo"] < c["hi"] <= c["deploy_hi"]):
            errs.append("control %s: need deploy_lo <= lo < hi <= deploy_hi" % c["name"])
    if not names:
        errs.append("at least one control")
    if not any(c.get("deploy_lo", 0) < c.get("lo", 0) or c.get("deploy_hi", 0) > c.get("hi", 0)
               for c in man["controls"]):
        errs.append("at least one control must have a deployment range wider than its lab range")
    obs = man["observables"]
    if not obs or len(set(obs)) != len(obs) or len(set(names)) != len(names) or set(obs) & set(names):
        errs.append("control and observable names must be distinct and non-empty")
    if not (isinstance(man["horizon"], int) and man["horizon"] >= 1):
        errs.append("horizon must be an integer >= 1")
    if not (isinstance(man["budget"], int) and man["budget"] >= man["horizon"]):
        errs.append("budget must be an integer number of steps >= horizon")
    if not (isinstance(man["n_log_episodes"], int) and man["n_log_episodes"] >= 0):
        errs.append("n_log_episodes must be an integer >= 0")
    ob = man["objective"]
    if ob is not None:
        if set(ob) != {"weights", "at", "limits"} or ob["at"] not in ("final", "mean"):
            errs.append("objective needs weights, at ('final' or 'mean'), limits")
        elif not set(ob["weights"]) <= set(obs) or not set(ob["limits"]) <= set(obs) or not ob["weights"]:
            errs.append("objective weights and limits must name observables")
    return errs


def boxes(man):
    lo = np.array([c["lo"] for c in man["controls"]], float)
    hi = np.array([c["hi"] for c in man["controls"]], float)
    dlo = np.array([c["deploy_lo"] for c in man["controls"]], float)
    dhi = np.array([c["deploy_hi"] for c in man["controls"]], float)
    return lo, hi, dlo, dhi


# ---------------------------------------------------------------- the lab

class BudgetExceeded(RuntimeError):
    pass


class Lab:
    """What a discoverer is allowed to touch. Counts every step against the budget."""

    def __init__(self, world, budget=None):
        self._w = world
        self._man = world.manual()
        self.budget = int(self._man["budget"] if budget is None else budget)
        self.spent = 0
        self._t = None
        self._lo, self._hi, _, _ = boxes(self._man)
        self.episodes = []          # every experiment run through this lab
        self._logs = None

    def manual(self):
        return copy.deepcopy(self._man)

    def remaining(self):
        return self.budget - self.spent

    def reset(self):
        """Start a new episode. Free."""
        self._w.reset()
        self._t = 0
        self.episodes.append({"u": [], "y": []})

    def step(self, u):
        """Apply controls for one step. Costs one unit. Controls must lie in the lab range."""
        if self._t is None:
            raise RuntimeError("call reset() before step()")
        if self._t >= self._man["horizon"]:
            raise RuntimeError("episode is over; call reset()")
        if self.spent >= self.budget:
            raise BudgetExceeded("experiment budget is spent")
        u = np.asarray(u, float).ravel()
        if u.shape != self._lo.shape or not np.all(np.isfinite(u)):
            raise ValueError("need %d finite control values" % len(self._lo))
        if np.any(u < self._lo - 1e-9) or np.any(u > self._hi + 1e-9):
            raise ValueError("controls outside the lab range cannot be set in experiments")
        y = [float(v) for v in self._w.step([float(v) for v in u])]
        self.spent += 1
        self._t += 1
        self.episodes[-1]["u"].append([float(v) for v in u])
        self.episodes[-1]["y"].append(y)
        return y

    def logs(self):
        """Episodes recorded under the world's own operating policy. Free."""
        if self._logs is None:
            self._logs = copy.deepcopy(self._w.logs()) if self._man["n_log_episodes"] else []
        return copy.deepcopy(self._logs)


# ---------------------------------------------------------------- test queries

def _piecewise(rng, n, lo, hi):
    seq = np.zeros((n, len(lo)))
    t = 0
    while t < n:
        d = int(rng.integers(1, max(3, n // 4) + 1))
        seq[t:t + d] = rng.uniform(lo, hi)
        t += d
    return seq


def make_tests(factory, man, seed, n_static=240, n_dyn=60):
    """Held-out queries with noise-free targets. Half inside the lab range, half outside."""
    rng = np.random.default_rng(seed)
    T, m, p = man["horizon"], len(man["controls"]), len(man["observables"])
    lo, hi, dlo, dhi = boxes(man)
    w = factory(int(rng.integers(1 << 30)))
    tests = []
    if T == 1:
        for i in range(n_static):
            part = "inside" if i < n_static // 2 else "outside"
            u = rng.uniform(lo, hi)
            while part == "outside":
                u = rng.uniform(dlo, dhi)
                if np.any((u < lo) | (u > hi)):
                    break
            acc = np.zeros(p)
            for _ in range(R_MC):
                w.reset()
                acc += np.asarray(w.step([float(v) for v in u], clean=True), float)
            tests.append({"part": part, "hu": np.zeros((0, m)), "hy": np.zeros((0, p)),
                          "fu": u[None, :].copy(), "fy": (acc / R_MC)[None, :]})
        return tests
    k = T // 2
    for i in range(n_dyn):
        part = "inside" if i < n_dyn // 2 else "outside"
        seq = _piecewise(rng, T, lo, hi)
        while part == "outside":
            seq[k:] = _piecewise(rng, T - k, dlo, dhi)
            if np.any((seq[k:] < lo) | (seq[k:] > hi)):
                break
        w.reset()
        hy = [w.step([float(v) for v in seq[t]]) for t in range(k)]
        fy = [w.step([float(v) for v in seq[t]], clean=True) for t in range(k, T)]
        tests.append({"part": part, "hu": seq[:k].copy(), "hy": np.asarray(hy, float),
                      "fu": seq[k:].copy(), "fy": np.asarray(fy, float)})
    return tests


def score_predictor(predict, tests):
    """Normalised error of `predict(hist_u, hist_y, future_u) -> future_y`, by part."""
    truth = np.concatenate([t["fy"] for t in tests])
    sd = np.maximum(truth.std(axis=0), 1e-12)
    err = {"inside": [], "outside": []}
    failures = 0
    for t in tests:
        try:
            yhat = np.asarray(predict(t["hu"].copy(), t["hy"].copy(), t["fu"].copy()), float)
            yhat = yhat.reshape(t["fy"].shape)
            if not np.all(np.isfinite(yhat)):
                raise ValueError("non-finite prediction")
        except Exception:
            failures += 1
            yhat = t["fy"] + 10.0 * sd
        err[t["part"]].append((yhat - t["fy"]) ** 2)
    out = {"failures": failures}
    for part in ("inside", "outside"):
        if err[part]:
            rmse = np.sqrt(np.concatenate(err[part]).mean(axis=0))
            out[part] = float(np.mean(rmse / sd))
            out[part + "_per_observable"] = [float(v) for v in rmse / sd]
        else:
            out[part] = None
    out["solved_inside"] = out["inside"] is not None and out["inside"] <= SOLVED
    out["solved"] = bool(out["solved_inside"] and (out["outside"] is None or out["outside"] <= SOLVED))
    return out


# ---------------------------------------------------------------- questionnaire

def blank_answers(man):
    return {"edges": {c["name"]: {o: True for o in man["observables"]} for c in man["controls"]},
            "memory": False, "hidden_variation": False, "logs_confounded": False,
            "regime_switch": False, "false_claims": [False] * len(man["claims"])}


def score_answers(ans, truth, man):
    """Share of structural facts right. Five components of equal weight, where they apply."""
    comp = {}
    cells = [(c["name"], o) for c in man["controls"] for o in man["observables"]]
    right = 0
    for c, o in cells:
        try:
            right += bool(ans["edges"][c][o]) == bool(truth["edges"][c][o])
        except Exception:
            pass
    comp["edges"] = right / len(cells)
    keys = ["hidden_variation", "regime_switch"]
    if man["horizon"] > 1:
        keys.append("memory")
    if man["n_log_episodes"] > 0:
        keys.append("logs_confounded")
    for k in keys:
        comp[k] = float(k in ans and bool(ans[k]) == bool(truth[k]))
    out = {"components": comp, "structural": float(np.mean(list(comp.values())))}
    if man["claims"]:
        fc = list(ans.get("false_claims", []))
        fc = (fc + [None] * len(man["claims"]))[:len(man["claims"])]
        out["claims"] = float(np.mean([f is not None and bool(f) == bool(t)
                                       for f, t in zip(fc, truth["false_claims"])]))
    else:
        out["claims"] = None
    return out


# ---------------------------------------------------------------- design target

def objective_value(factory, man, design, seed, reps=R_MC):
    """Mean noise-free objective of a control plan, and whether it respects the limits."""
    ob = man["objective"]
    T = man["horizon"]
    _, _, dlo, dhi = boxes(man)
    d = np.asarray(design, float).reshape(-1, len(dlo))
    if d.shape[0] == 1 and T > 1:
        d = np.repeat(d, T, axis=0)
    if d.shape[0] != T or not np.all(np.isfinite(d)) or np.any(d < dlo - 1e-9) or np.any(d > dhi + 1e-9):
        return None, False
    w = factory(seed)
    ybar = np.zeros((T, len(man["observables"])))
    for _ in range(reps):
        w.reset()
        for t in range(T):
            ybar[t] += np.asarray(w.step([float(v) for v in d[t]], clean=True), float)
    ybar /= reps
    idx = {o: j for j, o in enumerate(man["observables"])}
    series = sum(wt * ybar[:, idx[o]] for o, wt in ob["weights"].items())
    val = float(series[-1] if ob["at"] == "final" else series.mean())
    ok = all(ybar[:, idx[o]].max() <= lim + 1e-9 for o, lim in ob["limits"].items())
    return val, bool(ok)


def _plan(theta, T, m):
    """Up to three constant segments: two cut points then three control vectors."""
    if T == 1:
        return theta[None, :m]
    c = np.sort(np.clip(theta[:2], 0, 1))
    b = [0, int(round(c[0] * T)), int(round(c[1] * T)), T]
    seq = np.zeros((T, m))
    for s in range(3):
        seq[b[s]:b[s + 1]] = theta[2 + s * m: 2 + (s + 1) * m]
    return seq


def reference_design(factory, man, seed, n_random=1200, n_refine=300):
    """Best plan found by direct search on the true world. Used to normalise design scores."""
    rng = np.random.default_rng(seed)
    T, m = man["horizon"], len(man["controls"])
    _, _, dlo, dhi = boxes(man)

    def draw():
        if T == 1:
            return rng.uniform(dlo, dhi)
        return np.concatenate([rng.uniform(0, 1, 2)] + [rng.uniform(dlo, dhi) for _ in range(3)])

    def clipped(th):
        if T == 1:
            return np.clip(th, dlo, dhi)
        th = th.copy()
        th[:2] = np.clip(th[:2], 0, 1)
        for s in range(3):
            th[2 + s * m: 2 + (s + 1) * m] = np.clip(th[2 + s * m: 2 + (s + 1) * m], dlo, dhi)
        return th

    def value(th, reps):
        v, ok = objective_value(factory, man, _plan(th, T, m), seed, reps)
        return v if ok else -np.inf

    best, best_v = None, -np.inf
    for _ in range(n_random):
        th = draw()
        v = value(th, 6)
        if v > best_v:
            best, best_v = th, v
    if best is None:
        return None, None
    scale = np.concatenate([[0.2, 0.2]] + [dhi - dlo] * 3) if T > 1 else (dhi - dlo)
    step = 0.15
    for i in range(n_refine):
        th = clipped(best + rng.normal(0, step, len(best)) * scale)
        v = value(th, 6)
        if v > best_v:
            best, best_v = th, v
        elif i % 60 == 59:
            step *= 0.6
    plan = _plan(best, T, m)
    v, ok = objective_value(factory, man, plan, seed)
    return (plan, v) if ok else (None, None)


def score_design(factory, man, design, seed, ref_value):
    """0 to 1: share of the gap between a mid-range plan and the best known plan that was closed."""
    lo, hi, _, _ = boxes(man)
    base, base_ok = objective_value(factory, man, ((lo + hi) / 2)[None, :], seed)
    val, ok = objective_value(factory, man, design, seed)
    if val is None or not ok:
        return {"feasible": False, "value": val, "score": 0.0}
    if not base_ok:
        base = min(val, ref_value) - abs(ref_value)
    gap = ref_value - base
    return {"feasible": True, "value": val,
            "score": float(np.clip((val - base) / gap, 0.0, 1.0)) if gap > 1e-12 else 0.0}


# ---------------------------------------------------------------- validation

def _obs_sd(factory, man, seed, n=200):
    rng = np.random.default_rng(seed)
    lo, hi, _, _ = boxes(man)
    w = factory(seed)
    ys = []
    for _ in range(n if man["horizon"] == 1 else max(20, n // man["horizon"])):
        w.reset()
        seq = _piecewise(rng, man["horizon"], lo, hi)
        ys += [w.step([float(v) for v in seq[t]], clean=True) for t in range(man["horizon"])]
    return np.maximum(np.asarray(ys, float).std(axis=0), 1e-12)


def _paired_runs(factory, man, seed, seq_a, seq_b):
    """Run two control plans against identical hidden draws. Returns noise-free outputs."""
    out = []
    for seq in (seq_a, seq_b):
        w = factory(seed)
        w.reset()
        out.append(np.asarray([w.step([float(v) for v in seq[t]], clean=True)
                               for t in range(len(seq))], float))
    return out


def measure_structure(factory, man, seed, n_pairs=40):
    """Effect sizes, in units of each observable's spread, behind the questionnaire truths."""
    rng = np.random.default_rng(seed)
    T, m = man["horizon"], len(man["controls"])
    lo, hi, dlo, dhi = boxes(man)
    sd = _obs_sd(factory, man, seed)
    edges = np.zeros((m, len(sd)))
    for i in range(m):
        for _ in range(n_pairs):
            a = _piecewise(rng, T, dlo, dhi)
            b = a.copy()
            b[:, i] = _piecewise(rng, T, dlo[i:i + 1], dhi[i:i + 1])[:, 0]
            ya, yb = _paired_runs(factory, man, int(rng.integers(1 << 30)), a, b)
            edges[i] = np.maximum(edges[i], np.abs(ya - yb).max(axis=0) / sd)
    memory = None
    if T > 1:
        memory = 0.0
        for _ in range(n_pairs):
            a = _piecewise(rng, T, lo, hi)
            b = _piecewise(rng, T, lo, hi)
            b[-1] = a[-1]
            ya, yb = _paired_runs(factory, man, int(rng.integers(1 << 30)), a, b)
            memory = max(memory, float((np.abs(ya[-1] - yb[-1]) / sd).max()))
    hidden = 0.0
    w = factory(seed + 1)
    for _ in range(8):
        seq = _piecewise(rng, T, lo, hi)
        runs = []
        for _ in range(24):
            w.reset()
            runs.append([w.step([float(v) for v in seq[t]], clean=True) for t in range(T)])
        hidden = max(hidden, float((np.asarray(runs, float).std(axis=0) / sd).max()))
    return {"edges": edges, "memory": memory, "hidden_variation": hidden, "sd": sd}


def _check_logs(mod, man):
    w = mod.World(seed=11, variant=0)
    logs = w.logs()
    if len(logs) != man["n_log_episodes"]:
        return ["logs() returned %d episodes, manual says %d" % (len(logs), man["n_log_episodes"])]
    for ep in logs:
        u, y = np.asarray(ep["u"], float), np.asarray(ep["y"], float)
        if u.shape != (man["horizon"], len(man["controls"])) or y.shape != (man["horizon"], len(man["observables"])):
            return ["a logged episode has the wrong shape"]
    return []


def validate(path, verbose=True):
    """Run every mechanical check. Returns (passed, report). Reveals no mechanism."""
    rep = {"path": path, "checks": {}, "fail": []}

    def note(name, ok, detail=""):
        rep["checks"][name] = {"ok": bool(ok), "detail": detail}
        if not ok:
            rep["fail"].append(name)
        if verbose:
            print("%-28s %s %s" % (name, "PASS" if ok else "FAIL", detail))

    mod = load_module(path)
    w0 = mod.World(seed=1, variant=0)
    man = w0.manual()
    errs = check_manual(man)
    note("manual", not errs, "; ".join(errs))
    if errs:
        return False, rep
    T, m, p = man["horizon"], len(man["controls"]), len(man["observables"])
    lo, hi, dlo, dhi = boxes(man)
    rng = np.random.default_rng(5)

    def run(seed, clean):
        w = mod.World(seed=seed, variant=0)
        r = np.random.default_rng(99)
        out = []
        for _ in range(3):
            w.reset()
            seq = _piecewise(r, T, lo, hi)
            out += [w.step([float(v) for v in seq[t]], clean=clean) for t in range(T)]
        return np.asarray(out, float)

    a, b, c = run(3, False), run(3, False), run(4, False)
    note("deterministic", a.shape == (3 * T, p) and np.array_equal(a, b), "same seed must repeat exactly")
    note("noise_varies", not np.array_equal(a, c), "different seeds must differ")
    t0 = time.time()
    run(5, True)
    note("fast", (time.time() - t0) / (3 * T) < 2e-3, "a step must take under 2 ms")
    note("logs", not _check_logs(mod, man), "; ".join(_check_logs(mod, man)))

    truth = w0.truth()
    tkeys = {"edges", "memory", "hidden_variation", "logs_confounded", "regime_switch",
             "false_claims", "description"}
    ok = set(truth) == tkeys and len(truth["false_claims"]) == len(man["claims"])
    note("truth_schema", ok, "truth keys must be exactly %s" % sorted(tkeys))
    if not ok:
        return False, rep

    fac = factory_of(mod, 0)
    ms = measure_structure(fac, man, 17)
    bad = []
    for i, cdef in enumerate(man["controls"]):
        for j, o in enumerate(man["observables"]):
            said, eff = bool(truth["edges"][cdef["name"]][o]), ms["edges"][i, j]
            if (said and eff < EDGE_YES) or (not said and eff > EDGE_NO):
                bad.append("%s->%s declared %s, measured effect %.3f" % (cdef["name"], o, said, eff))
    note("truth_edges", not bad, "; ".join(bad))
    if T > 1:
        said, eff = bool(truth["memory"]), ms["memory"]
        note("truth_memory", (eff >= EDGE_YES) if said else (eff <= EDGE_NO),
             "declared %s, measured %.3f" % (said, eff))
    said, eff = bool(truth["hidden_variation"]), ms["hidden_variation"]
    note("truth_hidden_variation", (eff >= EDGE_YES) if said else (eff <= EDGE_NO),
         "declared %s, measured %.3f" % (said, eff))

    results = {}
    for variant in (0, 1):
        fac = factory_of(mod, variant)
        tests = make_tests(fac, man, 1000 + variant)
        lab = Lab(mod.World(seed=2000 + variant, variant=variant))
        try:
            predict = mod.reference_solver(lab)
            sc = score_predictor(predict, tests)
        except Exception as e:  # noqa: BLE001
            sc = {"inside": 9.99, "outside": 9.99, "error": repr(e)}
        good = (sc["inside"] <= REF_INSIDE and (sc["outside"] is None or sc["outside"] <= REF_OUTSIDE)
                and lab.spent <= lab.budget)
        note("reference_solver_v%d" % variant, good,
             "inside %.3f (need <= %.2f), outside %.3f (need <= %.2f), spent %d of %d%s"
             % (sc["inside"], REF_INSIDE, sc["outside"], REF_OUTSIDE, lab.spent, lab.budget,
                " " + sc.get("error", "")))
        results["reference_v%d" % variant] = sc
        if variant == 0:
            mean = np.concatenate([np.asarray(e["y"], float) for e in lab.episodes]).mean(axis=0)
            null = score_predictor(lambda hu, hy, fu, mu=mean: np.tile(mu, (len(fu), 1)), tests)
            note("null_predictor_fails", null["inside"] >= 0.5, "mean-only inside error %.3f" % null["inside"])
            results["null"] = null
    if man["objective"] is not None:
        fac = factory_of(mod, 0)
        plan, val = reference_design(fac, man, 31)
        base, _ = objective_value(fac, man, ((lo + hi) / 2)[None, :], 31)
        ok = plan is not None and base is not None and val - base > 1e-6
        note("objective", ok, "a feasible plan better than mid-range must exist")
        results["design_reference"] = val
    rep["results"] = results
    passed = not rep["fail"]
    if verbose:
        print("RESULT: %s" % ("VALID" if passed else "INVALID: " + ", ".join(rep["fail"])))
    return passed, rep


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "validate":
        sys.exit(0 if validate(sys.argv[2])[0] else 1)
    if len(sys.argv) == 3 and sys.argv[1] == "manual":
        print(json.dumps(load_module(sys.argv[2]).World(seed=0, variant=0).manual(), indent=1))
        sys.exit(0)
    print(__doc__)
    sys.exit(2)

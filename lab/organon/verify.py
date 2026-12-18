"""Independent verification of somebody else's predictor by fresh experiment.

    python3 -s -P verify.py <world.py> <predictor.py | engine> <fraction> <seed>

Written after the freeze, as extension E1 (see Addendum B of PREREG.md). It
changes nothing in the frozen engine and uses its routines unchanged.

The verifier is not told how the predictor was made. It meets a new instance
of the world with a fresh budget, a fraction of the world's own. It runs
replicate groups for a noise floor, then runs drawn the way the task draws
its questions, and forecasts each run with the predictor. It grants the
inside claim only if the cautious bound on error beyond the noise floor is
at or below 0.10. It can do no experiment outside the lab range, so it says
nothing about the outside claim.
Prints one JSON line.
"""
import importlib.util
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bench       # noqa: E402
import organon     # noqa: E402
import run_arms    # noqa: E402

VERIFY_SEED = 3000     # a verifier run with seed s meets World(seed=3000 + s)
GRANT = 0.10           # the bench's own line for solved


class Boxed:
    """Any predict(hist_u, hist_y, future_u) seen through the engine's residual routine."""

    def __init__(self, fn, p):
        self.fn, self.p = fn, p

    def predict(self, hu, hy, fu):
        out = np.asarray(self.fn(np.array(hu, float), np.array(hy, float), np.array(fu, float)), float)
        return out.reshape(len(fu), self.p)


def verify(factory, predict, fraction, seed):
    man = factory(0).manual()
    T, B = man["horizon"], man["budget"]
    budget = max(int(fraction * B) // T * T, 6 * T)
    lab = bench.Lab(factory(VERIFY_SEED + seed), budget)
    spec = organon.Spec(man)
    rng = np.random.default_rng(7000 + seed)
    n = budget // T
    if T == 1:
        pts, reps = (4, 4) if n >= 40 else (3, 3)
    else:
        pts, reps = (2, 3) if n >= 12 else (1, 3)
    groups = []
    for _ in range(pts):
        plan = organon.plan_episode(rng, spec, "any")
        groups.append([organon.run_plan(lab, plan, "rep") for _ in range(reps)])
    floor = organon.noise_floor(spec, groups)
    runs = [g[0] for g in groups]                       # one run of each group also serves as a question
    while lab.remaining() >= T:
        runs.append(organon.run_plan(lab, organon.plan_episode(rng, spec, "any"), "ver"))
    box = Boxed(predict, spec.p)
    res, failures = [], 0
    for ep in runs:
        try:
            r = organon.task_residuals(spec, box, ep)[0]
            if not np.all(np.isfinite(r)):
                raise ValueError("non-finite")
            res.append(r)
        except Exception:
            failures += 1
    ys = np.vstack([ep["y"][spec.k if T > 1 else 0:] for ep in runs])
    sd = ys.std(axis=0) + 1e-12
    out = {"verify_budget": budget, "verify_runs": len(runs), "failures": failures}
    if failures or len(res) < 3:
        out.update({"bound_inside": None, "grant_inside": False})
        return out
    bound = organon.pooled_upper(spec, res, floor, sd)
    raw = float(np.mean(np.sqrt(np.mean(np.vstack(res) ** 2, axis=0)) / sd))
    out.update({"bound_inside": bound, "raw_inside": raw, "grant_inside": bool(bound <= GRANT)})
    return out


def load_predict(path):
    folder = os.path.dirname(os.path.abspath(path))
    cwd = os.getcwd()
    os.chdir(folder)                     # a predictor may read params.json by a relative path
    try:
        spec = importlib.util.spec_from_file_location("handed_in_predictor", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        os.chdir(cwd)
    return mod.predict


if __name__ == "__main__":
    world, what, fraction, seed = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4])
    factory = bench.factory_of(bench.load_module(world), 0)
    row = {"world": world, "what": os.path.basename(os.path.dirname(os.path.abspath(what))) if what != "engine" else "engine",
           "fraction": fraction, "seed": seed}
    try:
        if what == "engine":
            lab = bench.Lab(factory(run_arms.WORLD_SEED), None)
            eng = organon.Engine(lab, "full", 0, False, None).run()
            predict, own = eng["predict"], eng["claims"]["inside"]
            row["own_claim_inside"] = bool(own)
        else:
            predict = load_predict(what)
        if what != "engine":
            os.chdir(os.path.dirname(os.path.abspath(what)))
        row.update(verify(factory, predict, fraction, seed))
    except Exception as ex:
        row.update({"error": repr(ex), "grant_inside": False})
    print(json.dumps(row))

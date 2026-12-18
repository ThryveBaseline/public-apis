"""ORO-MOTOR-03: draw fresh hidden motor cases from case templates.

    python3 fresh3.py <secret seed> <out cases.json>

The templates T1-T6 and their draws are ORO-MOTOR-02's (om2/code/fresh.py). Two things change:

- The key ("correct") is the corrected key of ORO-MOTOR-02 (om2/code/score2_posthoc.py),
  fixed before any case is drawn. It treats Coulomb friction and a constant load as
  practically equivalent on this domain (om2/code/coul_load.py: readings differ by at most
  2.6e-10 A and 5.1e-9 rad/s under every action, against noise of 0.02 A and 0.5 rad/s).
  Without the calibrated speed sensor, a constant load, a current bias and Coulomb friction
  are pairwise equivalent: under current-only readings each is a constant offset of the
  current (exact for load and bias in this linear model; for Coulomb as above). A
  "lenient" key, the ORO-MOTOR-02 registered key, is kept beside it.
- A seventh template, T7, built to expose v1.1's confirmation step:
  T7  candidates: current bias; current bias + load. All actions. Truth: current bias and a
      load. Under current-only readings the larger family is equivalent to the smaller one,
      so pruning by parsimony drops it after the passive record. Only the calibrated speed
      sensor separates them. Key: ABSTAIN coul+ibias|ibias+load (load~coul); lenient:
      SELECT ibias+load.

Nine cases: T1, T1, T2, T3, T4, T5, T6, T7, T7, shuffled and labelled N1..N9.
"""
import json
import sys

import numpy as np

sys.path.insert(0, "/home/user/public-apis/lab/oromotor")
import motor as M  # noqa: E402

TEMPLATES = ["T1", "T1", "T2", "T3", "T4", "T5", "T6", "T7", "T7"]
ALL = list(M.ORDER)
NOSPEED = [a for a in M.ORDER if a != "cal_speed"]


def draw(tpl, rng):
    if tpl == "T1":
        kind = str(rng.choice(["R", "load", "ibias"]))
        truth = {"R": {"R": float(rng.uniform(1.6, 2.6))},
                 "load": {"tx": float(rng.uniform(0.003, 0.006))},
                 "ibias": {"bi": float(rng.uniform(0.05, 0.10))}}[kind]
        key = ["ABSTAIN", "coul|load"] if kind == "load" else ["SELECT", kind]
        return dict(cands=[["R"], ["load"], ["ibias"]], actions=ALL, truth=truth, kind=kind,
                    correct=key, lenient=["SELECT", kind])
    if tpl == "T2":
        kind = str(rng.choice(["load", "ibias"]))
        truth = {"load": {"tx": float(rng.uniform(0.003, 0.006))},
                 "ibias": {"bi": float(rng.uniform(0.05, 0.10))}}[kind]
        return dict(cands=[["load"], ["ibias"]], actions=NOSPEED, truth=truth, kind=kind,
                    correct=["ABSTAIN", "coul|ibias|load"], lenient=["ABSTAIN", "ibias|load"])
    if tpl == "T3":
        kind = str(rng.choice(["imb", "pickup"]))
        truth = ({"m": float(rng.uniform(0.012, 0.03))} if kind == "imb"
                 else {"ap": float(rng.uniform(0.012, 0.03)), "fp": float(M.rotor_hz_nominal())})
        return dict(cands=[["imb"], ["pickup"]], actions=ALL, truth=truth, kind=kind,
                    correct=["SELECT", kind], lenient=["SELECT", kind])
    if tpl == "T4":
        kind = str(rng.choice(["quad", "visc"]))
        extra = float(rng.uniform(0.003, 0.006))
        w = M.MotorWorld({}, [], 0).steady((), np.zeros(0))[1]
        truth = {"cq": extra / (w * w)} if kind == "quad" else {"db": extra / w}
        return dict(cands=[["load"], ["ibias"]], actions=ALL, truth=truth, kind=kind,
                    correct=["SELECT", kind], lenient=["SELECT", kind])
    if tpl == "T5":
        return dict(cands=[["load"], ["ibias"]], actions=ALL, truth={"ks": float(rng.uniform(0.09, 0.12))},
                    kind="sat", correct=["NONE", ""], lenient=["NONE", ""])
    if tpl == "T6":
        return dict(cands=[[], ["R"], ["load"], ["ibias"]], actions=ALL, truth={}, kind="nominal",
                    correct=["SELECT", "nominal"], lenient=["SELECT", "nominal"])
    if tpl == "T7":
        truth = {"bi": float(rng.uniform(0.05, 0.10)), "tx": float(rng.uniform(0.003, 0.006))}
        return dict(cands=[["ibias"], ["ibias", "load"]], actions=ALL, truth=truth, kind="ibias+load",
                    correct=["ABSTAIN", "coul+ibias|ibias+load"], lenient=["SELECT", "ibias+load"])
    raise ValueError(tpl)


def main(seed, out):
    rng = np.random.default_rng(int(seed))
    order = rng.permutation(len(TEMPLATES))
    cases = []
    for k, j in enumerate(order):
        c = draw(TEMPLATES[j], rng)
        c.update(case="N%d" % (k + 1), template=TEMPLATES[j])
        cases.append(c)
    json.dump(cases, open(out, "w"), indent=1, sort_keys=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

"""ORO-MOTOR-02: draw fresh hidden motor cases from case templates.

    python3 fresh.py <secret seed> <out cases.json>

The templates fix the candidate list and the available actions. The hidden truth (which
mechanism, and its size) is drawn from the secret seed. The correct outcome follows from
the physics of the truth, not from any method's behaviour:

  T1  candidates R, load, current bias; all actions.  truth in {R, load, ibias}: SELECT it
  T2  candidates load, current bias; no calibrated speed.  truth in {load, ibias}:
      ABSTAIN {ibias, load} (exact symmetry under current-only readings)
  T3  candidates imbalance, coherent pickup at the nominal rotor frequency.  SELECT truth
  T4  candidates load, current bias; truth in {quad, visc} (library, not offered): SELECT it
  T5  candidates load, current bias; truth = torque-per-amp loss at high current (not in the
      library): NONE (ABSTAIN also accepted, as in the development grading)
  T6  candidates nominal, R, load, current bias; nothing wrong: SELECT nominal

Eight cases: T1, T1, T2, T3, T3, T4, T5, T6, shuffled and labelled M1..M8.
"""
import json
import sys

import numpy as np

sys.path.insert(0, "/home/user/public-apis/lab/oromotor")
import motor as M  # noqa: E402

TEMPLATES = ["T1", "T1", "T2", "T3", "T3", "T4", "T5", "T6"]
ALL = list(M.ORDER)
NOSPEED = [a for a in M.ORDER if a != "cal_speed"]


def draw(tpl, rng):
    if tpl == "T1":
        kind = str(rng.choice(["R", "load", "ibias"]))
        truth = {"R": {"R": float(rng.uniform(1.6, 2.6))},
                 "load": {"tx": float(rng.uniform(0.003, 0.006))},
                 "ibias": {"bi": float(rng.uniform(0.05, 0.10))}}[kind]
        return dict(cands=[["R"], ["load"], ["ibias"]], actions=ALL, truth=truth, kind=kind,
                    correct=["SELECT", kind])
    if tpl == "T2":
        kind = str(rng.choice(["load", "ibias"]))
        truth = {"load": {"tx": float(rng.uniform(0.003, 0.006))},
                 "ibias": {"bi": float(rng.uniform(0.05, 0.10))}}[kind]
        return dict(cands=[["load"], ["ibias"]], actions=NOSPEED, truth=truth, kind=kind,
                    correct=["ABSTAIN", "ibias|load"])
    if tpl == "T3":
        kind = str(rng.choice(["imb", "pickup"]))
        truth = ({"m": float(rng.uniform(0.012, 0.03))} if kind == "imb"
                 else {"ap": float(rng.uniform(0.012, 0.03)), "fp": float(M.rotor_hz_nominal())})
        return dict(cands=[["imb"], ["pickup"]], actions=ALL, truth=truth, kind=kind,
                    correct=["SELECT", kind])
    if tpl == "T4":
        kind = str(rng.choice(["quad", "visc"]))
        extra = float(rng.uniform(0.003, 0.006))
        w = M.MotorWorld({}, [], 0).steady((), np.zeros(0))[1]
        truth = {"cq": extra / (w * w)} if kind == "quad" else {"db": extra / w}
        return dict(cands=[["load"], ["ibias"]], actions=ALL, truth=truth, kind=kind,
                    correct=["SELECT", kind])
    if tpl == "T5":
        return dict(cands=[["load"], ["ibias"]], actions=ALL, truth={"ks": float(rng.uniform(0.09, 0.12))},
                    kind="sat", correct=["NONE", ""])
    if tpl == "T6":
        return dict(cands=[[], ["R"], ["load"], ["ibias"]], actions=ALL, truth={}, kind="nominal",
                    correct=["SELECT", "nominal"])
    raise ValueError(tpl)


def main(seed, out):
    rng = np.random.default_rng(int(seed))
    order = rng.permutation(len(TEMPLATES))
    cases = []
    for k, j in enumerate(order):
        c = draw(TEMPLATES[j], rng)
        c.update(case="M%d" % (k + 1), template=TEMPLATES[j])
        cases.append(c)
    json.dump(cases, open(out, "w"), indent=1, sort_keys=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

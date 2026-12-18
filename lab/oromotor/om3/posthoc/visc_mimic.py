"""ORO-MOTOR-03, post hoc (written after scoring): can viscous drag be told from load + fan drag at T4's strengths?
Noiseless viscous-drag data under three designs within the budget of 16; fit the two-mechanism rivals; report the
power of the planner's own absolute adequacy test (planner v2's precheck statistic) to reject each rival.
python3 -s visc_mimic.py"""
import sys
import numpy as np
sys.path.insert(0, "/home/user/public-apis/lab/oromotor")
import motor as M  # noqa: E402
from planner2 import Planner2  # noqa: E402

w = M.MotorWorld({}, [], 0).steady((), np.zeros(0))[1]
DESIGNS = {"each action once": None,
           "N2 as run": ["hold12", "cal_speed", "stair", "step18", "step3"],
           "speed twice": ["hold12", "cal_speed", "cal_speed", "stair", "step3"]}
print("nominal speed", round(float(w), 2))
for extra in (0.003, 0.0045, 0.006, 0.0068):
    db = extra / w
    p = Planner2(M.MotorWorld({"db": db}, [["load"], ["ibias"]], 0, actions=list(M.ORDER), budget=16))
    for dn, des in DESIGNS.items():
        design = p._full_design() if des is None else des
        data = p._noiseless(("visc",), np.array([db]), design)
        row = [f"extra {extra:.4f} N*m (db {db:.3e})", dn]
        for rival in (("load", "quad"), ("coul", "quad"), ("load",), ("quad",)):
            f = p.fit(rival, data=data)
            row.append(f"{'+'.join(rival)}: ss {f.ss:.2f} power {p._detect(f):.3f}")
        print(" | ".join(row), flush=True)

import sys, time
sys.path.insert(0, "/home/user/public-apis/lab/oromotor")
import motor as M
from planner2 import Planner2
for name, acts in (("all", M.ORDER), ("nospeed", [a for a in M.ORDER if a != "cal_speed"])):
    t = time.time()
    p = Planner2(M.MotorWorld({}, [["load"], ["ibias"]], 0, actions=acts, budget=16))
    eq = p.precheck()
    print(name, "%.1f s" % (time.time() - t), {k: sorted(v) for k, v in eq.items() if v})
    low = sorted([r for r in p.pre_rows if r["power"] < 0.5], key=lambda r: r["power"])
    for r in low[:30]:
        print("  ", r["true"], "->", r["rival"], r["size"], r["noncentrality"], r["power"])

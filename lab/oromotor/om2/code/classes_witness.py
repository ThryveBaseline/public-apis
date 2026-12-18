# Code-level witness for the non-transitive merge in Planner._classes (review point from the other lab).
import sys, types
sys.path.insert(0, sys.argv[1])
import planner
P = {("A","B"):0.04, ("B","A"):0.04, ("B","C"):0.04, ("C","B"):0.04, ("A","C"):0.20, ("C","A"):0.20}
fake = types.SimpleNamespace()
fake._pair_power = lambda S, a, full=False: {(i, j): P[(i, j)] for i in S for j in S if i != j}
cls, pw, checked = planner.Planner._classes(fake, ["A", "B", "C"], ["act1"])
print("ED_MIN =", planner.ED_MIN)
print("classes:", cls)
print("pairs checked with full refits:", checked)
print("best single-action separation A vs C:", P[("A","C")])

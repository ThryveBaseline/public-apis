# v2 on the non-transitive witness: A-B 0.04, B-C 0.04, A-C 0.20 must not end in ABSTAIN
import sys, types
sys.path.insert(0, "/home/user/public-apis/lab/oromotor")
import planner2
P = {("A","B"):0.04, ("B","A"):0.04, ("B","C"):0.04, ("C","B"):0.04, ("A","C"):0.20, ("C","A"):0.20}
fake = types.SimpleNamespace()
fake._pair_power = lambda S, a, full=False: {(i, j): P[(i, j)] for i in S for j in S if i != j}
sep, pw, checked = planner2.Planner2._separations(fake, ["A", "B", "C"], ["act1"])
sepable = [p for p, s in sep.items() if s >= planner2.ED_MIN]
print("separations:", sep); print("separable pairs:", sepable, "-> ABSTAIN" if not sepable else "-> continue discriminating")

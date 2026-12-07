import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import *  # noqa

P = []


def p(name, raw, exp):
    P.append((name, raw, exp))


def five(**over):
    s = list(BASE_STOPS)
    for i, t in over.items():
        s[int(i[1:])] = t
    return s


p("3.7 dwell 16 at stop 3", rec(_stops=five(s3=("NCL", "08:36", "08:52", 3))), "R")
p("3.7 mid arr null at stop 3", rec(_stops=five(s3=("NCL", None, "08:40", 3))), "R")
p("3.7 order violation stop2 vs stop1", rec(_stops=five(s2=("DAR", "07:34", "08:04", 1))), "R")
p("3.8 cancelled later middle", rec(cancelled='["NCL"]'), "A")

if __name__ == "__main__":
    print(len(P), "probes")
    if len(sys.argv) > 1 and sys.argv[1] == "go":
        for name, raw, exp in P:
            res = run_all(name, raw, exp, variants=["V05", "V06", "V07"])
            show(name, res, exp)
        print(counts())

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import *  # noqa

P = []


def p(name, raw, exp):
    P.append((name, raw, exp))


p("3.5 cap 0 res 0", rec(capacity="0", reserved="0"), "R")
p("3.5 cap 0 no res", rec(capacity="0", reserved=None), "R")
p("3.2 sid 'N14417'", rec(service_id=J("N14417")), "R")
p("3.7 code 'Y1K'", rec(_stops=[("LDS", None, "07:05", 4), ("Y1K", "07:31", "07:34", 2), ("EDB", "10:12", None, 7)]), "R")
p("2.2 notes mimic key text", rec(notes=J('"capacity": 1, "service_id": "X"')), "A")
p("3.7 last arr '10:60'", rec(_stops=[("LDS", None, "07:05", 4), ("YRK", "07:31", "07:34", 2), ("EDB", "10:60", None, 7)]), "R")
for s in ["2026-01-31", "2026-03-31", "2026-05-31", "2026-10-31"]:
    p("3.4 date %r" % s, rec(service_date=J(s)), "A")

if __name__ == "__main__":
    print(len(P), "probes")
    if len(sys.argv) > 1 and sys.argv[1] == "go":
        for name, raw, exp in P:
            res = run_all(name, raw, exp)
            show(name, res, exp)
        print(counts())

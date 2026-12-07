import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import *  # noqa

P = []


def p(name, raw, exp):
    P.append((name, raw, exp))


B = rec()


def mid(code="YRK", arr="07:31", dep="07:34", plat=2, nxt_arr="10:12", first=("LDS", None, "07:05", 4), last_code="EDB", last_plat=7):
    return [first, (code, arr, dep, plat), (last_code, nxt_arr, None, last_plat)]


# 1.1 bytes vs characters
nb = rec(notes=J("\U0001F600" * 200))
p("1.1 32769 bytes multibyte", nb + " " * (32769 - len(nb.encode())), "R")
# escapes decoded before checks (sec 4 / 2.2)
p("esc key", B.replace('"service_id"', '"service\\u005fid"'), "A")
p("esc values top", rec(service_id='"\\u004eR4417"', operator='"NORTH\\u004cINE"', service_date='"2026\\u002d03-14"'), "A")
p("esc values stop", rec(_stops=[[("code", '"\\u004cDS"'), ("arr", "null"), ("dep", '"07:0\\u0035"'), ("platform", "4")], ("EDB", "10:12", None, 7)]), "A")
p("3.9 notes raw FEFF", rec(notes=J("a﻿b")), "A")
p("3.9 notes esc NUL", rec(notes='"a\\u0000b"'), "A")
p("3.9 notes raw DEL", rec(notes='"a\x7fb"'), "A")
# time formats on dep / first / last
p("3.7 mid dep '7:34'", rec(_stops=mid(dep="7:34")), "R")
p("3.7 mid dep '07:34\\n'", rec(_stops=mid(dep="07:34\n")), "R")
p("3.7 mid dep '07:60'", rec(_stops=mid(dep="07:60")), "R")
p("3.7 first dep '7:05'", rec(_stops=mid(first=("LDS", None, "7:05", 4))), "R")
p("3.7 first dep '06:60'", rec(_stops=mid(first=("LDS", None, "06:60", 4))), "R")
p("3.7 last arr '10:12\\n'", rec(_stops=mid(nxt_arr="10:12\n")), "R")
p("3.7 last arr '9:12'", rec(_stops=mid(nxt_arr="9:12")), "R")
p("3.7 first code 'lds'", rec(_stops=mid(first=("lds", None, "07:05", 4))), "R")
p("3.7 last code 'ED1'", rec(_stops=mid(last_code="ED1")), "R")
p("3.7 last platform 13", rec(_stops=mid(last_plat=13)), "R")
p("3.7 first platform true", rec(_stops=mid(first=("LDS", None, "07:05", "true"))), "R")
# dates
for s, e in [("2026-06-31", "R"), ("2026-09-31", "R"), ("2026-11-31", "R"), ("2026-02-29", "R"), ("2028-02-30", "R"),
             ("2026-08-31", "A"), ("2026-07-31", "A"), ("abcd-ef-gh", "R")]:
    p("3.4 date %r" % s, rec(service_date=J(s)), e)
# integers
p("2.4 reserved 3e2", rec(reserved="3e2"), "R")
p("2.4 platform 1e0", rec(_stops=mid(plat="1e0")), "R")
p("2.4 capacity 480.5", rec(capacity="480.5"), "R")
# whitespace
p("2.1 CR/TAB between tokens", json.dumps(json.loads(B), indent="\t", separators=("\r\t,\r", "\t: ")).replace("\n", "\r\n"), "A")
p("2.1 trailing NUL", B + "\x00", "R")
# crash-shaped
for t in ["0731", "07:3:", "ab:cd"]:
    p("3.7 time %r" % t, rec(_stops=mid(arr=t)), "R")
p("3.7 code null", rec(_stops=[("LDS", None, "07:05", 4), [("code", "null"), ("arr", '"07:31"'), ("dep", '"07:34"'), ("platform", "2")], ("EDB", "10:12", None, 7)]), "R")
p("3.7 platform []", rec(_stops=mid(plat="[]")), "R")
p("3.7 first arr {}", rec(_stops=[[("code", '"LDS"'), ("arr", "{}"), ("dep", '"07:05"'), ("platform", "4")], ("EDB", "10:12", None, 7)]), "R")
p("3.8 cancelled [{}]", rec(cancelled='[{"a":1}]'), "R")
p("3.2 sid list", rec(service_id='["NR4417"]'), "R")
p("3.3 op dict", rec(operator='{"a":1}'), "R")
p("3.9 notes list", rec(notes='["a"]'), "R")
p("2.1 empty object", "{}", "R")
p("3.2 sid 'Nr4417'", rec(service_id=J("Nr4417")), "R")

if __name__ == "__main__":
    print(len(P), "probes")
    if len(sys.argv) > 1 and sys.argv[1] == "go":
        for name, raw, exp in P:
            res = run_all(name, raw, exp)
            show(name, res, exp)
        print(counts())

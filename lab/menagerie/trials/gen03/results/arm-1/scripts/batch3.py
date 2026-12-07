import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import *  # noqa
from batch1 import mk  # noqa

P = []


def p(name, raw, exp):
    P.append((name, raw, exp))


B = rec()
# member order
p("3.1 member order top", obj([("stops", stops_raw(BASE_STOPS)), ("reserved", "312"), ("notes", '"x"'), ("capacity", "480"),
                               ("service_date", J("2026-03-14")), ("operator", J("NORTHLINE")), ("service_id", J("NR4417"))]), "A")
p("3.7 stop key order", rec(_stops=[[("platform", "4"), ("dep", '"07:05"'), ("arr", "null"), ("code", '"LDS"')],
                                    [("dep", '"07:34"'), ("code", '"YRK"'), ("platform", "2"), ("arr", '"07:31"')],
                                    [("dep", "null"), ("platform", "7"), ("arr", '"10:12"'), ("code", '"EDB"')]]), "A")
# superscript digits (isdigit True, int() fails)
p("3.7 time superscript", rec(_stops=[("LDS", None, "07:05", 4), ("YRK", "0²:31", "07:34", 2), ("EDB", "10:12", None, 7)]), "R")
p("3.4 date superscript", rec(service_date=J("2026-0²-14")), "R")
p("3.2 sid superscript", rec(service_id=J("NR441²")), "R")
# lone surrogates
p("6 notes lone surrogate", rec(notes='"\\ud800"'), "?")
p("3.1 key lone surrogate", rec(**{"\ud800x": "1"}).replace('"\ud800x"', '"\\ud800x"'), "R")
# cancelled partial membership
p("3.8 cancelled [YRK,XXX]", rec(cancelled='["YRK","XXX"]'), "R")
# utf-8 classes
p("1.3 above 10FFFF", rec(notes='"ab').encode().replace(b'"ab', b'"a\xf4\x90\x80\x80b"'), "R")
p("1.3 lone continuation", rec(notes='"ab').encode().replace(b'"ab', b'"a\x80b"'), "R")
p("1.3 max code points ok", rec(notes=J("a\U0010FFFF￿b")), "A")
# far duplicate among 24 stops
s24 = mk(24)
s24[20] = (s24[3][0],) + s24[20][1:]
p("3.7 dup code far (24)", rec(_stops=s24), "R")
p("3.7 first stop extra member", rec(_stops=[stop("LDS", None, "07:05", 4) + [("x", "1")], ("EDB", "10:12", None, 7)]), "R")
p("3.7 last stop missing member", rec(_stops=[("LDS", None, "07:05", 4), stop("EDB", "10:12", None, 7)[:3]]), "R")
# all hours / digits
hrs = [("AAA", None, "01:10", 1)]
for i, h in enumerate(range(2, 23)):
    m = (i * 7) % 50
    hrs.append(("B" + chr(65 + i // 26) + chr(65 + i % 26), "%02d:%02d" % (h, m), "%02d:%02d" % (h, m + 9), 1 + i % 12))
hrs.append(("ZZZ", "23:59", None, 12))
p("3.7 all hours", rec(_stops=hrs), "A")
# notes normalisation / stripping
p("3.9 notes 201 trailing spaces", rec(notes=J("a" * 199 + "  ")), "R")
p("3.9 notes 202 combining", rec(notes=J("é" * 101)), "R")
# fullwidth (NFKC) forms
p("3.2 sid fullwidth", rec(service_id=J("ＮＲ４４１７")), "R")
p("3.3 op fullwidth", rec(operator=J("ＭＥＴＲＯ")), "R")
p("3.7 code fullwidth", rec(_stops=[("LDS", None, "07:05", 4), ("ＹＲＫ", "07:31", "07:34", 2), ("EDB", "10:12", None, 7)]), "R")

if __name__ == "__main__":
    print(len(P), "probes")
    if len(sys.argv) > 1 and sys.argv[1] == "go":
        for name, raw, exp in P:
            res = run_all(name, raw, exp)
            show(name, res, exp)
        print(counts())

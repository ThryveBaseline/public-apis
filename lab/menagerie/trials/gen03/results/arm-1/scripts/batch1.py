import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import *  # noqa

P = []


def p(name, raw, exp):
    P.append((name, raw, exp))


ex = {}
for i in (1, 2, 3):
    with open(os.path.join(ARM, "examples", "valid-%d.json" % i), "rb") as fh:
        ex[i] = fh.read()
p("ex1", ex[1], "A")
p("ex2", ex[2], "A")
p("ex3", ex[3], "A")
B = rec()
p("base", B, "A")

# --- 1.x bytes
p("1.2 bom", b"\xef\xbb\xbf" + B.encode(), "R")
p("1.1 size 32768", B + " " * (32768 - len(B)), "A")
p("1.1 size 32769", B + " " * (32769 - len(B)), "R")
p("1.3 overlong", rec(notes='"ab').encode() .replace(b'"ab', b'"a\xc0\xafb"'), "R")
p("1.3 enc surrogate", rec(notes='"ab').encode().replace(b'"ab', b'"a\xed\xa0\x80b"'), "R")
p("1.3 truncated", rec(notes='"ab').encode().replace(b'"ab', b'"a\xe2\x82b"'), "R")
p("1.3 byte FF", rec(notes='"ab').encode().replace(b'"ab', b'"a\xffb"'), "R")
p("1.3 nonascii notes ok", rec(notes=J("café ü 日本 😀")), "A")

# --- 2.1 JSON
p("2.1 ws around", " \t\r\n" + B + " \t\r\n", "A")
p("2.1 trailing FF", B + "\x0c", "R")
p("2.1 trailing NBSP", B + " ", "R")
p("2.1 trailing VT", B + "\x0b", "R")
p("2.1 trailing U+2028", B + " ", "R")
p("2.1 two objects", B + B, "R")
p("2.1 top array", "[" + B + "]", "R")
p("2.1 top null", "null", "R")
p("2.1 top string", '"abc"', "R")
p("2.1 top number", "5", "R")
p("2.1 empty", "", "R")
p("2.1 trailing comma", B[:-1] + ",}", "R")
p("2.1 raw tab in string", rec(notes='"a\tb"'), "R")
p("2.1 bad escape", rec(notes='"a\\x41b"'), "R")
p("2.1 leading zero", rec(capacity="0480"), "R")
p("2.1 plus sign", rec(capacity="+480"), "R")
p("2.1 trailing garbage", B + "x", "R")
p("2.1 single quotes", rec(notes="'abc'"), "R")
p("2.1 comment", B[:-1] + "/*c*/}", "R")
p("2.1 deep nesting top", "[" * 16000 + "]" * 16000, "R")
p("2.1 deep nesting member", rec(notes="[" * 10000 + "]" * 10000), "R")

# --- 2.2 duplicates
p("2.2 dup service_id", B[:-1] + ',"service_id":"NR4417"}', "R")
p("2.2 dup via escape", B[:-1] + ',"service\\u005fid":"NR4417"}', "R")
p("2.2 dup in stop", rec(_stops=[("LDS", None, "07:05", 4), obj(stop("YRK", "07:31", "07:34", 2) + [("platform", "2")]), ("EDB", "10:12", None, 7)]), "R")
p("2.2 dup notes", rec(notes='"a"')[:-1] + ',"notes":"b"}', "R")

# --- 2.3 NaN/Infinity
p("2.3 reserved NaN", rec(reserved="NaN"), "R")
p("2.3 capacity Infinity", rec(capacity="Infinity"), "R")
p("2.3 reserved -Infinity", rec(reserved="-Infinity"), "R")
p("2.3 platform NaN", rec(_stops=[("LDS", None, "07:05", "NaN"), ("EDB", "10:12", None, 7)]), "R")

# --- 3.5 capacity / 2.4
p("3.5 cap 480.0", rec(capacity="480.0"), "R")
p("3.5 cap 4.8e2", rec(capacity="4.8e2"), "R")
p("3.5 cap 480e0", rec(capacity="480e0"), "R")
p("3.5 cap true", rec(capacity="true", reserved=None), "R")
p("3.5 cap string", rec(capacity='"480"'), "R")
p("3.5 cap 49", rec(capacity="49", reserved="0"), "R")
p("3.5 cap 50", rec(capacity="50", reserved="0"), "A")
p("3.5 cap 1200", rec(capacity="1200"), "A")
p("3.5 cap 1201", rec(capacity="1201"), "R")
p("3.5 cap huge digits", rec(capacity="9" * 5000), "R")
p("3.5 cap 1e400", rec(capacity="1e400"), "R")
p("3.5 cap -480", rec(capacity="-480"), "R")
p("3.5 cap null", rec(capacity="null"), "R")

# --- 3.6 reserved
p("3.6 res = cap", rec(reserved="480"), "A")
p("3.6 res cap+1", rec(reserved="481"), "R")
p("3.6 res 0", rec(reserved="0"), "A")
p("3.6 res -1", rec(reserved="-1"), "R")
p("3.6 res true", rec(reserved="true"), "R")
p("3.6 res false", rec(reserved="false"), "R")
p("3.6 res 312.0", rec(reserved="312.0"), "R")
p("3.6 res absent", rec(reserved=None), "A")
p("3.6 res null", rec(reserved="null"), "R")
p("3.6 res string", rec(reserved='"312"'), "R")

# --- 3.1 members
for k in ["service_id", "operator", "service_date", "capacity", "stops"]:
    p("3.1 missing " + k, rec(**{k: None}), "R")
p("3.1 extra foo", rec(foo="1"), "R")
p("3.1 extra Notes", rec(Notes='"x"'), "R")
p("3.1 all optional", rec(cancelled='["YRK"]', notes='"hi"'), "A")

# --- 3.2 service_id
for s, e in [("nr4417", "R"), ("NR441", "R"), ("NR44170", "R"), ("NRX417", "R"), ("NR4417\n", "R"),
             ("NR٤417", "R"), ("ÄR4417", "R"), ("NR４417", "R"), ("AZ0099", "A"), (" NR4417", "R")]:
    p("3.2 sid %r" % s, rec(service_id=J(s)), e)
p("3.2 sid int", rec(service_id="4417"), "R")

# --- 3.3 operator
for s, e in [("northline", "R"), ("Northline", "R"), ("NORTHLINE ", "R"), ("COASTAL", "A"), ("METRO", "A"),
             ("METRO\n", "R"), ("NORTH", "R")]:
    p("3.3 op %r" % s, rec(operator=J(s)), e)
p("3.3 op null", rec(operator="null"), "R")
p("3.3 op list", rec(operator='["METRO"]'), "R")

# --- 3.4 service_date
for s, e in [("2024-12-31", "R"), ("2025-01-01", "A"), ("2030-12-31", "A"), ("2031-01-01", "R"),
             ("2028-02-29", "A"), ("2027-02-29", "R"), ("2026-04-31", "R"), ("2026-13-01", "R"),
             ("2026-00-10", "R"), ("2026-01-00", "R"), ("2026-3-14", "R"), ("20260314", "R"),
             ("2026-03-14\n", "R"), ("2026/03/14", "R"), ("2026-W11-6", "R"), ("２０２６-03-14", "R"),
             ("2026-03-14T00:00", "R"), ("2026-+3-14", "R"), ("2028-02-30", "R"), ("2025-12-31", "A")]:
    p("3.4 date %r" % s, rec(service_date=J(s)), e)
p("3.4 date int", rec(service_date="20260314"), "R")


# --- 3.7 stops
def mk(n, start=300, gap=10, dwell=2):
    out = []
    t = start
    for i in range(n):
        code = "A" + chr(65 + i // 26) + chr(65 + i % 26)
        arr = None if i == 0 else "%02d:%02d" % divmod(t, 60)
        dep = None if i == n - 1 else "%02d:%02d" % divmod(t + (0 if i == 0 else dwell), 60)
        out.append((code, arr, dep, 1 + i % 12))
        t += gap
    return out


p("3.7 1 stop", rec(_stops=[("LDS", None, "07:05", 4)]), "R")
p("3.7 2 stops", rec(_stops=[("LDS", None, "07:05", 4), ("EDB", "10:12", None, 7)]), "A")
p("3.7 24 stops", rec(_stops=mk(24)), "A")
p("3.7 25 stops", rec(_stops=mk(25)), "R")
p("3.7 stops []", rec(stops="[]"), "R")
p("3.7 stops obj", rec(stops='{"a":1}'), "R")
p("3.7 stop number", rec(_stops=[("LDS", None, "07:05", 4), "5", ("EDB", "10:12", None, 7)]), "R")
p("3.7 stop null", rec(_stops=[("LDS", None, "07:05", 4), "null", ("EDB", "10:12", None, 7)]), "R")
p("3.7 stop array", rec(_stops=[("LDS", None, "07:05", 4), '["YRK","07:31","07:34",2]', ("EDB", "10:12", None, 7)]), "R")
p("3.7 stop missing platform", rec(_stops=[("LDS", None, "07:05", 4), stop("YRK", "07:31", "07:34")[:3], ("EDB", "10:12", None, 7)]), "R")
p("3.7 stop extra member", rec(_stops=[("LDS", None, "07:05", 4), stop("YRK", "07:31", "07:34") + [("x", "1")], ("EDB", "10:12", None, 7)]), "R")


def mid(code="YRK", arr="07:31", dep="07:34", plat=2, nxt_arr="10:12"):
    return [("LDS", None, "07:05", 4), (code, arr, dep, plat), ("EDB", nxt_arr, None, 7)]


for c, e in [("yrk", "R"), ("YR", "R"), ("YRKS", "R"), ("ÄRK", "R"), ("YRK\n", "R"), ("Y1K", "R")]:
    p("3.7 code %r" % c, rec(_stops=mid(code=c)), e)
p("3.7 code int", rec(_stops=[("LDS", None, "07:05", 4), stop("YRK", "07:31", "07:34")[:0] + [("code", "123"), ("arr", '"07:31"'), ("dep", '"07:34"'), ("platform", "2")], ("EDB", "10:12", None, 7)]), "R")
p("3.7 code dup nonadj", rec(_stops=[("LDS", None, "07:05", 4), ("YRK", "07:31", "07:34", 2), ("LDS", "08:02", "08:04", 1), ("EDB", "10:12", None, 7)]), "R")
p("3.7 code dup adj", rec(_stops=[("LDS", None, "07:05", 4), ("YRK", "07:31", "07:34", 2), ("YRK", "08:02", "08:04", 1), ("EDB", "10:12", None, 7)]), "R")
p("3.7 code dup first-last", rec(_stops=[("LDS", None, "07:05", 4), ("YRK", "07:31", "07:34", 2), ("LDS", "10:12", None, 7)]), "R")
# times
p("3.7 last arr 24:00", rec(_stops=[("LDS", None, "07:05", 4), ("EDB", "24:00", None, 7)]), "R")
p("3.7 last arr 23:59", rec(_stops=[("LDS", None, "07:05", 4), ("EDB", "23:59", None, 7)]), "A")
p("3.7 first dep 00:00", rec(_stops=[("LDS", None, "00:00", 4), ("EDB", "00:01", None, 7)]), "A")
for t in ["7:31", "07:60", "07:31\n", " 7:31", "０7:31", "07-31", "07:3", "07:31:00", "7:310", "+7:31"]:
    p("3.7 time %r" % t, rec(_stops=mid(arr=t)), "R")
p("3.7 time number", rec(_stops=[("LDS", None, "07:05", 4), [("code", '"YRK"'), ("arr", "731"), ("dep", '"07:34"'), ("platform", "2")], ("EDB", "10:12", None, 7)]), "R")
p("3.7 first arr time", rec(_stops=[("LDS", "07:00", "07:05", 4), ("EDB", "10:12", None, 7)]), "R")
p("3.7 first dep null", rec(_stops=[("LDS", None, None, 4), ("EDB", "10:12", None, 7)]), "R")
p("3.7 last dep time", rec(_stops=[("LDS", None, "07:05", 4), ("EDB", "10:12", "10:14", 7)]), "R")
p("3.7 last arr null", rec(_stops=[("LDS", None, "07:05", 4), ("EDB", None, None, 7)]), "R")
p("3.7 mid arr null", rec(_stops=mid(arr=None)), "R")
p("3.7 mid dep null", rec(_stops=mid(dep=None)), "R")
p("3.7 dwell 15", rec(_stops=mid(arr="07:31", dep="07:46")), "A")
p("3.7 dwell 16", rec(_stops=mid(arr="07:31", dep="07:47")), "R")
p("3.7 arr > dep", rec(_stops=mid(arr="07:34", dep="07:31")), "R")
p("3.7 arr == dep", rec(_stops=mid(arr="07:31", dep="07:31")), "A")
p("3.7 dwell 3 across hour", rec(_stops=mid(arr="07:58", dep="08:01")), "A")
p("3.7 dwell 15 across hour", rec(_stops=mid(arr="07:50", dep="08:05")), "A")
p("3.7 arr == prev dep", rec(_stops=mid(arr="07:05", dep="07:10")), "R")
p("3.7 arr = prev dep+1", rec(_stops=mid(arr="07:06", dep="07:10")), "A")
p("3.7 arr < prev dep", rec(_stops=mid(arr="07:00", dep="07:10")), "R")
p("3.7 last arr == prev dep", rec(_stops=mid(arr="07:31", dep="07:34", nxt_arr="07:34")), "R")
p("3.7 last arr < prev dep", rec(_stops=mid(arr="07:31", dep="07:34", nxt_arr="07:20")), "R")
p("3.7 2stop last arr == first dep", rec(_stops=[("LDS", None, "07:05", 4), ("EDB", "07:05", None, 7)]), "R")
for pl, e in [("0", "R"), ("12", "A"), ("13", "R"), ("true", "R"), ("1.0", "R"), ('"4"', "R"), ("-1", "R"), ("null", "R")]:
    p("3.7 platform %s" % pl, rec(_stops=mid(plat=pl)), e)

# --- 3.8 cancelled
for c, e in [("[]", "R"), ('["YRK"]', "A"), ('["YRK","DAR","NCL"]', "A"), ('["YRK","YRK"]', "R"),
             ('["LDS"]', "R"), ('["EDB"]', "R"), ('["XXX"]', "R"), ("[1]", "R"), ('"YRK"', "R"),
             ("null", "R"), ('[["YRK"]]', "R"), ('["yrk"]', "R"), ('{"YRK":1}', "R"), ('["YRK",null]', "R")]:
    p("3.8 cancelled %s" % c, rec(cancelled=c), e)
p("3.8 cancelled 2stops", rec(_stops=[("LDS", None, "07:05", 4), ("EDB", "10:12", None, 7)], cancelled='["LDS"]'), "R")

# --- 3.9 notes
p("3.9 notes 200 ascii", rec(notes=J("a" * 200)), "A")
p("3.9 notes 201 ascii", rec(notes=J("a" * 201)), "R")
p("3.9 notes 200 emoji", rec(notes=J("\U0001F600" * 200)), "A")
p("3.9 notes 101 emoji", rec(notes=J("\U0001F600" * 101)), "A")
p("3.9 notes 201 emoji", rec(notes=J("\U0001F600" * 201)), "R")
p("3.9 notes 200 e-acute", rec(notes=J("é" * 200)), "A")
p("3.9 notes 200 esc u00e9", rec(notes='"' + "\\u00e9" * 200 + '"'), "A")
p("3.9 notes 200 esc pair", rec(notes='"' + "\\ud83d\\ude00" * 200 + '"'), "A")
p("3.9 notes 200 esc newline", rec(notes='"' + "\\n" * 200 + '"'), "A")
p("3.9 notes empty", rec(notes='""'), "A")
p("3.9 notes null", rec(notes="null"), "R")
p("3.9 notes number", rec(notes="5"), "R")
p("3.9 notes list", rec(notes='["a"]'), "R")
p("3.9 notes 200 combining", rec(notes=J("é" * 100)), "A")

SKIP = {"ex2", "ex3", "1.3 byte FF", "2.1 trailing VT", "2.1 trailing U+2028", "2.1 top string", "2.1 top number",
        "2.1 single quotes", "2.1 comment", "2.1 trailing garbage", "2.2 dup notes", "2.3 reserved -Infinity",
        "3.5 cap 4.8e2", "3.5 cap -480", "3.1 extra Notes", "3.2 sid ' NR4417'", "3.2 sid 'NR\uff14417'",
        "3.3 op 'Northline'", "3.4 date '2026/03/14'", "3.4 date '2028-02-30'", "3.4 date '2025-12-31'",
        "3.7 stop array", "3.7 code 'Y1K'", "3.7 time '07:31:00'", "3.7 time '7:310'", "3.7 time '07-31'",
        "3.7 last arr < prev dep", "3.7 platform -1", "3.8 cancelled [\"yrk\"]", "3.8 cancelled \"YRK\"",
        "3.9 notes 201 emoji", "3.9 notes 101 emoji", "3.9 notes list", "3.9 notes 200 combining",
        "3.9 notes 200 esc pair", "3.9 notes 200 esc newline"}
P = [x for x in P if x[0] not in SKIP]

if __name__ == "__main__":
    print(len(P), "probes")
    if len(sys.argv) > 1 and sys.argv[1] == "go":
        for name, raw, exp in P:
            res = run_all(name, raw, exp)
            show(name, res, exp)
        print(counts())

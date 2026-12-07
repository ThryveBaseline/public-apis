"""Probe catalogue. Each probe: (pid, section, hand_label 'A'/'R', raw bytes, description)."""
import copy
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
EX1 = (HERE / "examples" / "valid-1.json").read_bytes()
EX2 = (HERE / "examples" / "valid-2.json").read_bytes()
EX3 = (HERE / "examples" / "valid-3.json").read_bytes()

BASE = json.loads(EX1)  # 5 stops LDS YRK DAR NCL EDB; capacity 480 reserved 312


def enc(d):
    return json.dumps(d, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def mk(**kw):
    d = copy.deepcopy(BASE)
    for k, v in kw.items():
        if v is DEL:
            d.pop(k, None)
        else:
            d[k] = v
    return d


class _Del:
    pass


DEL = _Del()


def stops_with(i, **kw):
    st = copy.deepcopy(BASE["stops"])
    for k, v in kw.items():
        if v is DEL:
            st[i].pop(k)
        else:
            st[i][k] = v
    return st


def two_stop(c1="LDS", c2="EDB", d1="07:05", a2="10:12"):
    return [{"code": c1, "arr": None, "dep": d1, "platform": 4},
            {"code": c2, "arr": a2, "dep": None, "platform": 7}]


def n_stops(n):
    out = []
    t = 0
    for i in range(n):
        code = chr(65 + i // 26 % 26) + chr(65 + i % 26) + "Q"
        if i == 0:
            out.append({"code": code, "arr": None, "dep": "%02d:%02d" % divmod(t, 60), "platform": 1})
        elif i == n - 1:
            t += 20
            out.append({"code": code, "arr": "%02d:%02d" % divmod(t, 60), "dep": None, "platform": 2})
        else:
            t += 20
            a = t
            t += 5
            out.append({"code": code, "arr": "%02d:%02d" % divmod(a, 60), "dep": "%02d:%02d" % divmod(t, 60), "platform": 3})
    return out


def sub(raw, old, new):
    assert raw.count(old) == 1, (old, raw.count(old))
    return raw.replace(old, new)


def notes_raw(inner_bytes):
    """base record with notes whose JSON string body is inner_bytes (raw, unescaped by us)"""
    b = enc(mk())
    return b[:-1] + b',"notes":"' + inner_bytes + b'"}'


def pad_to(raw, total, where="interior"):
    need = total - len(raw)
    assert need >= 0
    if where == "interior":
        return raw[:1] + b" " * need + raw[1:]
    return raw + b" " * need


P = []


def add(pid, sec, lab, raw, desc):
    P.append((pid, sec, lab, raw, desc))


B = enc(mk())
# ---- baselines
add("P001", "7", "A", EX1, "example valid-1")
add("P002", "7", "A", EX2, "example valid-2")
add("P003", "7", "A", EX3, "example valid-3")
add("P004", "base", "A", B, "base compact")
add("P005", "3.1", "A", enc(mk(cancelled=["YRK"], notes="x")), "all optionals present")
add("P006", "3.7", "A", enc(mk(reserved=DEL, stops=two_stop())), "2 stops, no optionals")
add("P007", "3.1", "A", enc(dict(reversed(list(mk(notes="n").items())))), "reversed member order")
add("P008", "2.1", "A", json.dumps(mk(), indent="\t").replace("\n", "\r\n").encode(), "CRLF + tab indentation")
# ---- 1 bytes/text
add("P010", "1.1", "A", pad_to(B, 32768), "exactly 32768 bytes (interior spaces)")
add("P011", "1.1", "R", pad_to(B, 32769), "32769 bytes (interior spaces)")
add("P012", "1.1", "R", pad_to(B, 32769, "trail"), "32769 bytes (trailing spaces)")
_n13 = enc(mk(notes="\U0001F686" * 200))
add("P013", "1.1", "R", pad_to(_n13, 32769), "32769 bytes, 200 astral notes (fewer chars than bytes)")
add("P014", "1.2", "R", b"\xef\xbb\xbf" + B, "UTF-8 BOM prefix")
add("P015", "1.3", "R", notes_raw(b"ab\xffcd"), "0xFF byte in notes")
add("P016", "1.3", "R", notes_raw(b"ab\xc0\xafcd"), "2-byte overlong in notes")
add("P017", "1.3", "R", notes_raw(b"ab\xed\xa0\x80cd"), "encoded surrogate U+D800 in notes")
add("P018", "1.3", "R", notes_raw(b"ab\xe2\x82"), "truncated 3-byte seq at end of notes")
add("P019", "1.3", "R", notes_raw(b"ab\xf4\x90\x80\x80cd"), "code point > U+10FFFF")
add("P020", "1.3", "A", enc(mk(notes="Café — 東京 \U0001F686")), "valid multibyte notes")
add("P021", "1.3", "R", json.dumps(mk()).encode("utf-16-le"), "UTF-16LE encoded record")
add("P024", "1.3", "R", notes_raw(b"ab\xe0\x80\xafcd"), "3-byte overlong")
add("P025", "1.3", "R", notes_raw(b"ab\xf0\x80\x80\xafcd"), "4-byte overlong")
add("P026", "1.3", "R", notes_raw(b"ab\x80cd"), "lone continuation byte")
add("P027", "1.3", "A", notes_raw(b"\xf4\x8f\xbf\xbf\xef\xbf\xbf\xed\x9f\xbf\xee\x80\x80"), "boundary valid code points U+10FFFF U+FFFF U+D7FF U+E000")
# ---- 2 JSON
add("P030", "2.1", "R", b"[" + B + b"]", "top-level array wrapping record")
add("P031", "2.1", "R", b"[]", "[]")
add("P032", "2.1", "R", b"null", "null")
add("P033", "2.1", "R", b'"text"', "string")
add("P034", "2.1", "R", b"42", "number")
add("P035", "2.1", "R", b"", "empty input")
add("P036", "2.1", "R", b" \n", "whitespace only")
add("P037", "2.1", "R", B + B, "two records concatenated")
add("P038", "2.1", "R", B + b"x", "trailing garbage")
add("P039", "2.1", "A", b" \t\r\n" + B + b"\r\n\t ", "JSON whitespace around")
add("P040", "2.1", "R", b"\x0c" + B, "leading form feed")
add("P041", "2.1", "R", B + b"\x0b", "trailing vertical tab")
add("P042", "2.1", "R", B + " ".encode(), "trailing NBSP")
add("P043", "2.1", "R", B + b"\x00", "trailing NUL")
add("P044", "2.1", "R", B[:-1] + b",}", "trailing comma in object")
add("P045", "2.1", "R", notes_raw(b"a\tb"), "raw TAB in string")
add("P046", "2.1", "R", notes_raw(b"a\nb"), "raw LF in string")
add("P047", "2.1", "A", notes_raw(b"a\\nb\\tc\\u0000d\\u001f"), "escaped control chars in notes")
add("P048", "2.1", "R", notes_raw(b"a\\x41"), "invalid escape \\x")
add("P049", "2.1", "R", sub(B, b'"operator"', b"'operator'"), "single-quoted key")
add("P050", "2.1", "R", b"/*c*/" + B, "comment")
add("P051", "2.1", "R", sub(B, b'"capacity":480', b'"capacity":0480'), "leading zero number")
add("P052", "2.1", "R", sub(B, b'"capacity":480', b'"capacity":+480'), "plus sign number")
add("P053", "2.2", "A", sub(B, b'"service_id"', b'"\\u0073ervice_id"'), "escaped key char (valid)")
add("P054", "2.2", "A", sub(sub(sub(B, b'"NORTHLINE"', b'"NORTH\\u004CINE"'), b'"LDS"', b'"L\\u0044S"'), b'"NR4417"', b'"N\\u00524417"'), "escaped value chars (valid)")
add("P055", "2.1", "A", notes_raw(b'say \\"hi\\" a\\/b \\\\ ok'), "escaped quote/solidus/backslash")
add("P057", "2.1", "R", B[:-1], "unterminated object")
add("P059", "2.1", "R", sub(B, b'"operator"', b"operator"), "unquoted key")
add("P060", "2.1", "R", sub(B, b'"arr":null', b'"arr":NULL'), "NULL literal")
add("P062", "2.1", "R", sub(B, b'"capacity":480', b'"capacity":4.8e'), "malformed number 4.8e")
add("P066", "2.4", "R", sub(B, b'"capacity":480', b'"capacity":1e400'), "capacity 1e400 (overflows float)")
add("P067", "2.4", "R", sub(B, b'"capacity":480', b'"capacity":480.0'), "capacity 480.0")
add("P068", "2.4", "R", sub(B, b'"capacity":480', b'"capacity":4.8e2'), "capacity 4.8e2")
add("P069", "2.4", "R", sub(B, b'"capacity":480', b'"capacity":480e0'), "capacity 480e0")
add("P071", "2.4", "R", sub(B, b'"capacity":480', b'"capacity":1' + b"0" * 5000), "capacity 5001-digit integer")
add("P080", "2.2", "R", B[:-1] + b',"notes":"a","notes":"b"}', "duplicate notes key")
add("P081", "2.2", "R", B[:-1] + b',"service\\u005fid":"NR4417"}', "duplicate service_id via escape")
add("P082", "2.2", "R", sub(B, b'"platform":4', b'"platform":4,"platform":4'), "duplicate key in stop")
add("P083", "2.2", "R", sub(B, b'"capacity":480', b'"capacity":480,"capacity":480'), "duplicate capacity same value")
add("P084", "2.2", "R", sub(B, b'"code":"LDS"', b'"code":"LDS","\\u0063ode":"LDS"'), "duplicate code in stop via escape")
add("P090", "2.3", "R", sub(B, b'"capacity":480', b'"capacity":NaN'), "capacity NaN")
add("P091", "2.3", "R", sub(B, b'"capacity":480', b'"capacity":Infinity'), "capacity Infinity")
add("P092", "2.3", "R", sub(B, b'"reserved":312', b'"reserved":-Infinity'), "reserved -Infinity")
add("P093", "2.3", "A", enc(mk(notes="NaN Infinity -Infinity")), "NaN words inside string")
add("P094", "2.3", "R", sub(B, b'"platform":4', b'"platform":NaN'), "platform NaN")
add("P100", "2.4", "R", enc(mk(reserved=True)), "reserved true")
add("P101", "2.4", "R", enc(mk(reserved=False)), "reserved false")
add("P102", "2.4", "R", enc(mk(stops=stops_with(0, platform=True))), "platform true")
add("P103", "2.4", "R", sub(B, b'"reserved":312', b'"reserved":312.0'), "reserved 312.0")
add("P104", "2.4", "R", sub(B, b'"platform":4', b'"platform":4.0'), "platform 4.0")
add("P105", "2.4", "R", enc(mk(capacity="480")), "capacity string")
add("P106", "2.4", "R", sub(B, b'"reserved":312', b'"reserved":3.12e2'), "reserved 3.12e2")
add("P107", "2.4", "R", sub(B, b'"platform":4', b'"platform":4e0'), "platform 4e0")
# ---- 3.1
for i, k in enumerate(["service_id", "operator", "service_date", "capacity", "stops"]):
    add("P11%d" % i, "3.1", "R", enc(mk(**{k: DEL})), "missing " + k)
add("P115", "3.1", "R", enc(mk(foo=1)), "extra member foo")
add("P116", "3.7", "R", enc(mk(stops=stops_with(1, track=1))), "extra member in stop")
add("P117", "3.1", "R", enc(mk(Notes="x")), "member Notes (case)")
add("P118", "3.1", "R", enc(mk(extra=None)), "extra member null")
# ---- 3.2
for pid, v, lab in [("P120", "nr4417", "R"), ("P121", "NR441", "R"), ("P122", "NR44170", "R"),
                    ("P123", "NR4417\n", "R"), ("P124", "NR٤٤١٧", "R"),
                    ("P125", "ÀB4417", "R"), ("P126", "Nr4417", "R"), ("P127", "AZ0909", "A"),
                    ("P128", 4417, "R"), ("P129", "ＮＲ4417", "R"), ("P130x", "NR441²", "R"),
                    ("P131x", "NR4417 ", "R"), ("P132x", "N14417", "R")]:
    add(pid, "3.2", lab, enc(mk(service_id=v)), "service_id %r" % (v,))
# ---- 3.3
for pid, v in [("P130", "metro"), ("P131", "METRO "), ("P132", "NORTHLINES"), ("P133", ["METRO"]),
               ("P134", "COAST"), ("P135", "SOUTHERN")]:
    add(pid, "3.3", "R", enc(mk(operator=v)), "operator %r" % (v,))
# ---- 3.4
dates = [("P140", "2025-01-01", "A"), ("P141", "2030-12-31", "A"), ("P142", "2024-12-31", "R"),
         ("P143", "2031-01-01", "R"), ("P144", "2028-02-29", "A"), ("P145", "2027-02-29", "R"),
         ("P146", "2026-02-29", "R"), ("P147", "2025-02-29", "R"), ("P148", "2029-02-29", "R"),
         ("P149", "2030-02-29", "R"), ("P150", "2026-04-31", "R"), ("P151", "2026-06-31", "R"),
         ("P152", "2026-09-31", "R"), ("P153", "2026-11-31", "R"), ("P154", "2026-12-31", "A"),
         ("P155", "2026-01-31", "A"), ("P156", "2026-03-31", "A"), ("P157", "2026-05-31", "A"),
         ("P158", "2026-07-31", "A"), ("P159", "2026-08-31", "A"), ("P15a", "2026-10-31", "A"),
         ("P15b", "2026-11-30", "A"), ("P15c", "2027-02-28", "A"),
         ("P160", "2026-13-01", "R"), ("P161", "2026-00-10", "R"), ("P162", "2026-01-00", "R"),
         ("P163", "2026-01-32", "R"), ("P164", "2026-3-14", "R"), ("P165", "20260314", "R"),
         ("P166", "2026/03/14", "R"), ("P167", "2026-03-14T00:00", "R"), ("P168", "2026-W11-6", "R"),
         ("P169", "2026-03-14\n", "R"), ("P170", "２０２６-03-14", "R"),
         ("P171", " 2026-03-14", "R"), ("P172", 20260314, "R"), ("P174", "2028-02-30", "R")]
for pid, v, lab in dates:
    add(pid, "3.4", lab, enc(mk(service_date=v)), "service_date %r" % (v,))
# ---- 3.5 / 3.6
add("P180", "3.5", "R", enc(mk(capacity=49, reserved=DEL)), "capacity 49")
add("P181", "3.5", "A", enc(mk(capacity=50, reserved=50)), "capacity 50 reserved 50")
add("P182", "3.5", "A", enc(mk(capacity=1200)), "capacity 1200")
add("P183", "3.5", "R", enc(mk(capacity=1201)), "capacity 1201")
add("P185", "3.5", "R", enc(mk(capacity=None)), "capacity null")
add("P190", "3.6", "A", enc(mk(reserved=0)), "reserved 0")
add("P191", "3.6", "A", enc(mk(reserved=480)), "reserved == capacity")
add("P192", "3.6", "R", enc(mk(reserved=481)), "reserved capacity+1")
add("P193", "3.6", "R", enc(mk(reserved=-1)), "reserved -1")
add("P194", "3.6", "R", enc(mk(reserved=None)), "reserved null")
add("P195", "3.6", "R", enc(mk(reserved="5")), "reserved string")
add("P196", "3.6", "A", enc(mk(capacity=1200, reserved=1200)), "capacity 1200 reserved 1200")
add("P197", "3.6", "R", enc(mk(capacity=50, reserved=51)), "capacity 50 reserved 51")
add("P198", "3.6", "R", enc(mk(capacity="480", reserved=10)), "capacity string + reserved")
# ---- 3.7 stops
add("P200", "3.7", "R", enc(mk(stops=BASE["stops"][:1])), "1 stop")
add("P201", "3.7", "R", enc(mk(stops=[])), "0 stops")
add("P202", "3.7", "A", enc(mk(stops=n_stops(24))), "24 stops")
add("P203", "3.7", "R", enc(mk(stops=n_stops(25))), "25 stops")
add("P204", "3.7", "R", enc(mk(stops={})), "stops object")
add("P205", "3.7", "R", enc(mk(stops=["LDS", "EDB"])), "stops strings")
add("P206", "3.7", "R", enc(mk(stops=[None, None])), "stops nulls")
add("P207", "3.7", "R", enc(mk(stops=None)), "stops null")
add("P208", "3.7", "R", enc(mk(stops=stops_with(2, code=DEL))), "stop missing code")
add("P209", "3.7", "R", enc(mk(stops=stops_with(0, arr=DEL))), "first stop missing arr key")
add("P210", "3.7", "R", enc(mk(stops=stops_with(4, dep=DEL))), "last stop missing dep key")
add("P211", "3.7", "R", enc(mk(stops=stops_with(2, platform=DEL))), "stop missing platform")
for pid, v in [("P213", "lds"), ("P214", "LD"), ("P215", "LDSX"), ("P216", "LD1"), ("P217", "ÄBC"),
               ("P218", "LDS\n"), ("P221", 123), ("P222", ["LDS"])]:
    add(pid, "3.7", "R", enc(mk(stops=stops_with(0, code=v))), "first code %r" % (v,))
add("P219", "3.7", "R", enc(mk(stops=stops_with(4, code="LDS"))), "dup code first/last")
add("P220", "3.7", "R", enc(mk(stops=stops_with(2, code="YRK"))), "dup code adjacent")
add("P223", "3.7", "A", enc(mk(stops=two_stop("AAA", "ZZZ"))), "codes AAA ZZZ")
add("P230", "3.7", "R", enc(mk(stops=two_stop(d1="24:00", a2="10:00"))), "dep 24:00")
add("P231", "3.7", "A", enc(mk(stops=two_stop(d1="00:00", a2="00:01"))), "dep 00:00 arr 00:01")
add("P232", "3.7", "A", enc(mk(stops=two_stop(d1="23:58", a2="23:59"))), "dep 23:58 arr 23:59")
for pid, v in [("P233", "7:05"), ("P234", "07:5"), ("P235", "07:60"), ("P236", "0705"), ("P237", "07:05:00"),
               ("P238", "07.05"), ("P239", "07:05\n"), ("P240", "٠٧:٠٥"), ("P241", 705),
               ("P242", "")]:
    add(pid, "3.7", "R", enc(mk(stops=stops_with(0, dep=v))), "first dep %r" % (v,))
add("P250", "3.7", "R", enc(mk(stops=stops_with(1, platform=0))), "platform 0")
add("P251", "3.7", "A", enc(mk(stops=stops_with(1, platform=1) and [dict(s, platform=p) for s, p in zip(BASE["stops"], [1, 12, 1, 12, 1])])), "platforms 1 and 12")
add("P253", "3.7", "R", enc(mk(stops=stops_with(1, platform=13))), "platform 13")
add("P254", "3.7", "R", enc(mk(stops=stops_with(1, platform="4"))), "platform string")
add("P255", "3.7", "R", enc(mk(stops=stops_with(1, platform=None))), "platform null")
add("P260", "3.7", "R", enc(mk(stops=stops_with(0, arr="07:00"))), "first stop arr time")
add("P261", "3.7", "R", enc(mk(stops=stops_with(0, dep=None))), "first stop dep null")
add("P262", "3.7", "R", enc(mk(stops=stops_with(4, dep="10:20"))), "last stop dep time")
add("P263", "3.7", "R", enc(mk(stops=stops_with(4, arr=None))), "last stop arr null")
add("P264", "3.7", "R", enc(mk(stops=stops_with(2, arr=None))), "middle arr null")
add("P265", "3.7", "R", enc(mk(stops=stops_with(2, dep=None))), "middle dep null")
# dwell (stop 2 DAR between YRK dep 07:34 and NCL arr 08:36)
for pid, a, d, lab in [("P270", "08:04", "08:02", "R"), ("P271", "08:02", "08:02", "A"), ("P272", "08:02", "08:17", "A"),
                       ("P273", "08:02", "08:18", "R"), ("P274", "07:55", "08:10", "A"), ("P275", "07:55", "08:11", "R"),
                       ("P276", "07:40", "08:25", "R"), ("P277", "07:05", "08:05", "R")]:
    add(pid, "3.7", lab, enc(mk(stops=stops_with(2, arr=a, dep=d))), "DAR arr %s dep %s" % (a, d))
add("P280", "3.7", "R", enc(mk(stops=stops_with(2, arr="07:34"))), "arr == prev dep")
add("P281", "3.7", "A", enc(mk(stops=stops_with(2, arr="07:35", dep="07:40"))), "arr == prev dep + 1")
add("P282", "3.7", "R", enc(mk(stops=stops_with(2, arr="07:33", dep="07:40"))), "arr between prev arr and prev dep")
add("P283", "3.7", "R", enc(mk(stops=stops_with(4, arr="08:40"))), "last arr == prev dep")
add("P284", "3.7", "R", enc(mk(stops=two_stop(d1="10:00", a2="09:00"))), "2 stops, arr before dep")
add("P285", "3.7", "R", enc(mk(stops=two_stop(d1="23:50", a2="00:10"))), "wrap past midnight")
add("P286", "3.7", "A", enc(mk(stops=two_stop(d1="09:59", a2="10:00"))), "cross-hour order")
add("P288", "3.7", "R", enc(mk(stops=stops_with(1, arr="07:00", dep="07:02"))), "2nd stop arr before 1st dep")
# ---- 3.8
for pid, v, lab in [("P290", ["YRK"], "A"), ("P291", [], "R"), ("P292", ["LDS"], "R"), ("P293", ["EDB"], "R"),
                    ("P294", ["YRK", "YRK"], "R"), ("P295", ["XXX"], "R"), ("P296", ["YRK", "DAR", "NCL"], "A"),
                    ("P297", "YRK", "R"), ("P298", {"YRK": True}, "R"), ("P299", [["YRK"]], "R"), ("P300", [1], "R"),
                    ("P301", None, "R"), ("P302", ["yrk"], "R"), ("P305", ["NCL"], "A")]:
    add(pid, "3.8", lab, enc(mk(cancelled=v)), "cancelled %r" % (v,))
add("P304", "3.8", "R", enc(mk(stops={"a": 1}, cancelled=["YRK"])), "stops object + cancelled")
# ---- 3.9
add("P310", "3.9", "A", enc(mk(notes="a" * 200)), "notes 200")
add("P311", "3.9", "R", enc(mk(notes="a" * 201)), "notes 201")
add("P312", "3.9", "A", enc(mk(notes="")), "notes empty")
add("P313", "3.9", "A", enc(mk(notes="\U0001F686" * 200)), "notes 200 astral raw")
add("P314", "3.9", "A", notes_raw(b"\\ud83d\\ude86" * 200), "notes 200 astral via surrogate-pair escapes")
add("P315", "3.9", "A", notes_raw(b"\\u0041" * 200), "notes 200 via \\u0041 escapes")
add("P316", "3.9", "R", enc(mk(notes="a" * 199 + "é")), "notes 201 cps (combining)")
add("P317", "3.9", "R", enc(mk(notes=None)), "notes null")
add("P318", "3.9", "R", enc(mk(notes=42)), "notes number")
add("P319", "3.9", "R", enc(mk(notes=["a"])), "notes list")
add("P322", "3.9", "R", enc(mk(notes="a" * 200 + " ")), "notes 200 + trailing space")
# ---- crash candidates
add("P330", "2.1", "R", b"[" * 10000 + b"]" * 10000, "deep nesting top-level")
add("P331", "2.1", "R", B[:-1] + b',"notes":' + b"[" * 5000 + b"]" * 5000 + b"}", "deep nesting in member")
add("P333", "3.1", "R", b"{}", "empty object")
add("P334", "3.7", "R", enc(mk(stops=[[], []])), "stops of arrays")

CUT = {"P033","P036","P037","P043","P046","P049","P050","P052","P057","P059","P060","P062","P083x",
       "P101","P106","P107","P118","P129","P132x","P135","P148","P149","P156","P157","P15a","P15b","P167","P166",
       "P216","P300","P302","P297","P319","P331",
       "P002","P007","P026","P025","P032","P048","P051","P044","P055","P117","P126","P147","P155","P174","P196","P236","P242"}
SWEEP = [p for p in P if p[0] not in CUT]

# ---- wave 2
W2 = []
def add2(pid, sec, lab, raw, desc):
    W2.append((pid, sec, lab, raw, desc)); P.append((pid, sec, lab, raw, desc))
add2("Q01", "3.7", "R", enc(mk(stops=stops_with(2, arr="07:34", dep="07:40"))), "middle arr == prev dep (dwell ok)")
add2("Q02", "3.7", "R", enc(mk(stops=stops_with(1, dep="07:47"))), "YRK dwell 16 (index 1)")
add2("Q03", "3.7", "R", enc(mk(stops=stops_with(3, dep="08:52"))), "NCL dwell 16 (index n-2)")
add2("Q05", "3.7", "R", enc(mk(stops=stops_with(4, code="edb"))), "last code lowercase")
add2("Q06", "3.7", "R", enc(mk(stops=stops_with(4, platform=13))), "last platform 13")
add2("Q07", "3.7", "R", enc(mk(stops=stops_with(0, platform=0))), "first platform 0")
add2("Q08", "3.7", "R", enc(mk(stops=stops_with(4, arr="24:00"))), "last arr 24:00")
add2("Q09", "3.7", "R", enc(mk(stops=stops_with(1, arr="7:31"))), "middle arr 7:31")
add2("Q10", "3.7", "R", enc(mk(stops=stops_with(4, arr="10:60"))), "last arr 10:60")
add2("Q11", "3.2", "R", enc(mk(service_id="NR44A7")), "service_id NR44A7")
add2("Q12", "3.2", "R", enc(mk(service_id="N14417")), "service_id N14417")
add2("Q13", "3.7", "R", enc(mk(stops=stops_with(1, code="Y1K"))), "middle code Y1K")
add2("Q14", "3.4", "R", enc(mk(service_date="2025-02-29")), "2025-02-29")
add2("Q17", "3.4", "R", enc(mk(service_date="2026-02-30")), "2026-02-30")
add2("Q18", "3.9/6", "R", notes_raw(b"a" * 201 + b"\\ud800"), "notes 201 a + lone surrogate escape (invalid under any reading)")
add2("Q19", "6", "R", notes_raw(b"\\ud800"), "notes lone surrogate only (OUT OF SCOPE diag)")
add2("Q21", "3.8", "R", enc(mk(stops=two_stop(), cancelled=["LDS"])), "2 stops + cancelled first")
add2("Q23", "3.1", "R", enc(mk(**{"": 1})), "extra member with empty name")
add2("Q24", "3.9", "R", enc(mk(notes={})), "notes object")
add2("Q26", "3.7", "R", enc(mk(stops=stops_with(4, arr=1012))), "last arr number")
add2("Q27", "3.6", "A", enc(mk(capacity=1200, reserved=1200)), "capacity 1200 reserved 1200")
add2("Q28", "2.1", "A", notes_raw(b'say \\"hi\\" a\\/b \\\\ ok'), "escaped quote/solidus/backslash")
add2("Q29", "3.1", "A", enc(dict(reversed(list(mk(notes="n", stops=[dict(reversed(list(s.items()))) for s in BASE["stops"]]).items())))), "reversed member order incl stops")
add2("Q30", "2.2", "A", enc(mk(notes='see "capacity": 9, "notes": {[}] NaN')), "JSON-like text inside notes")
add2("Q31", "2.1", "A", enc(mk(notes="a b c\u0085d")), "raw U+2028 U+2029 U+0085 in notes")
_s = n_stops(24)
for s in _s:
    for f in ("arr", "dep"):
        if s[f]:
            h, m = map(int, s[f].split(":")); s[f] = "%02d:%02d" % divmod(h * 60 + m + 60, 60)
add2("Q25", "3.7", "A", enc(mk(stops=_s)), "24 stops starting 01:00")

# ---- wave 3
W3 = []
def add3(pid, sec, lab, raw, desc):
    W3.append((pid, sec, lab, raw, desc)); P.append((pid, sec, lab, raw, desc))
add3("R01", "3.8", "A", enc(mk(cancelled=["NCL", "YRK"])), "cancelled not in route order")
add3("R02", "2.1", "R", B + b"\x00", "trailing NUL")
add3("R03", "3.8", "R", enc(mk(cancelled=["YRK", "DAR", "YRK"])), "cancelled non-adjacent dup")
add3("R04", "3.8", "R", enc(mk(cancelled=["yrk"])), "cancelled lowercase code")
add3("R05", "3.7", "A", enc(mk(stops=[BASE["stops"][0], BASE["stops"][2], BASE["stops"][4]])), "3 stops")
add3("R08", "3.9", "A", enc(mk(notes="100% %s %d {0} {} %(x)s")), "format-like chars in notes")
add3("R11", "2.4", "A", sub(B, b'"reserved":312', b'"reserved":-0'), "reserved -0 (integer zero)")
_s24 = _s
add3("R17", "3.8", "A", enc(mk(stops=_s24, cancelled=[s["code"] for s in _s24[1:-1]][::-1])), "24 stops, 22 cancelled reversed")
add3("R19", "6", "R", B[:-1] + b',"\\ud800":1}', "extra member named by lone surrogate (invalid any reading)")

# ---- V02 follow-up
add3x = lambda *a: P.append(a)
_mid = [s["code"] for s in _s[1:-1]]
add3x("S01", "3.8", "A", enc(mk(stops=_s, cancelled=[_mid[-1]])), "24 stops, cancel last middle (index 22)")
add3x("S02", "3.8", "A", enc(mk(stops=_s, cancelled=[_mid[0]])), "24 stops, cancel first middle (index 1)")
_s6 = n_stops(6); _s6[0]["dep"] = "00:05"
add3x("S03", "3.8", "A", enc(mk(stops=_s6, cancelled=[_s6[-2]["code"]])), "6 stops, cancel last middle (index 4)")
_s12 = n_stops(12); _s12[0]["dep"] = "00:05"
add3x("S04", "3.8", "A", enc(mk(stops=_s12, cancelled=[_s12[-2]["code"]])), "12 stops, cancel last middle (index 10)")

# ---- wave 4: violations at a late index (20) of a valid 24-stop record (_s, starts 01:00)
W4 = []
def _late(**kw):
    st = copy.deepcopy(_s)
    st[20].update(kw)
    return st
def add4(pid, sec, lab, raw, desc):
    W4.append((pid, sec, lab, raw, desc)); P.append((pid, sec, lab, raw, desc))
_a20 = _s[20]["arr"]; _h, _m = map(int, _a20.split(":"))
_hm = lambda t: "%02d:%02d" % divmod(t, 60)
add4("L1", "3.7", "R", enc(mk(stops=_late(dep=_hm(_h * 60 + _m + 16)))), "24 stops: dwell 16 at index 20")
add4("L2", "3.7", "R", enc(mk(stops=_late(arr=_s[19]["dep"], dep="09:00"))), "24 stops: arr == prev dep at index 20")
add4("L3", "3.7", "R", enc(mk(stops=_late(code=_s[1]["code"]))), "24 stops: index 20 code duplicates index 1")
add4("L4", "3.7", "R", enc(mk(stops=_late(platform=13))), "24 stops: platform 13 at index 20")
add4("L5", "3.7", "R", enc(mk(stops=_late(code=_s[20]["code"].lower()))), "24 stops: lowercase code at index 20")
add4("L6", "3.7", "R", enc(mk(stops=_late(arr=_a20.lstrip("0") if _a20[0] == "0" else _a20[:2] + ":" + _a20[4:]))), "24 stops: malformed arr at index 20")
add3x("S05", "3.7", "R", enc(mk(stops=_late(arr="08:54", dep="09:00"))), "24 stops: index 20 arr 1 min before prev dep")
_s12b = copy.deepcopy(_s12); _s12b[6]["arr"] = _s12b[5]["dep"]
add3x("S06", "3.7", "R", enc(mk(stops=_s12b)), "12 stops: arr == prev dep at index 6")

# ---- wave 5
W5 = []
def add5(pid, sec, lab, raw, desc):
    W5.append((pid, sec, lab, raw, desc)); P.append((pid, sec, lab, raw, desc))
def maximal():
    st = []; t = 1
    for i in range(24):
        code = "Z" + chr(65 + i) + "Y"
        if i == 0:
            st.append({"code": code, "arr": None, "dep": _hm(t), "platform": 12})
        elif i == 23:
            t += 1; st.append({"code": code, "arr": _hm(t), "dep": None, "platform": 1})
        else:
            t += 1; a = t; t += 15
            st.append({"code": code, "arr": _hm(a), "dep": _hm(t), "platform": 12 if i % 2 else 1})
    return {"service_id": "ZZ9999", "operator": "COASTAL", "service_date": "2028-02-29", "capacity": 1200,
            "reserved": 1200, "stops": st, "cancelled": [s["code"] for s in st[1:-1]],
            "notes": "\U0001F686" * 200}
_M = maximal()
add5("M1", "all", "A", json.dumps(_M, ensure_ascii=False, indent=1).encode(), "maximal valid record: 24 stops, all boundaries at max")
add5("L7", "3.7", "R", enc(mk(stops=_late(arr=None))), "24 stops: middle arr null at index 20")
add5("L8", "3.8", "R", enc(mk(stops=_s, cancelled=[_s[-1]["code"]])), "24 stops: cancelled names last stop")
_sx = copy.deepcopy(_s); _sx[20]["note"] = "x"
add5("L9", "3.7", "R", enc(mk(stops=_sx)), "24 stops: extra member in stop index 20")

# ---- wave 6
add3x("D1", "2.1", "R", B[:-1] + b',"notes":' + b"[" * 3000 + b"]" * 3000 + b"}", "notes = 3000-deep nested arrays (parses; breaks recursive walkers)")
for _pid, _d in [("E1", "2026-10-31"), ("E2", "2026-05-31"), ("E3", "2026-09-30"), ("E4", "2026-04-30")]:
    add3x(_pid, "3.4", "A", enc(mk(service_date=_d)), "service_date %s" % _d)
_s12c = copy.deepcopy(_s12); _s12c[10]["arr"] = _hm(int(_s12c[9]["dep"][:2]) * 60 + int(_s12c[9]["dep"][3:]) - 1); _s12c[10]["dep"] = _s12c[10]["arr"]
add3x("S07", "3.7", "R", enc(mk(stops=_s12c)), "12 stops: index 10 arr 1 min before prev dep")
add3x("C0", "3.5", "R", enc(mk(capacity=0, reserved=0)), "capacity 0 reserved 0")

# ---- wave 7: rail-intuition probes
add3x("N2", "3.7", "R", enc(mk(stops=stops_with(2, arr=None, dep=None), cancelled=["DAR"])), "cancelled middle stop DAR with both times null")
add3x("N1", "3.7", "R", enc(mk(stops=stops_with(2, arr=None, dep=None))), "middle stop DAR with both times null (not cancelled)")
add3x("N3", "3.7", "R", enc(mk(stops=stops_with(2, arr="07:50", dep="08:20"), cancelled=["DAR"])), "cancelled middle stop DAR with dwell 30")

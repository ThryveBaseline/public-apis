"""Follow-ups: optional members present/absent, missing stop keys, more dates,
layout variation, lone surrogate in an otherwise-invalid record."""
import json
from harness import base, enc, mk, DEL, Raw, stop, chain

P = []


def add(name, obj_or_bytes):
    raw = obj_or_bytes if isinstance(obj_or_bytes, bytes) else enc(obj_or_bytes)
    P.append((name, raw))


def drop_key(i, key, **top):
    b = mk(**top)
    del b["stops"][i][key]
    return b


B = enc(base())
add("f_notes201_alone", mk(notes="n" * 201, reserved=DEL, cancelled=DEL))
add("f_res481_alone", mk(reserved=481, cancelled=DEL, notes=DEL))
add("f_canc_first_alone", mk(cancelled=["LDS"], reserved=DEL, notes=DEL))
add("f_stop_missing_arr", drop_key(2, "arr"))
add("f_stop_missing_code0", drop_key(0, "code", cancelled=DEL))
add("f_date_2026_0229", mk(service_date="2026-02-29"))
add("f_date_2028_0230", mk(service_date="2028-02-30"))
add("f_date_2026_0131", mk(service_date="2026-01-31"))
# reordered members (top level and inside stops)
b = base()
re_stops = [{"platform": s["platform"], "dep": s["dep"], "arr": s["arr"], "code": s["code"]} for s in b["stops"]]
add("f_reordered", {"notes": b["notes"], "cancelled": b["cancelled"], "stops": re_stops,
                    "reserved": b["reserved"], "capacity": b["capacity"],
                    "service_date": b["service_date"], "operator": b["operator"],
                    "service_id": b["service_id"]})
add("f_2stops_extremes", mk(stops=[stop("AAA", None, "06:00", 12), stop("ZZZ", "06:01", None, 1)],
                            capacity=1200, reserved=1200, service_date="2030-12-31",
                            cancelled=DEL, notes=DEL, operator="METRO", service_id="ZZ9999"))
# JSON whitespace between every token
t = json.dumps(base(), ensure_ascii=False, separators=("\t,\r\n ", " \t:\r\n"))
add("f_ws_everywhere", ("\r\n" + t + "\t").encode())
# escapes inside values that must decode to valid codes / times
add("f_escaped_values", B.replace(b'"cancelled": ["YRK"]', b'"cancelled": ["\\u0059RK"]')
    .replace(b'"arr": "07:31"', b'"arr": "\\u0030\\u0037:31"'))
# lone surrogate in a record that is invalid under any reading (notes too long)
add("f_lone_surrogate_201", B.replace(b'"Bikes in coach C."', b'"\\ud800' + b"x" * 200 + b'"'))
add("f_stops_member_escaped", B.replace(b'"stops"', b'"\\u0073tops"'))

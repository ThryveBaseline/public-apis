"""Layers 2 and 3: positions, sizes, pairs, and odd types."""
from harness import base, enc, mk, DEL, Raw, stop, chain, gen_codes

P = []


def add(name, obj_or_bytes):
    raw = obj_or_bytes if isinstance(obj_or_bytes, bytes) else enc(obj_or_bytes)
    P.append((name, raw))


def c24(**kw):
    return chain(24, **kw)


def mod(stops, i, **kv):
    stops[i].update(kv)
    return stops


C = gen_codes(24)
B = enc(base())

# ---- positions in a 24-stop list
s = c24(); s[23]["code"] = s[0]["code"]
add("p_dup_0_23", mk(stops=s, cancelled=DEL))
s = c24(); s[17]["code"] = s[5]["code"]
add("p_dup_5_17", mk(stops=s, cancelled=DEL))
s = c24(); s[23]["code"] = s[22]["code"]
add("p_dup_22_23", mk(stops=s, cancelled=DEL))
s = chain(3); s[2]["code"] = s[0]["code"]
add("p_dup_0_2_of3", mk(stops=s, cancelled=DEL))
s = chain(2); s[1]["code"] = s[0]["code"]
add("p_dup_2stops", mk(stops=s, cancelled=DEL))
add("p_plat13_last", mk(stops=mod(c24(), 23, platform=13), cancelled=DEL))
add("p_plat13_mid12", mk(stops=mod(c24(), 12, platform=13), cancelled=DEL))
add("p_plattrue_last", mk(stops=mod(c24(), 23, platform=True), cancelled=DEL))
add("p_code_lower_last", mk(stops=mod(c24(), 23, code="sax"), cancelled=DEL))
add("p_code_lower_12", mk(stops=mod(c24(), 12, code="sam"), cancelled=DEL))
s = chain(24, gap=30, dwell=2); a = s[22]["arr"]; am = int(a[:2]) * 60 + int(a[3:])
add("p_dwell16_22", mk(stops=mod(s, 22, dep="%02d:%02d" % ((am + 16) // 60, (am + 16) % 60)), cancelled=DEL))
s = chain(24, gap=30, dwell=2); a = s[1]["arr"]; am = int(a[:2]) * 60 + int(a[3:])
add("p_dwell16_1", mk(stops=mod(s, 1, dep="%02d:%02d" % ((am + 16) // 60, (am + 16) % 60)), cancelled=DEL))
s = c24()
add("p_order_last_eq", mk(stops=mod(s, 23, arr=s[22]["dep"]), cancelled=DEL))
s = c24()
add("p_order_mid12", mk(stops=mod(s, 12, arr=s[11]["dep"]), cancelled=DEL))
s = c24()
s = c24(); s[23]["extra"] = 1
add("p_extra_member_last", mk(stops=s, cancelled=DEL))
s = c24(); del s[23]["platform"]
add("p_mid_arr_null_22", mk(stops=mod(c24(), 22, arr=None), cancelled=DEL))
add("p_timefmt_last", mk(stops=mod(c24(), 23, arr="9:30"), cancelled=DEL))
add("p_stops_3_canc", mk(stops=chain(3), cancelled=[C[1]]))
add("p_stops_2_canc_last", mk(stops=chain(2), cancelled=[C[1]]))
# ---- cancelled positions
add("p_canc_all22", mk(stops=c24(), cancelled=C[1:23]))
add("p_canc_dup_end", mk(cancelled=["YRK", "DAR", "NCL", "YRK"]))
add("p_canc_bad_end", mk(cancelled=["YRK", "DAR", "EDB"]))
add("p_canc_last24", mk(stops=c24(), cancelled=[C[23]]))
add("p_canc_dup_nonadj_24", mk(stops=c24(), cancelled=C[1:23] + [C[1]]))
add("p_canc_last_in_long", mk(stops=c24(), cancelled=C[1:23] + [C[23]]))
# ---- pairs: capacity / reserved
add("x_cap1200_res1200", mk(capacity=1200, reserved=1200))
add("x_cap50_res50", mk(capacity=50, reserved=50))
add("x_cap50_res51", mk(capacity=50, reserved=51))
add("x_cap1200_res1201", mk(capacity=1200, reserved=1201))
add("x_cap1200_nores", mk(capacity=1200, reserved=DEL))
add("x_cap50_nores_nocanc", mk(capacity=50, reserved=DEL, cancelled=DEL))
# ---- pairs: times at extremes
add("x_2stops_0000_2359", mk(stops=[stop("AAA", None, "00:00", 1), stop("ZZZ", "23:59", None, 12)], cancelled=DEL))
add("x_2stops_order_eq", mk(stops=[stop("AAA", None, "10:00", 1), stop("ZZZ", "10:00", None, 12)], cancelled=DEL))
add("x_2stops_order_back", mk(stops=[stop("AAA", None, "10:00", 1), stop("ZZZ", "09:59", None, 12)], cancelled=DEL))
add("x_24_max_dwell", mk(stops=chain(24, start=0, gap=1, dwell=15), cancelled=DEL))
s = chain(24, start=1439 - 23 * 1 - 22 * 15, gap=1, dwell=15)
add("x_24_end_2359", mk(stops=s, cancelled=DEL, capacity=1200, reserved=1200, service_date="2028-02-29", notes="\U0001F600" * 200))
# ---- falsy / odd types in time fields
add("t_first_arr_empty", {**base(), "stops": mod(base()["stops"], 0, arr="")})
add("t_first_arr_false", {**base(), "stops": mod(base()["stops"], 0, arr=False)})
add("t_last_dep_zero", {**base(), "stops": mod(base()["stops"], 4, dep=0)})
add("t_space_hour", {**base(), "stops": mod(base()["stops"], 4, arr=" 9:12")})
add("t_letters", {**base(), "stops": mod(base()["stops"], 4, arr="ab:cd")})
add("t_superscript", {**base(), "stops": mod(base()["stops"], 4, arr="1²:12")})
# ---- odd types elsewhere (crash hunting)
add("o_top_null", b"null")
add("o_stops_string2", mk(stops="ab", cancelled=DEL))
add("o_stop_null", mk(stops=base()["stops"][:2] + [None] + base()["stops"][3:], cancelled=DEL))
add("o_code_list", {**base(), "stops": mod(base()["stops"], 2, code=["DAR"])})
add("o_canc_dict_entry", mk(cancelled=[{"a": 1}]))
add("o_op_dict", mk(operator={"a": 1}))
add("o_date_space_day", mk(service_date="2026-03- 4"))
add("o_date_letters", mk(service_date="2026-03-1a"))
add("o_date_superscript", mk(service_date="202²-03-14"))
add("o_sid_superscript", mk(service_id="NR44²7"))
# ---- dates
add("d_jun31", mk(service_date="2026-06-31"))
add("d_nov31", mk(service_date="2026-11-31"))
add("d_2027_0229", mk(service_date="2027-02-29"))
add("d_2024_0229", mk(service_date="2024-02-29"))
# ---- bytes / chars
pad = 32769 - len(enc(mk(notes="é" * 200)))
add("b_32769_multibyte", enc(mk(notes="é" * 200)) + b" " * pad)
add("b_raw_del_c1", mk(notes="a\x7fb\x85c"))
add("b_nonchars", mk(notes="￾￿\U0010FFFF"))
add("b_raw_nul", B.replace(b"Bikes", b"Bi\x00kes"))
add("j_dup_stop_escaped", B.replace(b'"arr": "07:31"', b'"arr": "07:31", "\\u0061rr": "07:31"'))
add("j_cap_neg_zero", mk(capacity=Raw("-0"), reserved=DEL))
add("j_res_big", mk(reserved=Raw("1" + "0" * 25)))
add("j_plat_exp", {**base(), "stops": mod(base()["stops"], 1, platform=Raw("1e1"))})
add("n_200_cjk", mk(notes="中" * 200))
add("n_201_astral", mk(notes="\U0001F600" * 201))

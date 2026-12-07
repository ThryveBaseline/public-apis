"""Phase 2: positions/sizes (layer 2) and pairs (layer 3)."""
from harness import *  # noqa


def S(n, **kw):
    r = with_(base(), stops=nstops(n, travel=20))
    return with_(r, **kw) if kw else r


def P():
    L = []

    def add(n, r, tag):
        L.append((n, r if isinstance(r, bytes) else enc(r), tag))

    B = base()
    F = full()
    s24 = S(24)
    c24 = [s["code"] for s in s24["stops"]]

    # ---------------- layer 2: positions in 24-stop list
    add("p24_code_lower_last", setstop(s24, 23, code=c24[23].lower()), "inv")
    add("p24_code_lower_12", setstop(s24, 12, code=c24[12].lower()), "inv")
    add("p24_dup_0_23", setstop(s24, 23, code=c24[0]), "inv")
    add("p24_dup_22_23", setstop(s24, 23, code=c24[22]), "inv")
    add("p24_dup_11_12", setstop(s24, 12, code=c24[11]), "inv")
    add("p24_dup_0_1", setstop(s24, 1, code=c24[0]), "inv")
    add("p24_dup_5_17", setstop(s24, 17, code=c24[5]), "inv")
    add("p24_plat13_last", setstop(s24, 23, platform=13), "inv")
    add("p24_plat0_first", setstop(s24, 0, platform=0), "inv")
    add("p24_plat13_20", setstop(s24, 20, platform=13), "inv")
    last_arr = s24["stops"][23]["arr"]
    add("p24_lastarr_24h", setstop(s24, 23, arr="24:00"), "inv")
    add("p24_lastarr_dot", setstop(s24, 23, arr=last_arr.replace(":", ".")), "inv")
    a22 = s24["stops"][22]["arr"]
    h, m = map(int, a22.split(":"))
    add("p24_dwell16_22", setstop(s24, 22, dep=hhmm(h * 60 + m + 16)), "inv")  # next arr is +10 from old dep(+2)
    a1 = s24["stops"][1]["arr"]
    h1, m1 = map(int, a1.split(":"))
    add("p24_dwell16_1", setstop(s24, 1, dep=hhmm(h1 * 60 + m1 + 16)), "inv")
    add("p24_order_eq_22_23", setstop(s24, 23, arr=s24["stops"][22]["dep"]), "inv")
    add("p24_order_eq_0_1", setstop(s24, 0, dep=s24["stops"][1]["arr"]), "inv")
    _d15 = s24["stops"][15]["dep"]
    _h, _m = map(int, _d15.split(":"))
    add("p24_order_eq_15_16", setstop(s24, 16, arr=_d15, dep=hhmm(_h * 60 + _m + 2)), "inv")
    add("p24_extra_last", setstop(s24, 23, track="A"), "inv")
    add("p24_noplat_last", setstop(s24, 23, platform=DEL), "inv")
    add("p24_midarrnull_22", setstop(s24, 22, arr=None), "inv")
    add("p24_lastdep_time", setstop(s24, 23, dep="23:00"), "inv")
    add("p24_first_arr_time", setstop(s24, 0, arr="05:00"), "inv")

    # ---------------- 2-stop and 3-stop lists
    s2 = S(2)
    add("p2_first_arr", setstop(s2, 0, arr="05:00"), "inv")
    add("p2_last_dep", setstop(s2, 1, dep="07:00"), "inv")
    add("p2_order_eq", setstop(s2, 1, arr=s2["stops"][0]["dep"]), "inv")
    add("p2_dup", setstop(s2, 1, code=s2["stops"][0]["code"]), "inv")
    add("p2_last_code_lower", setstop(s2, 1, code="abl"), "inv")
    add("p2_plat0_last", setstop(s2, 1, platform=0), "inv")
    add("p2_plat13_first", setstop(s2, 0, platform=13), "inv")
    add("p2_cancel_first", with_(s2, cancelled=[s2["stops"][0]["code"]]), "inv")
    add("p2_cancel_last", with_(s2, cancelled=[s2["stops"][1]["code"]]), "inv")
    s3 = S(3)
    c3 = [s["code"] for s in s3["stops"]]
    add("p3_dwell16", setstop(s3, 1, dep=hhmm(6 * 60 + 20 + 16)), "inv")
    add("p3_mid_dep_null", setstop(s3, 1, dep=None), "inv")
    add("p3_cancel_last", with_(s3, cancelled=[c3[2]]), "inv")
    add("p3_cancel_first", with_(s3, cancelled=[c3[0]]), "inv")

    # ---------------- cancelled list positions
    add("q_lastbad", with_(B, cancelled=["YRK", "DAR", "EDB"]), "inv")
    add("q_midbad", with_(B, cancelled=["YRK", "LDS", "DAR"]), "inv")
    add("q_dup_nonadj", with_(B, cancelled=["YRK", "DAR", "YRK"]), "inv")
    add("q_int_last", with_(B, cancelled=["YRK", "DAR", 1]), "inv")
    add("q24_last", with_(s24, cancelled=[c24[23]]), "inv")
    add("q24_allmid_plus_first", with_(s24, cancelled=c24[1:23] + [c24[0]]), "inv")
    add("q24_allmid_plus_dup", with_(s24, cancelled=c24[1:23] + [c24[22]]), "inv")

    # ---------------- layer 3: pairs
    add("x_cap1200_res1201", with_(B, capacity=1200, reserved=1201), "inv")
    add("x_cap50_res51", with_(B, capacity=50, reserved=51), "inv")
    add("x_cap49_res49", with_(B, capacity=49, reserved=49), "inv")
    add("x_cap1201_res1", with_(B, capacity=1201, reserved=1), "inv")
    add("x_cap1200f_res1200", with_(B, capacity=Raw("1200.0"), reserved=1200), "inv")
    add("x_cap5e1_nores", with_(B, capacity=Raw("5e1"), reserved=DEL), "inv")
    add("x_res0f", with_(B, reserved=Raw("0.0")), "inv")
    add("x_res1200f_cap1200", with_(B, capacity=1200, reserved=Raw("1200.0")), "inv")
    add("x_res_eqcap_exp", with_(B, reserved=Raw("4.8E2")), "inv")
    add("x_plat12f_last", setstop(B, 4, platform=Raw("12.0")), "inv")
    add("x_plat1f_first", setstop(B, 0, platform=Raw("1.0")), "inv")
    add("x_plattrue_first", setstop(B, 0, platform=True), "inv")
    add("x_notes201_canc", with_(F, notes="a" * 201), "inv")
    add("x_notes201_min", with_(minimal(), notes="b" * 201), "inv")
    add("x_cancbad_min", with_(minimal(), cancelled=["LDS"]), "inv")
    add("x_res481_full", with_(F, reserved=481), "inv")
    add("x_dupcanc_notes", with_(F, cancelled=["YRK", "YRK"]), "inv")
    add("d_2028-02-30", with_(B, service_date="2028-02-30"), "inv")
    add("d_2025-02-29", with_(B, service_date="2025-02-29"), "inv")
    add("d_2024-02-29", with_(B, service_date="2024-02-29"), "inv")
    add("d_2030-12-32", with_(B, service_date="2030-12-32"), "inv")
    add("d_2030-13-01", with_(B, service_date="2030-13-01"), "inv")
    add("d_2025-06-31", with_(B, service_date="2025-06-31"), "inv")
    add("sid_colon", with_(B, service_id="NR441:"), "inv")
    add("sid_bracket", with_(B, service_id="N[4417"), "inv")
    add("sid_at", with_(B, service_id="@R4417"), "inv")
    add("k_bracket", setstop(B, 2, code="DA["), "inv")
    add("k_at", setstop(B, 2, code="@AR"), "inv")
    add("t_colon_digit", setstop(B, 2, dep="08:0:"), "inv")
    add("t_last_25h", setstop(B, 4, arr="25:00"), "inv")

    # ---------------- valid compounds (pairs of valid extremes)
    vx2 = with_(S(24), capacity=50, reserved=DEL, service_date="2025-01-01", service_id="AA0000", operator="COASTAL")
    for s in vx2["stops"]:
        s["platform"] = 12
    add("vx2_24_noopt", vx2, "val")
    vx3 = with_(S(3), capacity=50, reserved=50, notes="n" * 200)
    vx3["cancelled"] = [vx3["stops"][1]["code"]]
    add("vx3_3_canc_n200", vx3, "val")
    vx4 = with_(S(2), capacity=1200, reserved=1200, notes="\U0001F600" * 200, service_date="2030-12-31",
                service_id="AA0000")
    add("vx4_2_emoji", vx4, "val")
    vx5 = with_(s24, cancelled=[c24[22], c24[1], c24[12]], reserved=1, notes="")
    add("vx5_24_canc_edges", vx5, "val")
    vx6 = with_(B, cancelled=["NCL", "YRK", "DAR"], notes="é" * 200, reserved=480)
    add("vx6_allmid_eacute", vx6, "val")
    vx7 = setstop(setstop(setstop(B, 0, dep="00:01"), 2, arr="07:55", dep="08:10"), 4, arr="23:59")
    add("vx7_times", vx7, "val")
    add("vx8_lone_surrogate", with_(B, notes=Raw('"a\\ud800b"')), "lone")

    # ---------------- crash-oriented type confusion
    add("c_code_list", setstop(B, 2, code=["DAR"]), "inv")
    add("c_date_list", with_(B, service_date=["2026-03-14"]), "inv")
    add("c_cap_list", with_(B, capacity=[480]), "inv")
    add("c_arr_obj", setstop(B, 2, arr={}), "inv")
    add("c_notes_obj", with_(B, notes={}), "inv")
    add("c_sid_list", with_(B, service_id=["NR4417"]), "inv")
    add("c_res_list", with_(B, reserved=[1]), "inv")
    add("c_stop_list", with_(B, stops=[[], []]), "inv")
    return L

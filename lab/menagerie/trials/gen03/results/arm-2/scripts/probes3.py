"""Phase 3: untested single deviations found by the coverage sweep, plus crash hunting."""
from harness import *  # noqa


def P():
    L = []

    def add(n, r, tag):
        L.append((n, r if isinstance(r, bytes) else enc(r), tag))

    B = base()
    # ---- untested single deviations (AI hunting)
    add("k_first_lower", setstop(B, 0, code="lds"), "inv")
    add("t_first_dep_nopad", setstop(B, 0, dep="7:05"), "inv")
    add("n_strip_trailing", with_(B, notes="a" * 200 + " "), "inv")
    add("q_lower", with_(B, cancelled=["yrk"]), "inv")
    add("d_09-31", with_(B, service_date="2026-09-31"), "inv")
    add("d_11-31", with_(B, service_date="2026-11-31"), "inv")
    add("k_digit", setstop(B, 2, code="DA1"), "inv")
    add("sid_N1", with_(B, service_id="N14417"), "inv")
    add("n_nfd_202", with_(B, notes="é" * 101), "inv")
    add("t_superscript", setstop(B, 2, arr="08:0²"), "inv")
    add("d_superscript", with_(B, service_date="2026-03-1²"), "inv")
    # ---- valid compound: Aug 31, tabs/CR between tokens, U+2028/2029 raw in notes
    vk = with_(B, service_date="2026-08-31", notes="line sep par\r\n")
    txt = ser(vk, 1).replace("\n ", "\r\n\t")
    add("vk_aug31_ws_ls", txt.encode(), "val")
    # ---- crash hunting (type/format confusion not yet covered)
    add("cr_capnull_res", with_(B, capacity=None), "inv")
    add("cr_canc_int", with_(B, cancelled=5), "inv")
    add("cr_canc_obj", with_(B, cancelled={}), "inv")
    add("cr_stops_str_canc", with_(B, stops="LDS", cancelled=["YRK"]), "inv")
    add("cr_stops_int", with_(B, stops=5), "inv")
    add("cr_time_letters", setstop(B, 2, arr="ab:cd"), "inv")
    add("cr_date_letters", with_(B, service_date="YYYY-MM-DD"), "inv")
    add("cr_code_empty", setstop(B, 2, code=""), "inv")
    add("cr_date_empty", with_(B, service_date=""), "inv")
    add("cr_time_empty", setstop(B, 2, arr=""), "inv")
    add("cr_code_null", setstop(B, 2, code=None), "inv")
    add("cr_plat_null", setstop(B, 2, platform=None), "inv")
    x = copy.deepcopy(B); x["stops"][2] = None
    add("cr_stop_null", x, "inv")
    add("cr_first_arr_false", setstop(B, 0, arr=False), "inv")
    add("cr_sid_empty", with_(B, service_id=""), "inv")
    add("cr_canc_missingcode", with_(setstop(B, 2, code=DEL), cancelled=["YRK"]), "inv")
    return L

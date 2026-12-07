"""Phase 5: optional-member presence combos, size x content extremes, remaining interacting pairs."""
from harness import *  # noqa
import probes1


def P():
    L = []

    def add(n, r, tag):
        L.append((n, r if isinstance(r, bytes) else enc(r), tag))

    B = base()
    M = minimal()
    A = dict(probes1.P_all())
    # interacting pairs (AI hunting)
    add("x_cap1201_nores", with_(M, capacity=1201), "inv")
    add("x_dwell15_then_eq", setstop(setstop(B, 3, dep="08:51"), 4, arr="08:51"), "inv")
    add("x_last_2359_dep", setstop(B, 4, arr="23:59", dep="23:59"), "inv")
    add("x_dwell0_then_eq", setstop(setstop(B, 2, arr="08:04", dep="08:04"), 3, arr="08:04", dep="08:10"), "inv")
    # optional presence combos (valid)
    add("vo_canc_only", with_(M, cancelled=["YRK"]), "val")
    add("vo_notes_only", with_(M, notes="x"), "val")
    add("vo_canc_notes", with_(M, cancelled=["DAR"], notes="y"), "val")
    add("vo_res_canc", with_(B, cancelled=["DAR"]), "val")
    # size x content extremes
    mx = A["v_maxi"]
    add("v_maxi_32768", mx + b" " * (32768 - len(mx)), "val")
    b0 = enc(B)
    add("v_lead_ws_32768", b"\n" * (32768 - len(b0)) + b0, "val")
    esc_keys = enc(B).replace(b'"code"', b'"c\\u006fde"').replace(b'"platform"', b'"pl\\u0061tform"')
    add("v_esc_stop_keys", esc_keys, "val")
    s2 = with_(B, capacity=1200, reserved=0,
               stops=[stop("AAA", None, "00:00", 12), stop("ZZZ", "00:01", None, 12)])
    add("v_2stop_extremes", s2, "val")
    add("v_dwell15_plus1", setstop(setstop(B, 3, dep="08:51"), 4, arr="08:52"), "val")
    s24 = with_(B, stops=nstops(24, travel=20), capacity=50, reserved=0, notes="z" * 200)
    s24["cancelled"] = [s24["stops"][22]["code"]]
    add("v_24_res0_n200", s24, "val")
    return L

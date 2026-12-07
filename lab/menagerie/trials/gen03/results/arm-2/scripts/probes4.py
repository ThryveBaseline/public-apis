"""Phase 4: valid-side coverage (RV hunting) and crash hunting for variants with budget left."""
from harness import *  # noqa
import probes1


def P():
    L = []

    def add(n, r, tag):
        L.append((n, r if isinstance(r, bytes) else enc(r), tag))

    B = base()
    A = dict(probes1.P_all())
    for d in ("2026-01-31", "2026-02-28", "2026-03-31", "2026-04-30", "2026-05-31", "2026-06-30",
              "2026-07-31", "2026-09-30", "2026-10-31", "2026-11-30"):
        add("vd_" + d, with_(B, service_date=d), "val")
    # all hours 00..23 in one record
    st = [stop("AAA", None, "00:00", 1)]
    codes = gen_codes(24, start=5)
    for i in range(1, 23):
        a = i * 60 + (i * 7) % 45
        st.append(stop(codes[i], hhmm(a), hhmm(a + i % 16), 1 + i % 12))
    st.append(stop("ZZZ", "23:59", None, 12))
    add("v_allhours", with_(B, stops=st), "val")
    s2 = with_(minimal(), stops=nstops(2))
    add("vs_len2_pure", s2, "val")
    add("vw_15_lastmid", setstop(B, 3, dep="08:51"), "val")
    add("vc_1200_nores", with_(minimal(), capacity=1200), "val")
    for n in ("vo_plus1", "vn_200_esc", "vn_100_surpair", "vr_eqcap", "vs_len24", "vw_0", "vr_0", "vr_neg0",
              "vn_empty", "vn_200", "vq_all_mid", "vt_extremes", "vd_2028-02-29"):
        add(n, A[n], "val")
    # crash hunting
    add("cr_stops_empty", with_(B, stops=[]), "inv")
    add("cr_top_null", b"null", "inv")
    add("cr_top_42", b"42", "inv")
    add("cr_top_empty_obj", b"{}", "inv")
    add("cr_ws_only", b" \n", "inv")
    add("cr_op_obj", with_(B, operator={}), "inv")
    add("cr_cap_null_nores", with_(B, capacity=None, reserved=DEL), "inv")
    add("cr_first_both_times", setstop(B, 0, arr="07:00", dep=None), "inv")
    add("cr_mid_both_null", setstop(B, 2, arr=None, dep=None), "inv")
    add("cr_last_both_null", setstop(B, 4, arr=None, dep=None), "inv")
    add("cr_all_null_times", with_(B, stops=[stop(c, None, None, 1) for c in ("AAA", "BBB", "CCC")]), "inv")
    add("cr_ninf_cap", with_(B, capacity=Raw("-Infinity")), "inv")
    add("cr_cap_1e400", with_(B, capacity=Raw("1e400")), "inv")
    add("cr_bom_big", b"\xef\xbb\xbf" + b" " * 32800 + enc(B), "inv")
    add("cr_canc_true", with_(B, cancelled=True), "inv")
    add("cr_stop_int", with_(B, stops=[1, 2]), "inv")
    return L

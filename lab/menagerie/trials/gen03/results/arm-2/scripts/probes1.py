"""Phase 1: single deviations (layer 1) plus compound valid controls."""
from harness import *  # noqa


DROP = {
    "ex_valid-2", "ex_valid-3", "b_utf8_lonecont", "b_utf8_toobig", "j_top_null", "j_trailing_x", "j_ws_nul",
    "j_dup_top_cap", "j_dup_notes", "j_ninf_res", "j_inf_cap", "j_cap_480e0", "m_case_Notes", "sid_len7",
    "sid_space", "op_Metro", "op_empty", "op_obj", "d_2026-02-30", "d_slash", "c_true", "c_null", "r_true",
    "s_len0", "s_elem_null", "k_null", "k_digit", "t_arr_fwcolon", "t_arr_secs", "p_null", "p_neg",
    "q_lower", "q_obj_el", "n_201_eacute", "n_list", "j_ws_vt_lead", "j_ws_nel", "d_datetime", "d_2026-00-10",
    "t_arr_nocolon",
}
FOLLOW = {
    "vd_2025-01-01", "vd_2030-12-31", "vd_2028-02-29", "vc_1200", "vr_0", "vr_eqcap", "vr_neg0", "vs_len2",
    "vs_len24", "vt_extremes", "vp_12", "vw_0", "vw_15", "vw_cross15", "vo_plus1", "vq_all_mid", "vn_200_emoji",
    "vn_empty", "vn_200", "vn_200_eacute", "vn_200_esc", "vn_100_surpair",
}


def P(include_follow=False):
    L0 = P_all()
    return [(n, r) for n, r in L0 if n not in DROP and (include_follow or n not in FOLLOW)]


def P_all():
    L = []
    add = lambda n, r: L.append((n, r if isinstance(r, bytes) else enc(r)))
    B = base()
    F = full()

    # --- controls
    add("v_base", B)
    add("v_full", F)
    add("v_min", minimal())
    for f in ("valid-2", "valid-3"):
        add("ex_" + f, (ARM / "examples" / (f + ".json")).read_bytes())

    # --- compound valid: maxi
    codes = gen_codes(24)
    codes[0], codes[-1] = "AAA", "ZZZ"
    st = []
    # first dep 00:00, last arr 23:59, dwell 0 and 15 (cross hour), +1 min order
    t = 0
    st.append(stop("AAA", None, "00:00", 12))
    t = 0
    for i in range(1, 23):
        a = t + 1 if i == 1 else t + 40
        dw = 15 if i % 2 else 0
        if i == 5:
            a = 7 * 60 + 55 - 0  # 07:55 -> 08:10 cross-hour dwell 15
            dw = 15
        st.append(stop(codes[i], hhmm(a), hhmm(a + dw), 1 + (i % 12)))
        t = a + dw
    st.append(stop("ZZZ", "23:59", None, 1))
    maxi = Pairs([
        ("stops", [Pairs([("platform", s["platform"]), ("dep", s["dep"]), ("code", s["code"]), ("arr", s["arr"])]) for s in st]),
        ("notes", "\U0001F600" * 200),
        ("cancelled", list(reversed(codes[1:23]))),
        ("reserved", 1200),
        ("capacity", 1200),
        ("service_date", "2028-02-29"),
        ("operator", "METRO"),
        ("service_id", "ZZ9999"),
    ])
    add("v_maxi", maxi)
    mini = Pairs([("service_id", "AA0000"), ("operator", "COASTAL"), ("service_date", "2025-01-01"),
                  ("capacity", 50), ("reserved", Raw("-0")),
                  ("stops", [stop("ABC", None, "12:00", 1), stop("XYZ", "12:01", None, 12)]),
                  ("notes", "")])
    add("v_mini_ws", b"\t\r\n " + ser(mini).encode() + b" \r\n\t")
    esc = ('{"\\u0073ervice_id":"\\u004eR4417","operator":"\\u004eORTHLINE",'
           '"service_date":"2030\\u002d12-31","capacity":480,"reserved":0,'
           '"stops":[{"code":"\\u004cDS","arr":null,"dep":"07\\u003a05","platform":4},'
           '{"code":"YRK","arr":"07:31","dep":"07:34","platform":2},'
           '{"code":"EDB","arr":"10:12","dep":null,"platform":7}],'
           '"cancelled":["\\u0059RK"],'
           '"notes":"NaN Infinity \\u0000 \\/ \\ufeff\ufeff \x7f \\" \\\\ true \\ud83d\\ude00PAD"}')
    import ref as _r
    _n = len(_r.parse(esc)[0]["notes"]) - 3
    esc = esc.replace("PAD", "\\u00e9" * (200 - _n))
    add("v_escapes", esc.encode())

    # --- bytes
    b0 = enc(B)
    add("b_size_32768", b0 + b" " * (32768 - len(b0)))
    add("b_size_32769", b0 + b" " * (32769 - len(b0)))
    mb = enc(with_(B, notes="\U0001F600" * 200))
    add("b_size_32769_mb", mb + b" " * (32769 - len(mb)))
    add("b_bom", b"\xef\xbb\xbf" + b0)
    add("b_ws_bom", b" \xef\xbb\xbf" + b0)
    raw_notes = lambda bs: enc(with_(B, notes="XNOTEX")).replace(b"XNOTEX", bs)
    add("b_utf8_overlong", raw_notes(b"a\xc0\xafb"))
    add("b_utf8_surrogate", raw_notes(b"a\xed\xa0\x80b"))
    add("b_utf8_trunc", raw_notes(b"a\xe2\x82"))
    add("b_utf8_lonecont", raw_notes(b"a\x80b"))
    add("b_utf8_ff", raw_notes(b"a\xffb"))
    add("b_utf8_toobig", raw_notes(b"a\xf4\x90\x80\x80b"))
    add("v_utf8_mb", with_(B, notes="caf\u00e9 \U0001F600 \u20ac"))

    # --- JSON
    add("j_top_array", b"[" + b0 + b"]")
    add("j_top_string", b'"NR4417"')
    add("j_top_null", b"null")
    add("j_empty", b"")
    add("j_trailing_obj", b0 + b" {}")
    add("j_trailing_x", b0 + b"x")
    add("j_ws_ff", b0 + b"\x0c")
    add("j_ws_vt_lead", b"\x0b" + b0)
    add("j_ws_nbsp", b0 + "\u00a0".encode())
    add("j_ws_nel", b0 + "\u0085".encode())
    add("j_ws_nul", b0 + b"\x00")
    items = list(B.items())
    add("j_dup_top_same", Pairs(items + [("operator", "NORTHLINE")]))
    add("j_dup_top_cap", Pairs(items[:4] + [("capacity", 500)] + items[4:]))
    add("j_dup_escaped", Pairs(items + [("service\\u005fid", "NR4417")]).__class__(items) if False else
        enc(B).replace(b'"operator"', b'"service\\u005fid": "NR4417",\n  "operator"'))
    sd = copy.deepcopy(B)
    sd["stops"][2] = Pairs(list(sd["stops"][2].items()) + [("platform", 1)])
    add("j_dup_stop", sd)
    add("j_dup_notes", Pairs(list(F.items()) + [("notes", "ok")]))
    add("j_nan_cap", with_(B, capacity=Raw("NaN")))
    add("j_nan_res", with_(B, reserved=Raw("NaN")))
    add("j_inf_res", with_(B, reserved=Raw("Infinity")))
    add("j_ninf_res", with_(B, reserved=Raw("-Infinity")))
    add("j_nan_plat", setstop(B, 2, platform=Raw("NaN")))
    add("j_inf_cap", with_(B, capacity=Raw("Infinity")))
    add("j_ctrl_tab_notes", enc(with_(B, notes="XNOTEX")).replace(b"XNOTEX", b"a\tb"))
    add("j_bigint_cap", with_(B, capacity=Raw("4" + "0" * 5000)))
    add("j_deep_notes", with_(B, notes=Raw("[" * 5000 + "]" * 5000)))
    add("j_cap_480_0", with_(B, capacity=Raw("480.0")))
    add("j_cap_4_8e2", with_(B, capacity=Raw("4.8e2")))
    add("j_cap_480e0", with_(B, capacity=Raw("480E0")))
    add("j_res_312_0", with_(B, reserved=Raw("312.0")))
    add("j_res_1e400", with_(B, reserved=Raw("1e400")))
    add("j_plat_1e400", setstop(B, 2, platform=Raw("1e400")))

    # --- members
    for k in ("service_id", "operator", "service_date", "capacity", "stops"):
        add("m_missing_" + k, with_(B, **{k: DEL}))
    add("m_extra", with_(B, extra=1))
    add("m_case_Notes", with_(B, Notes="x"))
    add("m_res_null", with_(B, reserved=None))
    add("m_notes_null", with_(B, notes=None))
    add("m_canc_null", with_(B, cancelled=None))

    # --- service_id
    for n, v in [("lower", "nr4417"), ("len5", "NR441"), ("len7", "NR44171"), ("NRA417", "NRA417"),
                 ("nl", "NR4417\n"), ("arabic", "NR\u0664\u0664\u0661\u0667"), ("fullwidth", "\uff2eR4417"),
                 ("superscr", "NR441\u00b2"), ("Agrave", "\u00c0R4417"), ("int", 4417), ("space", "NR 417"),
                 ("lead_sp", " NR441")]:
        add("sid_" + n, with_(B, service_id=v))

    # --- operator
    for n, v in [("lower", "northline"), ("Metro", "Metro"), ("trail_sp", "METRO "), ("nl", "METRO\n"),
                 ("NORTH", "NORTH"), ("empty", ""), ("list", ["METRO"]), ("null", None), ("obj", {})]:
        add("op_" + n, with_(B, operator=v))

    # --- service_date
    for n, v in [("2025-01-01", "2025-01-01"), ("2030-12-31", "2030-12-31"), ("2028-02-29", "2028-02-29")]:
        add("vd_" + n, with_(B, service_date=v))
    for n, v in [("2024-12-31", "2024-12-31"), ("2031-01-01", "2031-01-01"), ("2027-02-29", "2027-02-29"),
                 ("2030-02-29", "2030-02-29"), ("2026-04-31", "2026-04-31"), ("2026-13-01", "2026-13-01"),
                 ("2026-00-10", "2026-00-10"), ("2026-01-00", "2026-01-00"), ("2026-3-14", "2026-3-14"),
                 ("compact", "20260314"), ("isoweek", "2026-W11-6"), ("datetime", "2026-03-14T00:00"),
                 ("nl", "2026-03-14\n"), ("slash", "2026/03/14"), ("arabic", "\u0662\u0660\u0662\u0666-03-14"),
                 ("sp_day", "2026-03- 4"), ("plus_mon", "2026-+3-14"), ("int", 20260314), ("2026-02-30", "2026-02-30")]:
        add("d_" + n, with_(B, service_date=v))

    # --- capacity / reserved
    add("vc_50", with_(B, capacity=50, reserved=50))
    add("vc_1200", with_(B, capacity=1200, reserved=1200))
    add("c_49", with_(B, capacity=49, reserved=DEL))
    add("c_1201", with_(B, capacity=1201))
    add("c_str", with_(B, capacity="480"))
    add("c_null", with_(B, capacity=None))
    add("c_true", with_(B, capacity=True, reserved=DEL))
    add("vr_0", with_(B, reserved=0))
    add("vr_eqcap", with_(B, reserved=480))
    add("vr_neg0", with_(B, reserved=Raw("-0")))
    add("r_481", with_(B, reserved=481))
    add("r_neg1", with_(B, reserved=-1))
    add("r_str", with_(B, reserved="312"))
    add("r_false", with_(B, reserved=False))
    add("r_true", with_(B, reserved=True))

    # --- stops structure
    add("vs_len2", with_(B, stops=nstops(2)))
    add("vs_len24", with_(B, stops=nstops(24)))
    add("s_len25", with_(B, stops=nstops(25)))
    add("s_len1", with_(B, stops=[stop("LDS", None, "07:05", 4)]))
    add("s_len0", with_(B, stops=[]))
    add("s_obj", with_(B, stops={}))
    add("s_str", with_(B, stops="LDS"))
    x = copy.deepcopy(B); x["stops"][2] = "DAR"; add("s_elem_str", x)
    x = copy.deepcopy(B); x["stops"][2] = None; add("s_elem_null", x)
    add("s_extra_member", setstop(B, 2, track="A"))
    add("s_missing_plat", setstop(B, 2, platform=DEL))
    add("s_missing_code", setstop(B, 2, code=DEL))

    # --- code
    for n, v in [("AB", "AB"), ("ABCD", "ABCD"), ("abc", "dar"), ("Agrave", "\u00c0AR"), ("nl", "DAR\n"),
                 ("int", 123), ("null", None), ("digit", "DA1")]:
        add("k_" + n, setstop(B, 2, code=v))
    add("k_dup_first_last", setstop(B, 4, code="LDS"))
    add("k_dup_adjacent", setstop(B, 2, code="YRK"))

    # --- times (on middle stop 2: DAR 08:02-08:04, prev dep 07:34, next arr 08:36)
    for n, v in [("24h", "24:00"), ("60m", "08:60"), ("nopad", "8:02"), ("secs", "08:02:00"), ("nocolon", "0802"),
                 ("nl", "08:02\n"), ("sp_h", " 8:02"), ("plus_m", "08:+2"), ("arabic", "\u0660\u0668:02"),
                 ("int", 802), ("fwcolon", "08\uff1a02")]:
        add("t_arr_" + n, setstop(B, 2, arr=v))
    st = nstops(3)
    st[0]["dep"] = "00:00"; st[1]["arr"] = "00:01"; st[1]["dep"] = "00:16"; st[2]["arr"] = "23:59"
    add("vt_extremes", with_(B, stops=st))
    add("t_last_24h", setstop(B, 4, arr="24:00"))

    # --- platform
    add("vp_12", setstop(B, 2, platform=12))
    for n, v in [("0", 0), ("13", 13), ("4_0", Raw("1.0")), ("true", True), ("str", "1"), ("null", None), ("neg", -1)]:
        add("p_" + n, setstop(B, 2, platform=v))

    # --- roles
    add("r1_first_arr", setstop(B, 0, arr="07:00"))
    add("r1_first_dep_null", setstop(B, 0, dep=None))
    add("r1_last_dep", setstop(B, 4, dep="10:20"))
    add("r1_last_arr_null", setstop(B, 4, arr=None))
    add("r1_mid_arr_null", setstop(B, 2, arr=None))
    add("r1_mid_dep_null", setstop(B, 2, dep=None))

    # --- dwell (stop 2, prev dep 07:34 next arr 08:36)
    add("vw_0", setstop(B, 2, arr="08:02", dep="08:02"))
    add("vw_15", setstop(B, 2, arr="08:02", dep="08:17"))
    add("w_16", setstop(B, 2, arr="08:02", dep="08:18"))
    add("w_neg", setstop(B, 2, arr="08:04", dep="08:02"))
    add("vw_cross15", setstop(B, 2, arr="07:55", dep="08:10"))
    add("w_cross16", setstop(B, 2, arr="07:55", dep="08:11"))
    add("vw_cross5", setstop(B, 2, arr="07:58", dep="08:03"))
    add("w_65", setstop(setstop(B, 2, arr="07:40", dep="08:45"), 3, arr="08:50", dep="08:52"))
    # --- order
    add("o_eq_01", setstop(B, 0, dep="07:31"))
    add("o_eq_23", setstop(B, 2, arr="08:25", dep="08:36"))
    add("o_eq_34", setstop(B, 4, arr="08:40"))
    add("vo_plus1", setstop(B, 4, arr="08:41"))
    add("o_before", setstop(B, 4, arr="08:30"))
    add("o_between", setstop(setstop(B, 2, arr="08:02", dep="08:12"), 3, arr="08:05", dep="08:20"))
    st = nstops(3)
    st[0]["dep"] = "23:50"; st[1]["arr"] = "00:10"; st[1]["dep"] = "00:12"; st[2]["arr"] = "00:30"
    add("o_midnight", with_(B, stops=st))

    # --- cancelled
    add("vq_all_mid", with_(B, cancelled=["NCL", "YRK", "DAR"]))
    for n, v in [("empty", []), ("first", ["LDS"]), ("last", ["EDB"]), ("unknown", ["XXX"]), ("dup", ["YRK", "YRK"]),
                 ("int", [1]), ("str", "YRK"), ("nested", [["YRK"]]), ("null_el", [None]), ("lower", ["yrk"]),
                 ("obj_el", [{}])]:
        add("q_" + n, with_(B, cancelled=v))

    # --- notes
    add("vn_empty", with_(B, notes=""))
    add("vn_200", with_(B, notes="a" * 200))
    add("n_201", with_(B, notes="a" * 201))
    add("vn_200_eacute", with_(B, notes="\u00e9" * 200))
    add("vn_200_emoji", with_(B, notes="\U0001F600" * 200))
    add("vn_200_esc", with_(B, notes=Raw('"' + "\\u00e9" * 200 + '"')))
    add("vn_100_surpair", with_(B, notes=Raw('"' + "\\ud83d\\ude00" * 100 + '"')))
    add("n_201_emoji", with_(B, notes="\U0001F600" * 201))
    add("n_201_eacute", with_(B, notes="\u00e9" * 201))
    add("n_int", with_(B, notes=5))
    add("n_list", with_(B, notes=["a"]))
    return L

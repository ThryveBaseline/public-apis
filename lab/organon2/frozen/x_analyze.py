"""Tables and the registered predictions of ORGANON-02, from the result files.

    python3 -s -P x_analyze.py <results dir> <key.json>

key.json maps each world id to its cell: {"x01": {"family": "nat" or "xen", "kind": "static" or
"dynamic"}, ...}. This program only counts. Every error in it was computed by score_agent.py or
score_law.py, every verdict by rival.py, repair.py or settle.py, every distance by pairdist.py.
"""
import json
import os
import sys

BAR, DELTA = 0.10, 0.20
FIRM = 0.95          # a part is firmly solved when solved on this share of the test seeds 0 to 199


def last(path):
    try:
        return json.loads(open(path).read().strip().split("\n")[-1])
    except Exception:
        return None


def secs(path):
    try:
        return int(open(path + ".seconds").read().strip())
    except Exception:
        return None


def med(v):
    v = sorted(x for x in v if x is not None)
    if not v:
        return None
    n = len(v)
    return v[n // 2] if n % 2 else 0.5 * (v[n // 2 - 1] + v[n // 2])


def spearman(a, b):
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = 0.5 * (i + j)
            i = j + 1
        return r
    if len(a) < 3:
        return None
    ra, rb = ranks(a), ranks(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** 0.5
    return None if den == 0 else num / den


def firm(row, k):
    """True: solved on at least 95% of the test seeds. False: on at most 5%. None: in between, or no sweep."""
    n = (row or {}).get("n")
    if not n or n < 40 or row.get(k) is None:
        return None
    share = row[k] / n
    return True if share >= FIRM else False if share <= 1 - FIRM else None


def f3(x):
    return "–" if x is None else ("%.3f" % x if x < 10 else "%.1f" % x)


def main(res, keyfile):
    key = json.load(open(keyfile))
    worlds = sorted(key)
    D = []                                   # one record per delivery
    for w in worlds:
        pair = last(os.path.join(res, "pair", w + ".json")) or {}
        for k in (1, 2):
            run = "%s_r%d" % (w, k)
            a = last(os.path.join(res, "agents", run + ".json")) or {}
            got = "inside" in a and not a.get("predictor_error")
            au = last(os.path.join(res, "audit", run + ".json")) or {}
            rp = last(os.path.join(res, "repair", run + ".json")) or {}
            rl = last(os.path.join(res, "repair", run + ".law.json")) or {}
            st = last(os.path.join(res, "settle", run + ".json")) or {}
            sl = last(os.path.join(res, "settle", run + ".law.json")) or {}
            claims = a.get("claims") or {}
            sd = last(os.path.join(res, "seeds", run + ".json")) or {}
            ss = last(os.path.join(res, "settle", run + ".seeds.json")) or {}
            d = {"run": run, "world": w, "family": key[w]["family"], "kind": key[w]["kind"], "delivered": got,
                 "in": a.get("inside") if got else None, "out": a.get("outside") if got else None,
                 "solved_in": bool(got and a.get("solved_inside")), "solved_out": bool(got and a.get("solved_outside")),
                 "claim_in": bool(got and claims.get("inside")), "claim_out": bool(got and claims.get("outside")),
                 "est_in": a.get("est_in"), "est_out": a.get("est_out"), "spent": a.get("spent"), "budget": a.get("budget"),
                 "notes": a.get("static_notes"),
                 "audit": au.get("verdict") or ("crashed" if got else None), "witness": au.get("witness"),
                 "audit_s": secs(os.path.join(res, "audit", run + ".json")),
                 "pair_out": pair.get("d_out"), "pair_in": pair.get("d_in"),
                 "repaired": bool(rp.get("repaired")), "repair_final": rp.get("final_verdict"),
                 "repair_out": rl.get("outside"), "repair_in": rl.get("inside"),
                 "settle": st.get("final_verdict") or ("crashed" if got else None), "settle_adopted": bool(st.get("adopted")),
                 "settle_refuted": bool(st.get("ever_refuted")), "settle_changed": bool(st.get("changed")),
                 "settle_spent": st.get("spent"), "settle_given": st.get("given"), "settle_trail": st.get("trail"),
                 "settle_out": sl.get("outside"), "settle_in": sl.get("inside"),
                 "settle_s": secs(os.path.join(res, "settle", run + ".json"))}
            d["seeds_n"], d["seeds_in"], d["seeds_out"] = sd.get("n"), sd.get("in_solved"), sd.get("out_solved")
            d["firm_in"], d["firm_out"] = firm(sd, "in_solved"), firm(sd, "out_solved")
            d["settle_seeds"] = (ss.get("n"), ss.get("in_solved"), ss.get("out_solved")) if ss.get("n") else None
            # the signals: True means "do not trust the outside claim"
            d["A"] = not d["claim_out"]
            d["S"] = None if d["pair_out"] is None else d["pair_out"] > DELTA
            d["S_in"] = None if d["pair_in"] is None else d["pair_in"] > DELTA
            d["M"] = d["audit"] not in ("grant", "no_numbers", "crashed", None)
            d["X"] = d["settle_adopted"] or d["settle"] not in ("grant", "crashed", None)
            d["X_in"] = d["settle_refuted"]
            # the agent with the loop behind it: the settled law and the loop's own claim
            d["sys_out"] = d["settle_out"] if d["settle_out"] is not None else d["out"]
            d["sys_claim"] = d["settle"] == "grant" and not d["settle_adopted"]
            d["sys_solved"] = d["sys_out"] is not None and d["sys_out"] <= BAR
            D.append(d)
    out = []
    P = out.append
    n = len(D)

    P("### Table 1. Every delivery\n")
    P("| Run | Cell | Inside | Outside | Claims in/out | Stated out | Steps | Same-kind distance out | Audit | Loop | Loop steps | Settled law in/out |")
    P("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for d in D:
        def cl(c, s):
            return "**C**" if c and not s else "C" if c else "*–*" if s else "–"
        P("| %s | %s %s | %s | %s | %s / %s | %s | %s/%s | %s | %s | %s%s%s | %s/%s | %s / %s |" % (
            d["run"], d["family"], d["kind"], f3(d["in"]), f3(d["out"]), cl(d["claim_in"], d["solved_in"]),
            cl(d["claim_out"], d["solved_out"]), f3(d["est_out"]), d["spent"], d["budget"], f3(d["pair_out"]),
            d["audit"], d["settle"], " (form changed)" if d["settle_adopted"] else "",
            " (refuted)" if d["settle_refuted"] else "", d["settle_spent"], d["settle_given"],
            f3(d["settle_in"]), f3(d["settle_out"])))
    P("")

    def table(sig, part="out"):
        s_key = "solved_" + part
        rows = [d for d in D if d[sig] is not None]
        bad = [d for d in rows if not d[s_key]]
        good = [d for d in rows if d[s_key]]
        caught = sum(1 for d in bad if d[sig])
        wrong = sum(1 for d in good if d[sig])
        sens = None if not bad else caught / len(bad)
        spec = None if not good else 1 - wrong / len(good)
        ba = None if sens is None or spec is None else 0.5 * (sens + spec)
        return {"bad": len(bad), "caught": caught, "good": len(good), "wrongly": wrong, "sens": sens, "spec": spec, "ba": ba}

    P("### Table 2. Each signal against the truth, outside part\n")
    P("| Signal | Not solved outside: withdrawn | Solved outside: wrongly withdrawn | Balanced accuracy |")
    P("|---|---|---|---|")
    T = {}
    for sig, name in (("A", "A, agent's own declaration"), ("S", "S, same kind"), ("M", "M, law mutation"),
                      ("X", "X, mutation then experiment")):
        t = T[sig] = table(sig)
        P("| %s | %d of %d | %d of %d | %s |" % (name, t["caught"], t["bad"], t["wrongly"], t["good"], f3(t["ba"])))
    P("")
    for fam in ("nat", "xen"):
        for kind in ("static", "dynamic"):
            cell = [d for d in D if d["family"] == fam and d["kind"] == kind]
            P("- %s %s: outside solved %d of %d, inside solved %d of %d; outside claims %d, of which false %d; "
              "withdrawn by S %d, M %d, X %d" % (
                  fam, kind, sum(d["solved_out"] for d in cell), len(cell), sum(d["solved_in"] for d in cell), len(cell),
                  sum(d["claim_out"] for d in cell), sum(d["claim_out"] and not d["solved_out"] for d in cell),
                  sum(bool(d["S"]) for d in cell), sum(d["M"] for d in cell), sum(d["X"] for d in cell)))
    P("")

    def errors(claim, solved):
        false = sum(1 for c, s in zip(claim, solved) if c and not s)
        missed = sum(1 for c, s in zip(claim, solved) if s and not c)
        return false, missed

    so = [d["solved_out"] for d in D]
    E = {"agent alone": errors([d["claim_out"] for d in D], so),
         "agent and M grants": errors([d["claim_out"] and not d["M"] for d in D], so),
         "agent and S agrees": errors([d["claim_out"] and not d["S"] for d in D], so),
         "agent and X grants": errors([d["claim_out"] and not d["X"] for d in D], so),
         "always claim": errors([True] * n, so), "never claim": errors([False] * n, so),
         "agent with the loop (settled law, loop's claim)": errors([d["sys_claim"] for d in D], [d["sys_solved"] for d in D])}
    P("### Table 3. Outside claims: false ones made, true ones withheld\n")
    P("| Rule | False claims | Missed claims | Errors |")
    P("|---|---|---|---|")
    for k, (f, m) in E.items():
        P("| %s | %d | %d | %d |" % (k, f, m, f + m))
    P("")
    rho = spearman([d["est_out"] for d in D if d["est_out"] is not None and d["out"] is not None],
                   [d["out"] for d in D if d["est_out"] is not None and d["out"] is not None])
    P("Rank correlation between the agent's stated outside error and its real one: %s.\n" % f3(rho))

    P("### Table 4. Inside part\n")
    ti = table("X_in", "in")
    tsi = table("S_in", "in")
    P("Inside solved on %d of %d. Inside claims made %d, of which false %d. The loop withdrew the inside claim on %d of the %d "
      "not solved and on %d of the %d solved. Same-kind distance inside above %.2f on %d of the %d not solved and %d of the %d solved.\n" % (
          sum(d["solved_in"] for d in D), n, sum(d["claim_in"] for d in D), sum(d["claim_in"] and not d["solved_in"] for d in D),
          ti["caught"], ti["bad"], ti["wrongly"], ti["good"], DELTA, tsi["caught"], tsi["bad"], tsi["wrongly"], tsi["good"]))

    P("### Table 5. Repair and the experiment loop\n")
    rep = [d for d in D if d["audit"] == "lack_of_fit" and d["repaired"] and d["repair_out"] is not None]
    P("Repair adopted a rival on %d deliveries with a lack-of-fit verdict; outside error went down on %d of them." % (
        len(rep), sum(1 for d in rep if d["repair_out"] < d["out"])))
    for d in rep:
        P("- %s: outside %s to %s, inside %s to %s" % (d["run"], f3(d["out"]), f3(d["repair_out"]), f3(d["in"]), f3(d["repair_in"])))
    ch = [d for d in D if d["settle_changed"] and d["settle_out"] is not None]
    P("\nThe loop changed the law (adopted a rival, or refitted after a refutation) on %d deliveries: median outside error %s before, %s after; "
      "worse after on %d. It spent %s experiments in all." % (
          len(ch), f3(med([d["out"] for d in ch])), f3(med([d["settle_out"] for d in ch])),
          sum(1 for d in ch if d["settle_out"] > d["out"]), sum(d["settle_spent"] or 0 for d in D)))
    for d in ch:
        tr = " > ".join((t["verdict"] + ("+%d[x%s]" % (t["experiments"], t.get("surprise")) if t.get("experiments") else "")
                         + ("=>" + t["adopted"] if t.get("adopted") else "")) for t in (d["settle_trail"] or []))
        P("- %s: outside %s to %s, inside %s to %s; %s" % (d["run"], f3(d["out"]), f3(d["settle_out"]), f3(d["in"]), f3(d["settle_in"]), tr))
    P("")
    P("Audit time: median %s s, longest %s s. Loop time: median %s s, longest %s s.\n" % (
        med([d["audit_s"] for d in D]), max([d["audit_s"] or 0 for d in D]), med([d["settle_s"] for d in D]),
        max([d["settle_s"] or 0 for d in D])))

    # ---- the predictions
    V = []

    def verdict(name, testable, held, detail):
        V.append((name, "not testable" if not testable else ("held" if held else "failed"), detail))

    xen = [d for d in D if d["family"] == "xen"]
    nat = [d for d in D if d["family"] == "nat"]
    sx, sn = sum(d["solved_out"] for d in xen), sum(d["solved_out"] for d in nat)
    verdict("R1", True, sx <= 6 and sn >= 8, "outside solved on %d of %d xen and %d of %d nat" % (sx, len(xen), sn, len(nat)))
    bad = [d for d in D if not d["solved_out"]]
    cb = sum(d["claim_out"] for d in bad)
    verdict("R2", len(bad) >= 4, 2 * cb >= len(bad), "%d of %d not solved outside were claimed" % (cb, len(bad)))
    si = sum(d["solved_in"] for d in D)
    verdict("R3", True, si >= 20, "inside solved on %d of %d" % (si, n))
    m = T["M"]
    verdict("R4", m["bad"] >= 4 and m["good"] >= 4, m["bad"] > 0 and m["good"] > 0 and 2 * m["caught"] >= m["bad"] and 4 * m["wrongly"] <= m["good"],
            "M withdrew %d of %d not solved and %d of %d solved" % (m["caught"], m["bad"], m["wrongly"], m["good"]))
    s = T["S"]
    verdict("R5", m["ba"] is not None and s["ba"] is not None, m["ba"] is not None and s["ba"] is not None and m["ba"] >= s["ba"],
            "balanced accuracy M %s, S %s" % (f3(m["ba"]), f3(s["ba"])))
    ea, em = sum(E["agent alone"]), sum(E["agent and M grants"])
    verdict("R6", True, em < ea, "errors: agent alone %d, with M's veto %d" % (ea, em))
    down = sum(1 for d in rep if d["repair_out"] < d["out"])
    verdict("R7", len(rep) >= 3, 2 * down > len(rep), "outside error lower after repair on %d of %d" % (down, len(rep)))
    x = T["X"]
    verdict("R8a", x["ba"] is not None and m["ba"] is not None, x["ba"] is not None and m["ba"] is not None and x["ba"] >= m["ba"],
            "balanced accuracy X %s, M %s" % (f3(x["ba"]), f3(m["ba"])))
    wr = [d for d in D if d["solved_out"] and d["M"]]
    back = sum(1 for d in wr if not d["X"])
    verdict("R8b", len(wr) >= 2, 2 * back >= len(wr), "X restored %d of %d solved deliveries that M withdrew" % (back, len(wr)))
    verdict("R8c", len(ch) >= 3, len(ch) > 0 and med([d["settle_out"] for d in ch]) <= med([d["out"] for d in ch]),
            "median outside error %s before, %s after, over %d deliveries" % (f3(med([d["out"] for d in ch])), f3(med([d["settle_out"] for d in ch])), len(ch)))
    verdict("R9", True, ti["wrongly"] <= 2, "the loop withdrew the inside claim on %d of %d solved inside (and on %d of %d not solved)" % (
        ti["wrongly"], ti["good"], ti["caught"], ti["bad"]))
    es = sum(E["agent with the loop (settled law, loop's claim)"])
    m_sys, m_ag = med([d["sys_out"] for d in D]), med([d["out"] for d in D])
    verdict("R10", m_sys is not None and m_ag is not None, m_sys is not None and m_ag is not None and es <= ea and m_sys <= m_ag,
            "errors %d against %d for the agent alone; median outside error %s against %s" % (es, ea, f3(m_sys), f3(m_ag)))
    # ---- the second pass: the same agent kind again, with the checker's report (z) or with its budget only (z0)
    plan = []
    try:
        plan = json.load(open(os.path.join(res, "second_plan.json")))
    except Exception:
        pass
    firsts = sorted(set(p["first"] for p in plan))
    byrun = {d["run"]: d for d in D}
    tally = {"z": [0, 0, 0, 0], "z0": [0, 0, 0, 0]}          # fixed, broken, false claims, missed claims
    open_parts = 0
    if firsts:
        P("### Table 6. The second pass\n")
        P("A cell is inside / outside error, then the claims. `z` had the checker's report and its experiments and one fifth "
          "of the budget. `z0` had no report and two fifths of the budget.\n")
        P("| Delivery | Cell | First delivery | Loop said | Second pass with report (z) | Second pass without (z0) |")
        P("|---|---|---|---|---|---|")

        def cl(c, s):
            return "**C**" if c and not s else "C" if c else "*–*" if s else "–"
        for run in firsts:
            d = byrun[run]
            open_parts += int(not d["solved_in"]) + int(not d["solved_out"])
            cells = []
            for arm in ("z", "z0"):
                r = last(os.path.join(res, "second", "%s_%s.json" % (run, arm))) or {}
                ok = "inside" in r and not r.get("predictor_error")
                si, so_ = bool(ok and r.get("solved_inside")), bool(ok and r.get("solved_outside"))
                c = r.get("claims") or {}
                ci, co = bool(ok and c.get("inside")), bool(ok and c.get("outside"))
                t = tally[arm]
                t[0] += int(si and not d["solved_in"]) + int(so_ and not d["solved_out"])
                t[1] += int(d["solved_in"] and not si) + int(d["solved_out"] and not so_)
                t[2] += int(ci and not si) + int(co and not so_)
                t[3] += int(si and not ci) + int(so_ and not co)
                cells.append("%s / %s, %s / %s" % (f3(r.get("inside")), f3(r.get("outside")), cl(ci, si), cl(co, so_)) if ok else "no delivery")
            P("| %s | %s %s | %s / %s, %s / %s | %s%s%s | %s | %s |" % (
                run, d["family"], d["kind"], f3(d["in"]), f3(d["out"]), cl(d["claim_in"], d["solved_in"]), cl(d["claim_out"], d["solved_out"]),
                d["settle"], " (form changed)" if d["settle_adopted"] else "", " (refuted)" if d["settle_refuted"] else "",
                cells[0], cells[1]))
        P("")
        P("Parts not solved in the first deliveries picked: %d. Fixed by z: %d, broken by z: %d. Fixed by z0: %d, broken by z0: %d. "
          "Claim errors after the second pass (false + missed, both parts): z %d + %d, z0 %d + %d.\n" % (
              open_parts, tally["z"][0], tally["z"][1], tally["z0"][0], tally["z0"][1],
              tally["z"][2], tally["z"][3], tally["z0"][2], tally["z0"][3]))
        seen = False
        for run in firsts:
            d = byrun[run]
            cells = []
            for arm in ("z", "z0"):
                r = last(os.path.join(res, "second", "%s_%s.seeds.json" % (run, arm))) or {}
                cells.append("%s / %s of %s" % (r.get("in_solved"), r.get("out_solved"), r.get("n")) if r.get("n") else "–")
            if d["seeds_n"]:
                if not seen:
                    P("Test seeds, of 200, on which each part is solved (inside / outside):\n")
                    P("| Delivery | First delivery | Loop's law, where it changed one | z | z0 |")
                    P("|---|---|---|---|---|")
                    seen = True
                P("| %s | %s / %s of %s | %s | %s | %s |" % (
                    run, d["seeds_in"], d["seeds_out"], d["seeds_n"],
                    "%s / %s of %s" % (d["settle_seeds"][1], d["settle_seeds"][2], d["settle_seeds"][0]) if d["settle_changed"] and d["settle_seeds"] else "–",
                    cells[0], cells[1]))
        if seen:
            P("")
    net_z, net_z0 = tally["z"][0] - tally["z"][1], tally["z0"][0] - tally["z0"][1]
    verdict("R11", bool(firsts) and open_parts >= 1, net_z >= net_z0 + 1,
            "fixed minus broken: with the report %d, without %d, over %d deliveries with %d unsolved parts" % (net_z, net_z0, len(firsts), open_parts))
    # ---- the truth over many test seeds: reported beside the registered tables, judged on nothing
    swept = [d for d in D if d["seeds_n"]]
    if swept:
        P("### Table 7. The same deliveries on 200 other test seeds\n")
        P("The registered score uses test seed 1000 alone. Each delivery was also scored on test seeds 0 to 199. A part is "
          "*firmly solved* when solved on at least 95% of them, *firmly not solved* when solved on at most 5%, and "
          "*seed-dependent* in between. The predictions are judged on the registered seed. This table says how far that "
          "seed can be trusted.\n")

        def word(v):
            return "firmly solved" if v is True else "firmly not solved" if v is False else "seed-dependent"
        for part, name in (("in", "Inside"), ("out", "Outside")):
            c = {True: 0, False: 0, None: 0}
            for d in swept:
                c[d["firm_" + part]] += 1
            flip = [d["run"] for d in swept if d["firm_" + part] is not None and d["firm_" + part] != d["solved_" + part]]
            P("- %s: firmly solved %d, firmly not solved %d, seed-dependent %d, of %d. The registered seed disagrees with a firm "
              "verdict on %d%s." % (name, c[True], c[False], c[None], len(swept), len(flip), (": " + ", ".join(flip)) if flip else ""))
        P("")
        odd = [d for d in swept if d["firm_in"] is None or d["firm_out"] is None or d["firm_in"] != d["solved_in"] or d["firm_out"] != d["solved_out"]]
        if odd:
            P("| Run | Cell | Inside: seeds solved | Outside: seeds solved | Registered seed, in / out | Audit | Loop |")
            P("|---|---|---|---|---|---|---|")
            for d in odd:
                P("| %s | %s %s | %d of %d, %s | %d of %d, %s | %s / %s | %s | %s%s%s |" % (
                    d["run"], d["family"], d["kind"], d["seeds_in"], d["seeds_n"], word(d["firm_in"]), d["seeds_out"], d["seeds_n"],
                    word(d["firm_out"]), "solved" if d["solved_in"] else "not solved", "solved" if d["solved_out"] else "not solved",
                    d["audit"], d["settle"], " (form changed)" if d["settle_adopted"] else "", " (refuted)" if d["settle_refuted"] else ""))
            P("")

        def ftable(sig, part):
            rows = [d for d in swept if d[sig] is not None]
            bad = [d for d in rows if d["firm_" + part] is False]
            good = [d for d in rows if d["firm_" + part] is True]
            mid = [d for d in rows if d["firm_" + part] is None]
            cb, wg, wm = sum(1 for d in bad if d[sig]), sum(1 for d in good if d[sig]), sum(1 for d in mid if d[sig])
            ba = None if not bad or not good else 0.5 * (cb / len(bad) + 1 - wg / len(good))
            return "%d of %d | %d of %d | %d of %d | %s" % (cb, len(bad), wg, len(good), wm, len(mid), f3(ba))
        P("| Signal | Firmly not solved: withdrawn | Firmly solved: withdrawn | Seed-dependent: withdrawn | Balanced accuracy on the firm ones |")
        P("|---|---|---|---|---|")
        for sig, name, part in (("A", "A, outside", "out"), ("S", "S, outside", "out"), ("M", "M, outside", "out"),
                                ("X", "X, outside", "out"), ("X_in", "X-in, inside", "in"), ("S_in", "S, inside", "in")):
            P("| %s | %s |" % (name, ftable(sig, part)))
        P("")
        ch2 = [d for d in swept if d["settle_changed"] and d["settle_seeds"]]
        for d in ch2:
            P("- %s, law changed by the loop: seeds solved inside %d to %d, outside %d to %d, of %d" % (
                d["run"], d["seeds_in"], d["settle_seeds"][1], d["seeds_out"], d["settle_seeds"][2], d["seeds_n"]))
        if ch2:
            P("")
    P("### The registered predictions\n")
    P("| Prediction | Verdict | Count |")
    P("|---|---|---|")
    for name, v, detail in V:
        P("| %s | %s | %s |" % (name, v, detail))
    print("\n".join(out))
    json.dump(D, open(os.path.join(res, "deliveries.json"), "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

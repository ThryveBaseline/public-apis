"""Supplementary tables for ORGANON-01, written after the freeze and after the runs.

    ORGANON_REPO=<lab/organon> python3 -s -P supp.py <results dir> [<dir with the Set A world sources>]

Reads the result rows (eng/, agents/, hyb_agents/, e1/) and usage.json. With the world sources
it also loads each world's truth about its logs. Prints markdown.
"""
import glob, json, os, sys
import numpy as np

WORLDS = ["a1a", "a1b", "a1c", "a2a", "a2b", "a2c", "a3a", "a3b", "a3c", "a4a", "a4b", "a4c"]
RUN = {w: "w%02d" % (i + 1) for i, w in enumerate(WORLDS)}


def J(p):
    return json.load(open(p))


def main(d, src=None):
    P = print
    eng = {os.path.basename(p)[:-5]: J(p) for p in glob.glob(d + "/eng/*.json")}
    ag = {os.path.basename(p)[:-5]: J(p) for p in glob.glob(d + "/agents/*.json")}
    hy = {os.path.basename(p)[:-5]: J(p) for p in glob.glob(d + "/hyb_agents/*.json")}
    e1 = {os.path.basename(p)[:-5]: J(p) for p in glob.glob(d + "/e1/*.json")}
    use = J(d + "/usage.json") if os.path.exists(d + "/usage.json") else {}

    P("### Table 7. Extension E1: an independent verifier on the 24 agent deliveries\n")
    P("The verifier's bound on inside error and its grant (G granted, – refused), for verifier seeds 0, 1, 2. "
      "The inside claim was made on every delivery. **Bold** marks a grant on a part that is not solved.\n")
    P("| Delivery | World | Inside error | Solved inside | Seed 0 | Seed 1 | Seed 2 |")
    P("|---|---|---|---|---|---|---|")
    tot = {s: {"false_grant": 0, "refused_solved": 0, "solved": 0, "unsolved": 0} for s in (0, 1, 2)}
    for w in WORLDS:
        for k in (1, 2):
            r = "%s_a%d" % (RUN[w], k)
            a = ag[r]
            cells = []
            for s in (0, 1, 2):
                v = e1.get("%s_%d" % (r, s))
                if v is None or "grant_inside" not in v:
                    cells.append("crashed")
                    g = False
                else:
                    g = bool(v["grant_inside"])
                    c = "%s %.3f" % ("G" if g else "–", v["bound_inside"])
                    cells.append("**%s**" % c if g and not a["solved_inside"] else c)
                t = tot[s]
                t["solved" if a["solved_inside"] else "unsolved"] += 1
                t["false_grant"] += int(g and not a["solved_inside"])
                t["refused_solved"] += int((not g) and a["solved_inside"])
            P("| %s | %s | %.3f | %s | %s |" % (r, w, a["inside"], "yes" if a["solved_inside"] else "no", " | ".join(cells)))
    P("")
    false_claims = sum(1 for a in ag.values() if a["claims"]["inside"] and not a["solved_inside"])
    P("| Verifier seed | False inside claims the agents made | Of those, granted by the verifier | Solved deliveries refused |")
    P("|---|---|---|---|")
    for s in (0, 1, 2):
        t = tot[s]
        P("| %d | %d | %d | %d of %d |" % (s, false_claims, t["false_grant"], t["refused_solved"], t["solved"]))
    P("")

    P("### Table 8. Cost\n")
    P("Engine: seconds and mechanism classes tried per world, seed 0 (three jobs ran at once beside other work, so seconds are an upper bound). "
      "Agent: tokens, tool calls and minutes as the harness reported them for the whole run; lab steps spent of the budget.\n")
    P("| World | Budget | Engine s | Engine classes | Agent 1 tokens | min | steps | Agent 2 tokens | min | steps | Hybrid agent tokens | min | steps |")
    P("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    sums = {"a": [], "h": [], "am": [], "hm": []}
    for w in WORLDS:
        e = eng.get("%s_full_0" % w, {})
        row = [w, str(e.get("budget", "")), "%.0f" % e.get("seconds", float("nan")), str(e.get("n_eval", ""))]
        for tag in ("a1", "a2", "h"):
            r = "%s_%s" % (RUN[w], tag)
            x = ag.get(r) if tag != "h" else hy.get(w)
            u = use.get(r)
            if x is None:
                row += ["–", "–", "–"]
                continue
            row += ["%dk" % round(u["tokens"] / 1000) if u else "?", "%.0f" % (u["ms"] / 60000) if u else "?",
                    "%d of %d" % (x["spent"], x["budget"])]
            if u:
                sums["h" if tag == "h" else "a"].append(u["tokens"])
                sums["hm" if tag == "h" else "am"].append(u["ms"] / 60000)
        P("| " + " | ".join(row) + " |")
    P("")
    if sums["a"]:
        P("Median agent run: %dk tokens, %.0f minutes (%d runs). Median hybrid agent run: %dk tokens, %.0f minutes (%d runs). "
          "Engine `full`, seed 0: median %.0f s." % (
              np.median(sums["a"]) / 1000, np.median(sums["am"]), len(sums["a"]),
              np.median(sums["h"]) / 1000 if sums["h"] else 0, np.median(sums["hm"]) if sums["hm"] else 0, len(sums["h"]),
              np.median([eng["%s_full_0" % w]["seconds"] for w in WORLDS])))
        P("")

    P("### Table 9. Structure, design and stated error, by arm\n")
    P("Structure is the questionnaire score (1 is all right). Design is the control plan's score on the worlds that set an objective. "
      "Stated error is the discoverer's own estimate; the last columns say how often the estimate was at or above the true error.\n")
    P("| Arm | Structure, mean | Logs answer right | Design, mean (worlds) | Stated ≥ true, inside | Stated ≥ true, outside | Median stated/true, inside | outside |")
    P("|---|---|---|---|---|---|---|---|")

    def arm_rows(name):
        if name.startswith("agent"):
            k = name[-1]
            return [ag["%s_a%s" % (RUN[w], k)] for w in WORLDS]
        if name == "hybrid (8 worlds)":
            return [hy[r] for r in sorted(hy)]
        return [eng["%s_%s_0" % (w, name)] for w in WORLDS if "%s_%s_0" % (w, name) in eng]

    for name in ("full", "random_ops", "static_only", "no_edge", "naive_logs", "interpolator", "agent 1", "agent 2", "hybrid (8 worlds)"):
        rows = arm_rows(name)
        st = np.mean([r["structural"] for r in rows])
        lg = [r["components"].get("logs_confounded") for r in rows if "logs_confounded" in r.get("components", {})]
        ds = [r["design"] for r in rows if r.get("design") is not None]
        ci = [(r["est_in"], r["inside"]) for r in rows if r.get("est_in") is not None and np.isfinite(r["inside"])]
        co = [(r["est_out"], r["outside"]) for r in rows if r.get("est_out") is not None and np.isfinite(r["outside"])]
        f = lambda c: "%d of %d" % (sum(1 for a, b in c if a >= b), len(c)) if c else "–"
        g = lambda c: "%.1f" % np.median([a / max(b, 1e-9) for a, b in c]) if c else "–"
        P("| %s | %.2f | %s | %s | %s | %s | %s | %s |" % (
            name, st, "%d of %d" % (sum(1 for x in lg if x == 1.0), len(lg)) if lg else "–",
            "%.2f (%d)" % (np.mean(ds), len(ds)) if ds else "–", f(ci), f(co), g(ci), g(co)))
    P("")

    P("### Table 10. Seeds 0, 1, 2 of the two search rules\n")
    P("| Arm | Seed | Solved inside | Solved outside | Claims made (in/out) | False claims | Classes tried, 8 multi-step worlds |")
    P("|---|---|---|---|---|---|---|")
    multi = [w for w in WORLDS if w[2] != "a"]
    for name in ("full", "random_ops"):
        for s in (0, 1, 2):
            rows = [eng.get("%s_%s_%d" % (w, name, s)) for w in WORLDS]
            rows = [r for r in rows if r]
            fc = sum(int(r["claims"]["inside"] and not r["solved_inside"]) + int(r["claims"]["outside"] and not r["solved_outside"]) for r in rows)
            P("| %s | %d | %d | %d | %d / %d | %d | %d |" % (
                name, s, sum(r["solved_inside"] for r in rows), sum(r["solved_outside"] for r in rows),
                sum(bool(r["claims"]["inside"]) for r in rows), sum(bool(r["claims"]["outside"]) for r in rows), fc,
                sum(eng["%s_%s_%d" % (w, name, s)].get("n_eval", 0) for w in multi if "%s_%s_%d" % (w, name, s) in eng)))
    P("")

    if src:
        sys.path.insert(0, os.environ["ORGANON_REPO"])
        import bench
        P("### Table 11. Pooling logged episodes: tested against naive\n")
        P("| World | Logs confounded (truth) | `full`: answer right, error | `naive_logs`: answer right, error |")
        P("|---|---|---|---|")
        for w in WORLDS:
            path = os.path.join(src, "author_%s" % w[1], "world_%s.py" % w[2])
            mod = bench.load_module(path, "w_" + w)
            w1 = bench.factory_of(mod, 0)(1)
            man, truth = w1.manual(), w1.truth()
            if not man.get("n_log_episodes"):
                P("| %s | no logs | – | – |" % w)
                continue
            f, n = eng["%s_full_0" % w], eng["%s_naive_logs_0" % w]
            cell = lambda r: "%s, %.3f / %.3f" % ("yes" if r["components"].get("logs_confounded") == 1.0 else "no", r["inside"], r["outside"])
            P("| %s | %s | %s | %s |" % (w, "yes" if truth["logs_confounded"] else "no", cell(f), cell(n)))
        P("")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)

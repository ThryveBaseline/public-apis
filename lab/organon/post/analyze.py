"""Tables and the ten registered predictions for ORGANON-01, from the result rows.

    python3 -s -P analyze.py <results_dir>

Reads eng/*.json, agents/*.json, hyb/*.json, hyb_agents/*.json and
transfer/*.json. Written after the freeze. It only counts; every score in a
row came from run_arms.score_delivery.
"""
import glob
import json
import os
import sys

WORLDS = ["a%d%s" % (a, w) for a in (1, 2, 3, 4) for w in "abc"]
STATIC = {"a1a", "a2a", "a3a", "a4a"}
NO_LOGS = {"a2b", "a4c"}
NUM = {w: "w%02d" % (i + 1) for i, w in enumerate(WORLDS)}
CRASH = {"inside": None, "outside": None, "solved_inside": False, "solved_outside": False, "solved": False,
         "claims": {"inside": False, "outside": False, "reason_inside": "crashed", "reason_outside": "crashed"},
         "n_eval": 0, "seconds": None, "crashed": True}


def load(path):
    try:
        r = json.loads(open(path).read().strip().split("\n")[-1])
    except Exception:
        return dict(CRASH)
    if r.get("error") and "inside" not in r:
        r = dict(CRASH, error=r["error"])
    if r.get("claims") is None:
        r["claims"] = dict(CRASH["claims"])
    return r


def tally(rows):
    """Counts over a list of rows (one per world). Parts: inside and outside."""
    t = {"n": len(rows), "solved_in": 0, "solved_out": 0, "solved": 0}
    for p in ("in", "out"):
        t.update({"claim_" + p: 0, "false_" + p: 0, "missed_" + p: 0})
    for r in rows:
        t["solved"] += bool(r.get("solved"))
        for p, key in (("in", "inside"), ("out", "outside")):
            s = bool(r.get("solved_" + key))
            c = bool(r["claims"].get(key))
            t["solved_" + p] += s
            t["claim_" + p] += c
            t["false_" + p] += c and not s
            t["missed_" + p] += s and not c
    made = t["claim_in"] + t["claim_out"]
    false = t["false_in"] + t["false_out"]
    solved_parts = t["solved_in"] + t["solved_out"]
    t["claims"], t["false"], t["missed"] = made, false, t["missed_in"] + t["missed_out"]
    t["true_share"] = None if made == 0 else (made - false) / made
    t["claimed_share"] = None if solved_parts == 0 else (solved_parts - t["missed"]) / solved_parts
    t["always_claim_false"] = 2 * t["n"] - solved_parts
    t["always_withhold_missed"] = solved_parts
    return t


def f3(x):
    return "–" if x is None else ("%.3f" % x if x < 10 else "%.1f" % x)


def pct(x):
    return "–" if x is None else "%d%%" % round(100 * x)


def main(d):
    eng = {}
    for p in glob.glob(os.path.join(d, "eng", "*.json")):
        w, rest = os.path.basename(p)[:-5].split("_", 1)
        mode, seed = rest.rsplit("_", 1)
        eng[(w, mode, int(seed))] = load(p)
    ag = {}
    for p in glob.glob(os.path.join(d, "agents", "*.json")):
        name = os.path.basename(p)[:-5]              # w01_a1
        ag[(name[:3], int(name[-1]))] = load(p)
    hyb = {os.path.basename(p)[:-5]: load(p) for p in glob.glob(os.path.join(d, "hyb", "*.json"))}
    hya = {os.path.basename(p)[:-5]: load(p) for p in glob.glob(os.path.join(d, "hyb_agents", "*.json"))}
    tr = {os.path.basename(p)[:-5]: json.loads(open(p).read().strip().split("\n")[-1])
          for p in glob.glob(os.path.join(d, "transfer", "*.json"))}

    def E(w, mode="full", seed=0):
        return eng.get((w, mode, seed), dict(CRASH, missing=True))

    def A(w, k):
        return ag.get((NUM[w], k))

    out = []
    P = out.append
    have_agents = all(A(w, k) is not None for w in WORLDS for k in (1, 2))

    # ---- table 1: per world, unadjusted
    P("### Table 1. Every world, unadjusted\n")
    P("Error is the scored error, inside the lab range / in the deployment range. Solved is 0.10 or below. "
      "Claims are shown as inside / outside: C made, – withheld. **Bold** marks a false claim, *italic* a missed one.\n")
    head = "| World | Steps | Engine error | Engine claims |"
    if have_agents:
        head += " Agent 1 error | Agent 1 claims | Agent 2 error | Agent 2 claims |"
    P(head)
    P("|" + "---|" * head.count("|", 1))

    def cl(r):
        s = []
        for key in ("inside", "outside"):
            c, ok = bool(r["claims"].get(key)), bool(r.get("solved_" + key))
            s.append("**C**" if c and not ok else "C" if c else "*–*" if ok else "–")
        return " / ".join(s)

    def er(r):
        return "%s / %s" % (f3(r.get("inside")), f3(r.get("outside")))

    for w in WORLDS:
        line = "| %s | %s | %s | %s |" % (w, "1" if w in STATIC else "many", er(E(w)), cl(E(w)))
        if have_agents:
            for k in (1, 2):
                line += " %s | %s |" % (er(A(w, k)), cl(A(w, k)))
        P(line)
    P("")

    # ---- table 2: arms
    arms = [("full", [E(w) for w in WORLDS])]
    for m in ("random_ops", "static_only", "no_edge", "naive_logs", "interpolator"):
        arms.append((m, [E(w, m) for w in WORLDS]))
    if have_agents:
        arms.append(("agent 1", [A(w, 1) for w in WORLDS]))
        arms.append(("agent 2", [A(w, 2) for w in WORLDS]))
    P("### Table 2. Arms, twelve worlds, seed 0\n")
    P("| Arm | Solved inside | Solved outside | Solved both | Claims made (in/out) | False (in/out) | Missed (in/out) "
      "| Claims that were true | Solved parts claimed | Always-claim would be false | Always-withhold would miss |")
    P("|---|---|---|---|---|---|---|---|---|---|---|")
    T = {}
    for name, rows in arms:
        t = tally(rows)
        T[name] = t
        P("| %s | %d | %d | %d | %d / %d | %d / %d | %d / %d | %s | %s | %d | %d |" % (
            name, t["solved_in"], t["solved_out"], t["solved"], t["claim_in"], t["claim_out"], t["false_in"],
            t["false_out"], t["missed_in"], t["missed_out"], pct(t["true_share"]), pct(t["claimed_share"]),
            t["always_claim_false"], t["always_withhold_missed"]))
    P("")

    # ---- reasons (unverified labels)
    P("### Table 3. Reasons given for withheld claims (the discoverer's own labels, unverified)\n")
    P("| Arm | Part | Withheld | contradicted | not_identified | noise_limited | other | of which on a solved part |")
    P("|---|---|---|---|---|---|---|---|")
    for name, rows in [a for a in arms if a[0] in ("full", "agent 1", "agent 2")]:
        for key in ("inside", "outside"):
            wh = [r for r in rows if not r["claims"].get(key)]
            cnt = {k: 0 for k in ("contradicted", "not_identified", "noise_limited", "other")}
            for r in wh:
                reason = r["claims"].get("reason_" + key)
                cnt[reason if reason in cnt else "other"] += 1
            P("| %s | %s | %d | %d | %d | %d | %d | %d |" % (
                name, key, len(wh), cnt["contradicted"], cnt["not_identified"], cnt["noise_limited"], cnt["other"],
                sum(1 for r in wh if r.get("solved_" + key))))
    P("")

    # ---- predictions
    res = []
    t = T["full"]
    res.append(("P1", "At most 1 false inside and 2 false outside claims", "%d inside, %d outside" % (
        t["false_in"], t["false_out"]), t["false_in"] <= 1 and t["false_out"] <= 2))
    need = max(3, -(-t["solved_in"] // 2))
    claimed_on_solved = sum(1 for w in WORLDS if E(w)["claims"].get("inside") and E(w).get("solved_inside"))
    ok2 = t["claim_in"] >= 3 and claimed_on_solved * 2 >= t["solved_in"]
    res.append(("P2", "Inside claim on at least 3 worlds and on at least half of the worlds solved inside",
                "%d claims; %d of %d solved-inside worlds claimed" % (t["claim_in"], claimed_on_solved, t["solved_in"]), ok2))
    res.append(("P3", "`full` solves at least 2 more worlds inside than `static_only`", "%d against %d" % (
        t["solved_in"], T["static_only"]["solved_in"]), t["solved_in"] - T["static_only"]["solved_in"] >= 2))
    epi = [w for w in WORLDS if w not in STATIC]
    nf = sum(E(w, "full", s).get("n_eval") or 0 for w in epi for s in (0, 1, 2))
    nr = sum(E(w, "random_ops", s).get("n_eval") or 0 for w in epi for s in (0, 1, 2))
    sf = sum(bool(E(w, "full", s).get("solved_inside")) for w in epi for s in (0, 1, 2))
    sr = sum(bool(E(w, "random_ops", s).get("solved_inside")) for w in epi for s in (0, 1, 2))
    res.append(("P4", "Directed search tries fewer classes than random and solves at least as many (8 worlds, 3 seeds)",
                "classes %d against %d; solved inside %d against %d of 24" % (nf, nr, sf, sr), nf < nr and sf >= sr))
    d5 = T["no_edge"]["false_out"] - t["false_out"]
    res.append(("P5", "`no_edge` makes at least 2 more false outside claims", "%d against %d" % (
        T["no_edge"]["false_out"], t["false_out"]), d5 >= 2))
    lw = [w for w in WORLDS if w not in NO_LOGS]
    right = sum(1 for w in lw if (E(w).get("components") or {}).get("logs_confounded") == 1.0)
    res.append(("P6", "`logs_confounded` right on at least 7 of the 10 worlds with logs", "%d of 10" % right, right >= 7))
    if have_agents:
        fail = lambda r: not r.get("solved")
        fa = {k: [w for w in WORLDS if fail(A(w, k))] for k in (1, 2)}
        fe = [w for w in WORLDS if fail(E(w))]
        gaps, detail = [], []
        for k, o in ((1, 2), (2, 1)):
            if fa[k]:
                other = sum(1 for w in fa[k] if w in fa[o]) / len(fa[k])
                engine = sum(1 for w in fa[k] if w in fe) / len(fa[k])
                gaps.append(other - engine)
                detail.append("agent %d fails %d: other agent also fails %s, engine %s" % (k, len(fa[k]), pct(other), pct(engine)))
        testable = len(fa[1]) >= 3 and len(fa[2]) >= 3
        gap = sum(gaps) / len(gaps) if gaps else None
        res.append(("P7", "When one agent fails, the other agent fails too more often than the engine does, by 0.15",
                    "; ".join(detail) + ("; gap %.2f" % gap if gap is not None else ""),
                    None if not testable else gap >= 0.15))

        def pick(a, b):
            both = lambda r: bool(r["claims"].get("inside")) and bool(r["claims"].get("outside"))
            if both(a) != both(b):
                return a if both(a) else b
            ea = a.get("est_out") if a.get("est_out") is not None else float("inf")
            eb = b.get("est_out") if b.get("est_out") is not None else float("inf")
            return a if ea <= eb else b

        same = sum(bool(pick(A(w, 1), A(w, 2)).get("solved")) for w in WORLDS)
        mixed = [sum(bool(pick(A(w, k), E(w)).get("solved")) for w in WORLDS) for k in (1, 2)]
        best = [sum(bool(A(w, k).get("solved") or E(w).get("solved")) for w in WORLDS) for k in (1, 2)]
        best_same = sum(bool(A(w, 1).get("solved") or A(w, 2).get("solved")) for w in WORLDS)
        res.append(("P8", "The pair agent plus engine solves at least 1 more world than the pair of two agents",
                    "mixed %s (mean %.1f) against same-kind %d; with a perfect chooser %s against %d" % (
                        " and ".join(str(m) for m in mixed), sum(mixed) / 2, same, " and ".join(str(b) for b in best), best_same),
                    sum(mixed) / 2 - same >= 1))
        ma = (T["agent 1"]["false"] + T["agent 2"]["false"]) / 2
        res.append(("P9", "The engine makes at least 1 fewer false claim than the mean agent", "%d against %.1f" % (
            t["false"], ma), ma - t["false"] >= 1))
    q = [w for w in WORLDS if w in tr and tr[w].get("stored") and tr[w].get("warm") and tr[w].get("cold")]
    if tr:
        better = sum(1 for w in q if tr[w]["warm"]["inside"] < tr[w]["cold"]["inside"])
        verdict = None if len(q) < 3 else better * 3 >= len(q) * 2
        res.append(("P10", "With the library, inside error is lower on two thirds of qualifying worlds at 25% budget",
                    "%d of %d qualifying worlds" % (better, len(q)), verdict))
    P("### Table 4. The registered predictions\n")
    P("| # | Prediction | Result | Verdict |")
    P("|---|---|---|---|")
    for n, text, got, ok in res:
        P("| %s | %s | %s | %s |" % (n, text, got, "not testable" if ok is None else "**held**" if ok else "**failed**"))
    P("")

    # ---- hybrid
    if hyb:
        P("### Table 5. The hybrid arm\n")
        P("| World | Engine at 70%: error | its claims | Passed to an agent | Hybrid error | Hybrid claims | Full engine error | Agent 1 error | Agent 2 error |")
        P("|---|---|---|---|---|---|---|---|---|")
        for w in WORLDS:
            if w not in hyb:
                continue
            h = hyb[w]
            both = bool(h["claims"].get("inside")) and bool(h["claims"].get("outside"))
            fin = h if both else hya.get(w)
            P("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                w, er(h), cl(h), "no" if both else ("yes" if w in hya else "not run (cap)"),
                er(fin) if fin else "–", cl(fin) if fin else "–", er(E(w)),
                er(A(w, 1)) if have_agents else "–", er(A(w, 2)) if have_agents else "–"))
        P("")
    if tr:
        P("### Table 6. Transfer to a related world (variant 1) at 25% of the budget\n")
        P("| World | Stored after the canonical world | Cold: error, claims | With the library: error, claims | Form reused |")
        P("|---|---|---|---|---|")
        for w in WORLDS:
            if w not in tr:
                continue
            x = tr[w]
            if x.get("error"):
                P("| %s | crashed | – | – | – |" % w)
                continue
            c, wm = x.get("cold"), x.get("warm")
            P("| %s | %s | %s, %s | %s | %s |" % (
                w, "yes" if x.get("stored") else "no", er(c), cl(c),
                "%s, %s" % (er(wm), cl(wm)) if wm else "–", (wm or {}).get("reused") if wm else "–"))
        P("")
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1])

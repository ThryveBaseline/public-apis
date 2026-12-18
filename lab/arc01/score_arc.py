"""ARC-01: read the result files and state each registered expectation's verdict.

Written after the runs (2026-12-18, after E1-E5 finished), from PREREG.md section 4 and Addenda A-B.
It computes nothing new: every number is read from the result files evalarc.py and retrofit.py wrote.
Where the registration does not name a test set, the verdict is given per set, without pooling.

    python3 score_arc.py <results dir>
"""
import json
import os
import sys

SETS = ("ID", "LONG", "SPARSE")


def load(res, f):
    return json.load(open(os.path.join(res, f)))


def main(res):
    out = []
    P = lambda *a: out.append(" ".join(str(x) for x in a))
    e1 = load(res, "e1.json")
    seeds = sorted(e1)
    P("## E1 reproduce (training-free)")
    for grid, key in (("convex/additive", "rel_change_excess"), ("norm-matched", "rel_change_excess_normed"),
                      ("norm-matched convex", "rel_change_excess_normed_convex")):
        rel = [e1[s]["test"]["ID"][key] for s in seeds]
        gain = [-r for r in rel]
        P("- %s grid: test-ID relative change in excess NLL, best dev configuration vs plain (negative = better): %s"
          % (grid, ", ".join("%+.4f" % r for r in rel)))
        P("  E1a (gain < 10%% on >= 2 of 3 seeds): %s" % ("HELD" if sum(g < 0.10 for g in gain) >= 2 else "FAILED"))
    sh = [e1[s]["share_alpha_ge_0.3_worse"] for s in seeds]
    P("- E1b (most alpha >= 0.3 configurations worse on dev): shares %s -> %s"
      % (sh, "HELD" if all(x > 0.5 for x in sh) else "FAILED"))
    P("- configurations better than plain on dev, convex/additive grid: %s; norm-matched grid: %s"
      % ([e1[s]["n_better_than_plain_dev"] for s in seeds], [e1[s]["n_better_normed_dev"] for s in seeds]))
    td = e1[seeds[0]]["task_dependence"]
    P("- task dependence (seed 0): best configuration differs between dev splits: %s -> %s (prior 0.6)"
      % (not td["same_config"], "HELD" if not td["same_config"] else "FAILED"))
    P("  SPARSE test excess NLL with the sparse-dev choice %.5f vs ordinary-dev choice %.5f -> %s (prior 0.5)"
      % (td["SPARSE_test_with_devS_best"], td["SPARSE_test_with_dev_best"],
         "HELD" if td["SPARSE_test_with_devS_best"] < td["SPARSE_test_with_dev_best"] else "FAILED"))
    # access, not capability: relative reduction of (1 - pass@k), plain -> best dev configuration, test-ID
    P("- Addendum A, access not capability (test-ID, plain -> best dev configuration, relative reduction of 1-pass@k):")
    held = 0
    for s in seeds:
        t = e1[s]["test"]["ID"]
        red = {k: ((1 - t["plain"]["pass@%d" % k]) - (1 - t["best_dev_config"]["pass@%d" % k])) / (1 - t["plain"]["pass@%d" % k])
               for k in (1, 2, 4)}
        ok = red[4] > red[1]
        held += ok
        P("  %s: k=1 %+.4f, k=2 %+.4f, k=4 %+.4f -> %s" % (s, red[1], red[2], red[4], "larger at k=4" if ok else "not larger at k=4"))
    P("  verdict (majority of seeds): %s (prior 0.5)" % ("HELD" if held >= 2 else "FAILED"))

    P("\n## E2 adapt (retrofit, base frozen)")
    for s in (0, 1):
        f = "e2_s%d.json" % s
        if not os.path.exists(os.path.join(res, f)):
            P("- seed %d: missing" % s); continue
        e2 = load(res, f); ps = "P4_s%d" % s
        tf = [e1[ps]["dev_plain"]["excess_nll"]] + [c["excess_nll"] for g in ("dev_grid", "dev_grid_normed", "dev_grid_normed_convex") for c in e1[ps][g]]
        best_tf = min(tf)
        a, ft = e2["adaptive"], e2["finetune"]
        P("- seed %d: dev excess NLL adaptive %.4f, best training-free %.4f (incl. plain), fine-tune %.4f"
          % (s, a["dev"]["excess_nll"], best_tf, ft["dev"]["excess_nll"]))
        P("  E2a adaptive beats best training-free on dev: %s" % ("HELD" if a["dev"]["excess_nll"] < best_tf else "FAILED"))
        P("  E2b fine-tune beats adaptive on test-ID (%.4f vs %.4f): %s"
          % (ft["ID"]["excess_nll"], a["ID"]["excess_nll"], "HELD" if ft["ID"]["excess_nll"] < a["ID"]["excess_nll"] else "FAILED"))
        P("  SPARSE (no direction registered): adaptive %.4f, fine-tune %.4f; learned alpha mean %.4f, beta mean %.4f"
          % (a["SPARSE"]["excess_nll"], ft["SPARSE"]["excess_nll"], a.get("alpha_mean", float("nan")), a.get("beta_mean", float("nan"))))

    P("\n## E3 reach (small loop vs large plain)")
    e3 = load(res, "e3.json")
    fam = lambda pre, st: [e3[k][st]["excess_nll"] for k in sorted(e3) if k.startswith(pre + "_")]
    mean = lambda x: sum(x) / len(x)
    for st in SETS:
        p4, r4, p8 = mean(fam("P4", st)), mean(fam("R4", st)), mean(fam("P8w", st))
        P("- %s: mean excess NLL P4 %.4f (3 seeds), R4 %.4f (3 seeds), P8w %.4f (1 seed); R4/P4 %.3f, R4/P8w %.3f"
          % (st, p4, r4, p8, r4 / p4, r4 / p8))
    sp = lambda pre: mean(fam(pre, "SPARSE"))
    P("- E3a R4 <= 0.7 x P4 on SPARSE (%.3f): %s" % (sp("R4") / sp("P4"), "HELD" if sp("R4") <= 0.7 * sp("P4") else "FAILED"))
    P("- E3b R4 <= P8w on SPARSE: %s" % ("HELD" if sp("R4") <= sp("P8w") else "FAILED"))
    idr = mean(fam("R4", "ID")) / mean(fam("P4", "ID")) - 1
    P("- E3c R4 within +/-20%% of P4 on ID (%+.3f): %s" % (idr, "HELD" if abs(idr) <= 0.20 else "FAILED"))
    sc = e3["_self_consistency"]
    P("- Addendum A, self-consistency (per test set; the registration names no set):")
    for st in SETS:
        p, r = sc["P4"][st], sc["R4"][st]
        P("  %s: unanimous wrong share P4 %.4f, R4 %.4f (%s); seed-disagreement AUROC P4 %.3f, R4 %.3f (%s)"
          % (st, p["unanimous_share_of_any"], r["unanimous_share_of_any"],
             "R4 higher" if r["unanimous_share_of_any"] > p["unanimous_share_of_any"] else "R4 not higher",
             p["auroc_disagreement_seed0"], r["auroc_disagreement_seed0"],
             "R4 lower" if r["auroc_disagreement_seed0"] < p["auroc_disagreement_seed0"] else "R4 not lower"))

    P("\n## E4 architectural rivals, E5 self-selected architecture (P4 seed 0)")
    e45 = load(res, "e45.json")
    for st in SETS:
        o = e45[st]
        P("- %s: phi configurations %.3f vs seeds %.3f (E4a %s); 3-mixture configurations %.4f vs seeds %.4f, plain %.4f (E4b %s)"
          % (st, o["rivals3"]["mean_pair_phi"], o["seeds3"]["mean_pair_phi"],
             "HELD" if o["rivals3"]["mean_pair_phi"] > o["seeds3"]["mean_pair_phi"] else "FAILED",
             o["rivals3"]["mixture"]["excess_nll"], o["seeds3"]["mixture"]["excess_nll"], o["e5_plain"]["excess_nll"],
             "HELD" if (o["e5_plain"]["excess_nll"] - o["rivals3"]["mixture"]["excess_nll"]) < (o["e5_plain"]["excess_nll"] - o["seeds3"]["mixture"]["excess_nll"]) else "FAILED"))
        P("  AUROC disagreement %.3f (E4c >= 0.65: %s); self-confidence %.3f; combined %.3f (E4d adds <= 0.02 over self: %s)"
          % (o["auroc_disagreement"], "HELD" if o["auroc_disagreement"] >= 0.65 else "FAILED", o["auroc_selfconf"],
             o["auroc_combined"], "HELD" if o["auroc_combined"] - o["auroc_selfconf"] <= 0.02 else "FAILED"))
        pl, me, tr, bf, mx = (o[k]["excess_nll"] for k in ("e5_plain", "e5_min_entropy", "e5_entropy_trigger", "e5_best_fixed", "e5_mixture"))
        P("  E5: plain %.5f, min-entropy %.5f (E5a no better than plain: %s), trigger %.5f, best fixed %.5f (E5b trigger gain <= best fixed gain: %s), 6-mixture %.5f (E5c gain < 5%%: %s)"
          % (pl, me, "HELD" if me >= pl else "FAILED", tr, bf, "HELD" if (pl - tr) <= (pl - bf) else "FAILED",
             mx, "HELD" if (pl - mx) / pl < 0.05 else "FAILED"))
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1])

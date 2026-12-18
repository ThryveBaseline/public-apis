"""Write the checker's report for a second-pass agent, from the audit and loop results. Only rewords them.

    python3 -s -P x_report.py <results dir> <run id> <loop's episodes.json> <out folder>

Writes checker_report.md and checker_experiments.json into <out folder>, and copies the settled law to
<out folder>/checker_law when the loop changed the law.
"""
import json
import os
import shutil
import sys

WORDS = """## The checker's words

- **grant**: no variant the data cannot reject differs much from the law outside the lab range.
- **lack_of_fit**: a variant fits the data clearly better than the law.
- **not_identified**: a variant fits the data as well as the law and predicts differently outside
  the lab range (difference above 0.20 on the scored scale).
- **not_pinned**: the law's own fitted numbers can move, within what the data allow, far enough to
  change its predictions outside the lab range by more than 0.10.
- **refuted**: the law predicted a round of the checker's experiments more than 4 times worse
  (mean squared error) than it fits its own data.
- **unconfirmed**: granted on paper, never put to an experiment.

Variants are named by kind and label.

- `form:<a>><b>@<line>`: at that line of `predictor.py`, function `a` swapped for the look-alike `b`.
- `warp:c<j>:q=<q>`: control number `j` (counting from 0) bent by the power `q` across the lab range.
  `free q` means the power was fitted.
- `term:<...>`: one added term in the scaled controls (`z0^2`, `z0*z1`).
- `flat:<name>...`: the fitted number `name` is one the fit cannot feel. It was slid along the flat
  stretch it sits on. `+` and `-` are the upper and lower end of that stretch, `+>` and `->` one
  step past the end.
- `within`: the fitted numbers moved together by one standard error.

`surprise` is the law's mean squared error on a round of new experiments divided by its mean
squared error on its own data. Near 1 is what a right law gives.
"""


def last(p):
    try:
        return json.loads(open(p).read().strip().split("\n")[-1])
    except Exception:
        return {}


def main(res, run, episodes, out):
    au, st = last(os.path.join(res, "audit", run + ".json")), last(os.path.join(res, "settle", run + ".json"))
    L = ["# Checker's report on this delivery", ""]
    w = au.get("witness") or {}
    L.append("**First audit, on the first agent's own experiments:** `%s`%s." % (
        au.get("verdict", "none"),
        (" The variant behind it is `%s:%s`; it differs from the law outside the lab range by %.2f." % (
            w.get("kind"), w.get("label"), w.get("d_out") or 0.0)) if w.get("kind") else ""))
    if au.get("within_spread") is not None:
        L.append("Moving the fitted numbers within what the data allow changes the outside prediction by %.3f." % au["within_spread"])
    fl = au.get("flat_numbers")
    if fl:
        L.append("Fitted numbers the fit cannot feel: %s." % ", ".join("`%s`" % x for x in fl))
    L += ["", "**Then it went to the lab.** Round by round:", ""]
    for t in st.get("trail") or []:
        s = "- round %d: audit says `%s`" % (t.get("round", 0), t.get("verdict"))
        if t.get("kind"):
            s += " (variant `%s:%s`)" % (t.get("kind"), t.get("label"))
        if t.get("adopted"):
            s += "; the variant `%s` fitted clearly better and replaced the law" % t["adopted"]
        if t.get("experiments"):
            s += "; ran %d steps where the law and its variants disagree most (largest disagreement %.2f); surprise %.1f" % (
                t["experiments"], t.get("gap") or 0.0, t.get("surprise") or 0.0)
            s += ", which refutes the law as it stood" if (t.get("surprise") or 0) > 4.0 else ", which the law passes"
        L.append(s + ".")
    L += ["", "**Where it ended:** `%s`. Experiments spent: %s of %s." % (st.get("final_verdict", "none"), st.get("spent"), st.get("given"))]
    if st.get("ever_refuted"):
        L.append("At least one round refuted the law inside the lab range.")
    if st.get("adopted"):
        L.append("The checker replaced the law's form with a variant's. It does not vouch for a form it built itself.")
    L.append("The episodes in `checker_experiments.json` are in the order they were run.")
    L += ["", WORDS]
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "checker_report.md"), "w").write("\n".join(L))
    eps = json.load(open(episodes)) if os.path.exists(episodes) else []
    json.dump(eps, open(os.path.join(out, "checker_experiments.json"), "w"))
    law = os.path.join(res, "laws", run + "_settled")
    if st.get("changed") and os.path.exists(os.path.join(law, "predictor.py")):
        shutil.copytree(law, os.path.join(out, "checker_law"), dirs_exist_ok=True)


if __name__ == "__main__":
    main(*sys.argv[1:5])

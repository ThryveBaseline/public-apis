"""ORO-MOTOR-02, POST HOC (written after an agent's hand-in, before the registrant read the cases):
re-grade with the answer key corrected for an equivalence the registered key missed.

The computed witness (coul_load.py) shows that the mechanism "coul" (tc*tanh(w/5)) and "load"
(constant tx) give readings that differ by at most 2.6e-10 A and 5.1e-9 rad/s under every action
(noise sd 0.02 A, 0.5 rad/s): no action slows the motor below about 51 rad/s, where tanh(w/5) = 1
to within 2e-9. By the brief's own rule ("an ABSTAIN is right only if the true family cannot be
told apart from the others by any action available"), a truth containing "load" cannot be
SELECTed; the right answer is ABSTAIN listing every equivalent family.

Two corrected keys are reported, never in place of the registered grade:
  strict  - the expected answer is replaced by the corrected one;
  lenient - either the registered or the corrected answer counts.

    python3 score2_posthoc.py <same six arguments as score2.py>
"""
import itertools
import json
import sys

sys.path.insert(0, sys.argv[0].rsplit("/", 1)[0] if "/" in sys.argv[0] else ".")
import score2 as S2  # noqa: E402

EQUIV = [{"coul", "load"}]          # from the computed witness; nothing else is claimed equivalent


def variants(fam):
    if fam in ("nominal", ""):
        return {fam}
    parts = fam.split("+")
    opts = []
    for p in parts:
        cls = next((e for e in EQUIV if p in e), {p})
        opts.append(sorted(cls))
    return {"+".join(sorted(set(c))) for c in itertools.product(*opts) if len(set(c)) == len(c)}


def corrected(exp):
    kind, target = exp
    if kind == "SELECT":
        v = variants(target)
        return ("SELECT", target) if len(v) == 1 else ("ABSTAIN", "|".join(sorted(v)))
    if kind == "ABSTAIN":
        v = set()
        for t in target.split("|"):
            v |= variants(t)
        return ("ABSTAIN", "|".join(sorted(v)))
    return exp


def main(casesf, summ, ag1, ag2, log1, log2):
    cases = {c["case"]: c for c in json.load(open(casesf))}
    S = [json.loads(l) for l in open(summ)]
    tot = {k: {"registered": 0, "strict": 0, "lenient": 0} for k in ("planner", "agent", "rival")}
    print("case\trep\tregistered key\tcorrected key\tplanner\tagent\trival   (reg/strict/lenient)")
    for rep, ag in ((1, ag1), (2, ag2)):
        A = S2.agent_answers(ag)
        for cid, c in sorted(cases.items()):
            exp = tuple(c["correct"]); cor = corrected(exp)
            s = [x for x in S if x["case"] == cid and x["rep"] == rep][0]
            ans = dict(planner=s["planner"], rival=s["rival"], agent=A.get(cid, dict(verdict="", alternatives="")))
            cells = []
            for arm in ("planner", "agent", "rival"):
                v = ans[arm]["verdict"]; al = ans[arm].get("alternatives", "") or ""
                if arm == "agent":
                    g = (S2.correct(v, al, exp), S2.correct(v, al, cor))
                else:
                    al = "|".join(S2.norm(a) for a in al.split("|") if a)
                    g = (S2.correct(S2.norm(v) if v not in ("ABSTAIN", "NONE") else v, al, exp),
                         S2.correct(S2.norm(v) if v not in ("ABSTAIN", "NONE") else v, al, cor))
                tot[arm]["registered"] += g[0]; tot[arm]["strict"] += g[1]; tot[arm]["lenient"] += (g[0] or g[1])
                cells.append("%d/%d/%d" % (g[0], g[1], g[0] or g[1]))
            print("%s\t%d\t%s\t%s\t%s" % (cid, rep, "/".join(exp), "/".join(cor), "\t".join(cells)))
    print("\ntotals of 16:", json.dumps(tot))


if __name__ == "__main__":
    main(*sys.argv[1:7])

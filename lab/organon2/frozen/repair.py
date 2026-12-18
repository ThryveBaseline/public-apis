"""Repair a delivered law with its own rivals. No language model, no world access, no new experiments.

    python3 -s -P repair.py <delivery_folder> <episodes.json> <manual.json> <out_folder> [seed]

While the audit says the delivered form is contradicted by the data (a rival fits clearly
better), adopt the best-fitting such rival as the new law and audit again, at most ROUNDS
times. Only rivals that are laws of their own are adopted: a swapped function or a bent
axis, not an added term. The last law is written to <out_folder>. Repair improves a law;
it does not restore a claim: a repaired law that the audit would grant is reported as
`unconfirmed`, because nothing but the data it was built from has tested it.
Prints one JSON line: the trail of verdicts and how far the repaired law moved outside.
"""
import json
import os
import sys
import tempfile

import numpy as np

import rival

ROUNDS = 3


def repair(folder, episodes, man, out_folder, seed=0):
    cur, trail = folder, []
    work = tempfile.mkdtemp(prefix="repair_")
    for k in range(ROUNDS + 1):
        res = rival.audit(cur, episodes, man, seed)
        adopt = res.pop("_adopt", {})
        res.pop("_terms", None), res.pop("_sd", None)
        trail.append({"round": k, "verdict": res["verdict"], "witness": res.get("witness"),
                      "rms": res.get("rms_refitted")})
        if res["verdict"] != "lack_of_fit" or k == ROUNDS:
            break
        cands = [r for r in res["rivals"] if r.get("better") and r["kind"] in ("form", "warp", "flat")
                 and (r["kind"] + ":" + r["label"]) in adopt]
        if not cands:
            break
        best = min(cands, key=lambda r: r["t"])
        law, x = adopt[best["kind"] + ":" + best["label"]]
        cur = os.path.join(work, "round%d" % (k + 1))
        rival.write_delivery(law, x, cur)
        trail[-1]["adopted"] = best["kind"] + ":" + best["label"]
    rival.write_delivery(rival.Law(open(os.path.join(cur, "predictor.py")).read(),
                                   json.load(open(os.path.join(cur, "params.json")))
                                   if os.path.exists(os.path.join(cur, "params.json")) else None, work), None, out_folder)
    final = trail[-1]["verdict"]
    if final == "grant" and cur != folder:
        final = "unconfirmed"       # a law put together here has been tested by nobody: its claim stays withdrawn
    return {"rounds": len(trail) - 1, "final_verdict": final, "trail": trail, "repaired": cur != folder}


if __name__ == "__main__":
    seed = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    cwd = os.getcwd()
    out = repair(os.path.abspath(sys.argv[1]), json.load(open(sys.argv[2])), json.load(open(sys.argv[3])),
                 os.path.abspath(sys.argv[4]), seed)
    os.chdir(cwd)
    print(json.dumps(out))

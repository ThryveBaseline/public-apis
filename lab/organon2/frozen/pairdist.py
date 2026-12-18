"""Same-kind disagreement: how far apart are two independent deliveries for one world?

    python3 -s -P pairdist.py <folder_a> <folder_b> <episodes.json> <manual.json> [seed]

Both predictors answer the same queries, built without the world: inside queries are the
recorded experiments themselves, outside queries are drawn as the bench draws them (for a
multi-step world the first half of a recorded episode is the history). The distance is the
root-mean-square difference divided by the spread of the first predictor's answers, the same
normalisation the auditor uses. Prints one JSON line.
"""
import json
import os
import sys
import tempfile

import numpy as np

import rival


def load(folder, work):
    pp = os.path.join(folder, "params.json")
    params = json.load(open(pp)) if os.path.exists(pp) else None
    return rival.Law(open(os.path.join(folder, "predictor.py")).read(), params, work)


def main(fa, fb, episodes, man, seed=0):
    rng = np.random.default_rng(seed)
    work = tempfile.mkdtemp(prefix="pair_")
    cwd = os.getcwd()
    Q = rival.queries(episodes, man)
    OQ = rival.outside_queries(Q, man, rng)
    IQ = [(q[0], q[1], q[2]) for q in Q[:200]]
    la, lb = load(fa, work), load(fb, work)
    pa_o, pa_i = rival.preds(la.predictor(), OQ), rival.preds(la.predictor(), IQ)
    pb_o, pb_i = rival.preds(lb.predictor(), OQ), rival.preds(lb.predictor(), IQ)
    os.chdir(cwd)
    if any(v is None for v in pa_o + pa_i):
        return {"error": "first predictor fails"}
    sd_ref = np.maximum(np.concatenate(pa_o + pa_i).std(axis=0), 1e-12)
    per = []
    for a, b in zip(pa_o, pb_o):
        per.append(float("inf") if b is None else float(np.mean(np.sqrt(((a - b) ** 2).mean(axis=0)) / sd_ref)))
    return {"d_out": rival.distance(pa_o, pb_o, sd_ref), "d_in": rival.distance(pa_i, pb_i, sd_ref),
            "d_out_median_query": float(np.median(per)), "d_out_max_query": float(np.max(per)), "n_out": len(OQ)}


if __name__ == "__main__":
    seed = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    print(json.dumps(main(os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]),
                          json.load(open(sys.argv[3])), json.load(open(sys.argv[4])), seed)))

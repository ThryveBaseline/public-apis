"""Put a delivered law to the lab. No language model.

    python3 -s -P settle.py <delivery_folder> <episodes.json> <manual.json> <port> <out_folder> [seed]

The audit (rival.py) compares the delivered law with its rivals on the experiments already
paid for. This program adds the step the audit cannot take: it asks the lab. Inside the lab
range it looks for the experiment on which the law and a rival predict most differently,
runs it, checks whether the law predicted it, and audits again with the new data.

  - The audit names a rival the data cannot tell from the law, or says the law's numbers
    are not pinned: the experiments are aimed at that rival.
  - A rival fits clearly better: it replaces the law (as in repair.py).
  - The audit grants: the law still has to predict a round of experiments chosen where it
    and its admitted rivals disagree most inside the lab range, and it is challenged again
    while the lab can still split it from one of them. No law is granted on its own
    fitting data. Rivals that move a switch point along the plateau it sits on are always
    among those the experiments are chosen against: that is how a threshold gets bracketed.

After each round the law as it stood before the round is scored on the new experiments. If
its squared error there is more than SURPRISE times its squared error on its own data, the
round has refuted it. The loop stops when a law that has passed its last round is granted,
when the lab's budget is spent, or after ROUNDS rounds. A grant never tested by experiment
is reported as `unconfirmed`, one that failed its last test as `refuted`. The law written to
<out_folder> is the delivered one, untouched, unless the loop adopted a rival or an experiment
refuted the law: then it is the last law held, refitted to all the data. Prints one JSON line
with the trail.
"""
import json
import os
import shutil
import sys
import tempfile

import numpy as np

import rival

ROUNDS = 6            # audits after the first one at most
SHARE = 3             # each round may spend one part in SHARE of the budget it was given
N_CAND = 600          # candidate experiments looked at for a one-step world
N_CAND_DYN = 120      # candidate second halves looked at for a multi-step world
COMMITTEE = 7         # rivals the candidates are scored against at most
GAP_MIN = 0.20        # a granted law is challenged again while the lab can still split it from a rival by this much
TOP = 0.05            # one-step worlds: experiments are drawn from this top share of candidates
SURPRISE = 4.0        # new experiments predicted this many times worse (squared error) than the law's own data refute it


def _load(folder, work):
    pj = os.path.join(folder, "params.json")
    return rival.Law(open(os.path.join(folder, "predictor.py")).read(),
                     json.load(open(pj)) if os.path.exists(pj) else None, work)


def _call(P, hu, hy, fu):
    try:
        y = np.asarray(P(hu.copy(), hy.copy(), fu.copy()), float).reshape(len(fu), -1)
        return y if np.all(np.isfinite(y)) else None
    except Exception:
        return None


def _gap(PA, PB, hu, hy, fu, sd):
    a, b = _call(PA, hu, hy, fu), _call(PB, hu, hy, fu)
    if a is None or b is None:
        return 0.0
    return float(np.sqrt(np.mean(((a - b) / sd) ** 2)))


def experiments(PA, PBs, man, lab, n_steps, sd, rng):
    """Run about n_steps steps where PA differs most from any of the rivals PBs.
    Returns the new episodes and the largest gap found."""
    T, m, p = man["horizon"], len(man["controls"]), len(man["observables"])
    lo = np.array([c["lo"] for c in man["controls"]], float)
    hi = np.array([c["hi"] for c in man["controls"]], float)
    new = []
    if T == 1:
        cand = rng.uniform(lo, hi, size=(N_CAND, m))
        edge = rng.uniform(lo, hi, size=(N_CAND // 3, m))           # some candidates on a face of the range
        for row in edge:
            j = int(rng.integers(m))
            row[j] = hi[j] if rng.random() < 0.5 else lo[j]
        cand = np.vstack([cand, edge])
        z0, z1 = np.zeros((0, m)), np.zeros((0, p))
        gaps = np.array([max(_gap(PA, PB, z0, z1, u[None, :], sd) for PB in PBs) for u in cand])
        top = np.argsort(-gaps)[:max(n_steps, int(TOP * len(cand)))]
        pick = rng.choice(top, size=n_steps, replace=len(top) < n_steps)
        for i in pick:
            if lab.remaining() < 1:
                break
            lab.reset()
            y = lab.step(cand[i])
            new.append({"u": [[float(v) for v in cand[i]]], "y": [[float(v) for v in y]]})
        return new, float(gaps.max())
    k = T // 2
    top_gap = 0.0
    for _ in range(max(1, n_steps // T)):
        if lab.remaining() < T:
            break
        lab.reset()
        first = rival._piecewise(rng, k, lo, hi)
        ys = [lab.step(u) for u in first]
        hu, hy = first, np.asarray(ys, float).reshape(k, p)
        best, best_gap = None, -1.0
        for _ in range(N_CAND_DYN):
            seq = rival._piecewise(rng, T - k, lo, hi)
            g = max(_gap(PA, PB, hu, hy, seq, sd) for PB in PBs)
            if g > best_gap:
                best, best_gap = seq, g
        top_gap = max(top_gap, best_gap)
        ys += [lab.step(u) for u in best]
        new.append({"u": [[float(v) for v in u] for u in np.vstack([first, best])],
                    "y": [[float(v) for v in y] for y in ys]})
    return new, top_gap


def settle(folder, episodes, man, lab, out_folder, seed=0):
    rng = np.random.default_rng(seed + 77)
    episodes = [dict(e) for e in episodes]
    work = tempfile.mkdtemp(prefix="settle_")
    lo = np.array([c["lo"] for c in man["controls"]], float)
    hi = np.array([c["hi"] for c in man["controls"]], float)
    z = lambda u: (np.asarray(u, float) - (lo + hi) / 2) / np.maximum((hi - lo) / 2, 1e-12)
    T = man["horizon"]
    given = lab.remaining()
    cur, trail, changed, last = folder, [], False, None
    standing = "untested"        # of the current law: untested, passed or refuted by the last experiments
    ever_refuted, adopted_any, last_gap = False, False, None
    for k in range(ROUNDS + 1):
        res = rival.audit(cur, episodes, man, seed)
        adopt, terms, sd = res.pop("_adopt", {}), res.pop("_terms", {}), res.pop("_sd", None)
        last = adopt.get("self:refit")
        w = res.get("witness") or {}
        row = {"round": k, "verdict": res["verdict"], "kind": w.get("kind"), "label": w.get("label"),
               "d_out": w.get("d_out"), "spent": given - lab.remaining(), "n_queries": res["n_queries"]}
        trail.append(row)
        v = res["verdict"]
        if v in ("no_data", "predictor_fails") or k == ROUNDS:
            break
        own = [r for r in res["rivals"] if r.get("kind") in ("form", "warp", "flat")
               and (r["kind"] + ":" + r["label"]) in adopt]
        if v == "lack_of_fit":
            cands = [r for r in own if r.get("better")]
            if not cands:
                break
            best = min(cands, key=lambda r: r["t"])
            law, x = adopt[best["kind"] + ":" + best["label"]]
            cur = os.path.join(work, "law%d" % (k + 1))
            rival.write_delivery(law, x, cur)
            row["adopted"], changed, last = best["kind"] + ":" + best["label"], True, None
            standing = "untested"
            adopted_any = adopted_any or best["kind"] != "flat"     # a moved switch point is the same form
            continue
        targets = []
        if v == "grant":
            # no law is granted on the data it was fitted to alone: it first has to predict a round of
            # experiments chosen where it and its admitted rivals disagree most inside the lab range;
            # and it is challenged again while the lab can still split it from one of them
            if standing == "passed" and (last_gap is None or last_gap <= GAP_MIN):
                break
            row["challenge"] = True
        elif w.get("kind") == "term":
            targets.append("term:" + w["label"])
        else:
            targets.append("within:max" if w.get("kind") == "within" else w["kind"] + ":" + w["label"])
        adm = [r for r in own if r.get("admitted")]
        targets += [r["kind"] + ":" + r["label"] for r in adm if r["kind"] == "flat"]
        if "within:max" in adopt:
            targets.append("within:max")
        targets += [r["kind"] + ":" + r["label"] for r in sorted(adm, key=lambda r: -r["d_out"]) if r["kind"] != "flat"]
        targets = list(dict.fromkeys(targets))[:COMMITTEE]
        if not targets or lab.remaining() < T:
            break
        base, xs = adopt["self:refit"]
        a_dir = os.path.join(work, "a%d" % k)
        rival.write_delivery(base, xs, a_dir)
        PA = _load(a_dir, work).predictor()
        PBs = []
        for j, target in enumerate(targets):
            if target.startswith("term:"):
                fn, c, bm = terms[target[5:]]
                PBs.append(lambda hu, hy, fu, PA=PA, fn=fn, c=c, bm=bm: (
                    np.asarray(PA(hu, hy, fu), float).reshape(len(fu), -1) + (c * (fn(z(fu)) - bm))[:, None] * sd))
            elif target in adopt:
                law, x = adopt[target]
                b_dir = os.path.join(work, "b%d_%d" % (k, j))
                rival.write_delivery(law, x, b_dir)
                PBs.append(_load(b_dir, work).predictor())
        if not PBs:
            break
        n_steps = min(lab.remaining(), max(T, -(-given // SHARE)))
        new, last_gap = experiments(PA, PBs, man, lab, n_steps, sd, rng)
        if not new:
            break
        row["gap"] = round(last_gap, 3)
        # did the law, as fitted before these experiments, predict them about as well as its own data?
        fresh = np.concatenate(rival.residuals(PA, rival.queries(new, man), sd))
        ratio = float(np.mean(fresh ** 2) / max(res["rms_refitted"] ** 2, 1e-12))
        row["experiments"], row["surprise"] = sum(len(e["u"]) for e in new), round(ratio, 2)
        standing = "refuted" if ratio > SURPRISE else "passed"
        ever_refuted = ever_refuted or standing == "refuted"
        episodes += new
        cur, changed = a_dir, True
    # the law handed back: the last law held, refitted to all the data, but only where the loop had
    # a quarrel with the delivered one (it adopted a rival or an experiment refuted the law).
    # A law it found no fault with goes back exactly as it was delivered.
    changed = bool(ever_refuted or any(t.get("adopted") for t in trail)) and last is not None
    if changed:
        rival.write_delivery(last[0], last[1], out_folder)
    else:
        os.makedirs(out_folder, exist_ok=True)
        for f in ("predictor.py", "params.json"):
            if os.path.exists(os.path.join(folder, f)):
                shutil.copy(os.path.join(folder, f), os.path.join(out_folder, f))
    final = trail[-1]["verdict"]
    if final == "grant" and standing != "passed":
        final = "refuted" if standing == "refuted" else "unconfirmed"
    return {"final_verdict": final, "standing": standing, "ever_refuted": ever_refuted, "adopted": adopted_any,
            "rounds": len(trail) - 1, "spent": given - lab.remaining(), "given": given, "changed": changed,
            "trail": trail}


if __name__ == "__main__":
    sys.path.insert(0, os.environ.get("ORGANON_REPO", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "organon")))
    from client import Lab
    seed = int(sys.argv[6]) if len(sys.argv) > 6 else 0
    cwd = os.getcwd()
    out = settle(os.path.abspath(sys.argv[1]), json.load(open(sys.argv[2])), json.load(open(sys.argv[3])),
                 Lab(int(sys.argv[4])), os.path.abspath(sys.argv[5]), seed)
    os.chdir(cwd)
    print(json.dumps(out))

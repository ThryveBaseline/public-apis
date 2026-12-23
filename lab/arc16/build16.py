"""ARC-16 predictions. Nothing is trained.

python3 -s build16.py <n> <scratch> <out.npz> <blind folder or -> <seed LAWS> <seed LAB> <seed BLIND>

The setting is the previous experiment's (`../arc15/build15.py`, whose stream maker is used unchanged): a stream is a
fleet of n systems read in order; every system has 8 noisy training points in its own window and is asked for 10 points
inside the window and 10 outside it. Each stream is read in two window modes: `shared` (every system measured in the same
window) and `spread` (a window per system). Three kinds in every stream are laws inside the language; the other kinds
add one term the language lacks. The lab's own terms have constants drawn from <seed LAWS> (`lab_laws`):

  NONE       nothing else
  COVER      four terms whose argument is a difference or a ratio of two inputs
  SINGLE     four terms whose argument is one input
  COMPOSITE  four terms whose argument takes three inputs, or a sum, or that carry a multiplier
  BEYOND     four terms that are no function of one argument of the tool's grammar
  COVERlo, COVERhi   COVER at 0.03 and 0.3 noise (all others: 0.1)
  BLINDa...  the quantities of the blind authors (skipped when no folder is given), by cohort (cohorts.json in their folder),
             each cohort split into the fewest streams of at most six quantities, of sizes as equal as possible

Arms:
  BASE    tool15 with no way to grow
  INV     tool15 as registered: terms adopted from its menu of formulas
  INV24   the same with the first screen at 24 families (the intervention of that experiment's post-hoc 3)
  GIVEN   tool15 with the right terms present from the start (the lab's streams only)
  LEARN   tool16: curves learned from the fleet, no menu
  NAME    LEARN, and the curves named from the menu
  ALL     NAME together with the menu search of INV24
  LNULL   LEARN with the rows of every system shuffled against its responses
  ORC     told each system's exact form
Every (stream, mode, arm) is a part of its own, seeded on its own and written to <scratch>/parts as it finishes; a part
that is already there is not computed again."""
import hashlib
import json
import multiprocessing as mp
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "arc15"))
import build15 as B  # noqa: E402
import tool15 as T  # noqa: E402
import tool16 as L  # noqa: E402

NTR, NTE = B.NTR, B.NTE
ARMS = ["ALL", "INV24", "INV", "NAME", "LEARN", "LNULL", "BASE", "GIVEN", "ORC"]
MODES = B.MODES


def lab_laws(seed):
    """the lab's terms, as (name, function of x1, x2, x3, a, None): constants drawn here, the same for every system of a stream"""
    r = np.random.default_rng(seed); U = r.uniform
    t1, t2, c3, w3, k4 = U(0.8, 2.5), U(1.5, 3.5), U(-0.5, 0.5), U(0.2, 0.5), U(0.7, 1.4)
    t5, t6, c7, w7, k8, t8, p8 = U(2.0, 4.0), U(-1.5, -0.5), U(1.2, 2.3), U(0.25, 0.5), U(0.3, 0.8), U(2.0, 3.5), U(0.0, np.pi)
    s9, c10, w10, w11, t12 = U(1.0, 3.0), U(1.5, 2.5), U(0.2, 0.4), U(0.5, 0.9), U(0.5, 3.0)
    k13, t14, k15, k16 = U(0.2, 0.5), U(1.5, 2.5), U(0.5, 2.0), U(0.5, 1.5)
    laws = {
        "COVER": [("exp_ratio", lambda x1, x2, x3, a: np.exp(-t1 * x1 / x2), f"exp(-{t1:.4g}*x1/x2)"),
                  ("sin_diff", lambda x1, x2, x3, a: np.sin(t2 * (x2 - x3)), f"sin({t2:.4g}*(x2-x3))"),
                  ("lorentz_diff", lambda x1, x2, x3, a: 1 / (1 + ((x1 - x3 - c3) / w3) ** 2), f"1/(1+((x1-x3-({c3:.4g}))/{w3:.4g})^2)"),
                  ("hill4_ratio", lambda x1, x2, x3, a: (x2 / x3) ** 4 / (k4 ** 4 + (x2 / x3) ** 4), f"(x2/x3)^4/({k4:.4g}^4+(x2/x3)^4)")],
        "SINGLE": [("cos_x1", lambda x1, x2, x3, a: np.cos(t5 * x1), f"cos({t5:.4g}*x1)"),
                   ("pow_x3", lambda x1, x2, x3, a: x3 ** t6, f"x3^({t6:.4g})"),
                   ("bump_x2", lambda x1, x2, x3, a: np.exp(-((x2 - c7) / w7) ** 2), f"exp(-((x2-{c7:.4g})/{w7:.4g})^2)"),
                   ("ringdown_x3", lambda x1, x2, x3, a: np.exp(-k8 * x3) * np.sin(t8 * x3 + p8), f"exp(-{k8:.4g}*x3)*sin({t8:.4g}*x3+{p8:.4g})")],
        "COMPOSITE": [("gamma_triple", lambda x1, x2, x3, a: (x1 * x2 / x3) * np.exp(-(x1 * x2 / x3) / s9), f"v*exp(-v/{s9:.4g}), v=x1*x2/x3"),
                      ("step_sumdiff", lambda x1, x2, x3, a: 1 / (1 + np.exp(-(x1 + x2 - x3 - c10) / w10)), f"1/(1+exp(-(x1+x2-x3-{c10:.4g})/{w10:.4g}))"),
                      ("x2_gauss_diff", lambda x1, x2, x3, a: x2 * np.exp(-((x1 - x3) / w11) ** 2), f"x2*exp(-((x1-x3)/{w11:.4g})^2)"),
                      ("sat_sum", lambda x1, x2, x3, a: (x1 + x3) / (t12 + x1 + x3), f"(x1+x3)/({t12:.4g}+x1+x3)")],
        "BEYOND": [("exp_x1x2sq", lambda x1, x2, x3, a: np.exp(-k13 * x1 * x2 ** 2), f"exp(-{k13:.4g}*x1*x2^2)"),
                   ("decay_times_wave", lambda x1, x2, x3, a: np.exp(-x1) * np.sin(t14 * x2), f"exp(-x1)*sin({t14:.4g}*x2)"),
                   ("inv_mixed", lambda x1, x2, x3, a: 1 / (x1 + k15 * x2 * x3), f"1/(x1+{k15:.4g}*x2*x3)"),
                   ("tanh_mixed", lambda x1, x2, x3, a: np.tanh(k16 * (x1 * x2 - x3)), f"tanh({k16:.4g}*(x1*x2-x3))")]}
    return laws


def lab_kind(nm, fn):
    raw = B.blind_raw(fn, 0.0)
    return {"name": nm, "maker": (lambda rr: raw), "given": ("term", raw), "cls": "lab"}


def streams(blind, seeds):
    """every stream: name, kinds, noise, seed"""
    laws = lab_laws(seeds[0]); s = seeds[1]; out = [("NONE", [], 0.1, s)]
    out += [(nm, [lab_kind(k[0], k[1]) for k in laws[nm]], 0.1, s + 1 + i) for i, nm in enumerate(["COVER", "SINGLE", "COMPOSITE", "BEYOND"])]
    out += [("COVERlo", [lab_kind(k[0], k[1]) for k in laws["COVER"]], 0.03, s + 5), ("COVERhi", [lab_kind(k[0], k[1]) for k in laws["COVER"]], 0.3, s + 6)]
    if blind is not None:
        kept, _ = B.vet_blind(B.load_blind(blind))
        for b, (cname, ks) in enumerate(B.blind_streams(blind, kept)):
            out.append((f"BLIND{'abcdefghijkl'[b]}", [dict(B.blind_kind(*k), cohort=cname) for k in ks], 0.1, seeds[2] + b))
    return [(nm, [dict(k, maker=None, given=None, cls="language") for k in B.L3] + [dict(k, sizes=[0, 1, 2]) for k in kinds], sig, seed) for nm, kinds, sig, seed in out]


def quantities(blind, seeds):
    """every kind that adds a term, as (stream, kind, function of x1, x2, x3, a, dial, formula as text or None): what the class table is computed from"""
    laws = lab_laws(seeds[0]); out = []
    for nm in ["COVER", "SINGLE", "COMPOSITE", "BEYOND"]:
        out += [(nm, k[0], k[1], None, k[2]) for k in laws[nm]]
    if blind is not None:
        kept, _ = B.vet_blind(B.load_blind(blind))
        for b, (cname, ks) in enumerate(B.blind_streams(blind, kept)):
            out += [(f"BLIND{'abcdefghijkl'[b]}", k[0], k[1], k[2], None) for k in ks]
    return out


def describe(ss, n, seeds, blind):
    meta = {"n": n, "seeds": seeds, "modes": MODES, "ntr": NTR, "nte": NTE, "arms": ARMS,
            "streams": [{"name": s[0], "sigma": s[2], "seed": s[3], "kinds": [k["name"] for k in s[1]], "cls": [k["cls"] for k in s[1]],
                         "cohort": next((k["cohort"] for k in s[1] if "cohort" in k), None)} for s in ss],
            "lab_formulas": {k[0]: k[2] for v in lab_laws(seeds[0]).values() for k in v}}
    if blind is not None:
        kept, dropped = B.vet_blind(B.load_blind(blind)); meta["blind_kept"] = [k[0] for k in kept]; meta["blind_dropped"] = [k[0] for k in dropped]
    return meta


def make(stream, mode, n):
    nm, kinds, sig, seed = stream; rng = np.random.default_rng([seed, MODES.index(mode)])
    return T.make_stream([(k["name"], k["maker"], k["sizes"]) for k in kinds], n, NTR, NTE, sig, rng, mode)


def given_classes(kinds):
    return [("term", k["name"], [(k["name"], T.vet(k["given"][1])[0])]) for k in kinds if k["given"] is not None]


_STATE = {}


def state(blind, seeds):
    key = (blind, tuple(seeds))
    if key not in _STATE:
        fams, nraw = T.build(); _STATE[key] = (fams, nraw, streams(blind, seeds))
    return _STATE[key]


def tool_seed(seed):
    """the tool's own generator (its shuffles). Not the stream's: a stream is drawn from [seed, mode], and a generator seeded
    with the bare seed would replay the draws of the first mode."""
    return [seed, 16]


def tag(n, blind, seeds):
    """what a stored part was computed from: the code, the authors' files, the length and the seeds"""
    files = [os.path.join(HERE, "..", "arc15", f) for f in ("tool15.py", "build15.py")] + [os.path.join(HERE, f) for f in ("tool16.py", "build16.py")]
    files += sorted(os.path.join(blind, f) for f in os.listdir(blind) if f.endswith(".py") or f == "cohorts.json") if blind is not None else []
    h = hashlib.sha256(repr((n, list(seeds))).encode())
    for f in files:
        h.update(open(f, "rb").read())
    return h.hexdigest()[:16]


def new_tool(arm, fams, sig, seed, kinds):
    seed = tool_seed(seed)
    if arm in ("BASE", "INV", "INV24", "GIVEN"):
        cfg = {"BASE": dict(invent=False), "INV": dict(), "INV24": dict(short=24), "GIVEN": dict(invent=False, given=given_classes(kinds))}[arm]
        return T.Tool(fams, sig, seed=seed, **cfg)
    cfg = {"LEARN": dict(invent=False), "NAME": dict(invent=False, recognise=True), "ALL": dict(invent=True, short=24, recognise=True), "LNULL": dict(invent=False, lnull=True)}[arm]
    return L.Tool16(fams, sig, seed=seed, **cfg)


def part(args):
    n, scratch, blind, seeds, sname, mode, arm = args; path = os.path.join(scratch, "parts", f"{sname}_{mode}_{arm}.npz"); tg = tag(n, blind, seeds)
    if os.path.exists(path) and str(np.load(path)["tag"]) == tg:  # a part is reused only if it was computed from this code, these authors' files, this length and these seeds
        return path
    fams, _, ss = state(blind, seeds); stream = [s for s in ss if s[0] == sname][0]; nm, kinds, sig, seed = stream; st = make(stream, mode, n); t0 = time.time()
    if arm == "ORC":
        out = {"mu": T.oracle(st, sig), "kind": st["kind"], "clean": np.concatenate([st["yin"], st["yout"]], 1), "names": json.dumps(st["names"]), "cls": json.dumps([k["cls"] for k in kinds])}
    else:
        tool = new_tool(arm, fams, sig, seed, kinds); mu, lp, wad, top = T.run(tool, st)
        mem = [(j, m[0], m[1]) for j, t in enumerate(tool.terms) for m in t["members"]] if arm != "GIVEN" else []  # every adopted member, on the reference points
        terms = []
        for t in tool.terms:
            d = {"kind": t["kind"], "name": t["name"], "members": [m[0] for m in t["members"]], "prior": [round(float(p), 4) for p in t["prior"] / t["prior"].sum()]}
            if "learned" in t:
                le = t["learned"]; bs = tool.bases[le["hyp"]]
                d["learned"] = {"hypothesis": bs["name"], "argument": L.ARGS[le["hyp"][0]][0], "multiplier": L.MULT[le["hyp"][1]][0], "units": "log" if any(c in L.ARGS[le["hyp"][0]][0] for c in "*/") else "linear", "curve": le["curve"], "named": bool(le["named"]), "formula": le.get("formula") if le["named"] else None, "crossfitted": le.get("cf"),
                                "at": le["at"], "knots": [float(v) for v in bs["knots"]], "values": [float(v) for v in le["a"]]}
            terms.append(d)
        curves = [(j, t["learned"]["raw"]) for j, t in enumerate(tool.terms) if "learned" in t]  # the bare curves (with their multipliers), whether named or not
        out = {"mu": mu.astype(np.float32), "lp": lp.astype(np.float32), "wad": wad.astype(np.float32), "top": top, "log": json.dumps(tool.log), "llog": json.dumps(getattr(tool, "llog", [])), "terms": json.dumps(terms),
               "memnames": json.dumps([[j, nm_] for j, nm_, _ in mem]), "memvals": np.stack([g(T.REF) for _, _, g in mem]).astype(np.float32) if mem else np.zeros((0, len(T.REF)), np.float32),
               "curveof": np.array([j for j, _ in curves], int), "curvevals": np.stack([g(T.REF) for _, g in curves]).astype(np.float32) if curves else np.zeros((0, len(T.REF)), np.float32),
               "threshold": tool.T, "shares": tool.cls / tool.cls.sum()}
    out["sec"] = time.time() - t0; out["tag"] = tg; os.makedirs(os.path.dirname(path), exist_ok=True); np.savez(path + ".tmp.npz", **out); os.replace(path + ".tmp.npz", path)
    print(f"{sname:<9} {mode:<6} {arm:<5} {out['sec']:7.1f} s" + (f"  terms {[t['name'] for t in json.loads(str(out['terms']))]}" if arm not in ("ORC", "BASE", "GIVEN") else ""), flush=True)
    return path


if __name__ == "__main__":
    n, scratch, outp, blind = int(sys.argv[1]), sys.argv[2], sys.argv[3], (None if sys.argv[4] == "-" else sys.argv[4]); seeds = [int(a) for a in sys.argv[5:8]]; t0 = time.time()
    fams, nraw, ss = state(blind, seeds); only = os.environ.get("ARC16_ONLY")  # development only: a comma-separated list of streams
    ss = [s for s in ss if only is None or s[0] in only.split(",")]; print(f"{len(fams)} families in the menu; {len(L.HYPS)} hypotheses of the learner; {len(ss)} streams of {n} systems", flush=True)
    for nm, kinds, sig, seed in ss:
        print(f"  {nm:<9} noise {sig}  seed {seed}  kinds {[k['name'] for k in kinds[3:]]}", flush=True)
    order = ["ORC", "BASE", "NAME", "LEARN", "ALL", "LNULL", "INV24", "INV", "GIVEN"]  # the order of computing only: every part is seeded on its own
    tasks = [(n, scratch, blind, seeds, s[0], mode, arm) for arm in order for s in ss for mode in MODES if not (arm == "GIVEN" and not any(k["given"] for k in s[1]))]
    with mp.get_context("fork").Pool(int(os.environ.get("ARC16_WORKERS", "4"))) as pool:
        paths = list(pool.imap_unordered(part, tasks, chunksize=1))
    out = {}
    for p in sorted(paths):
        z = np.load(p); key = os.path.basename(p)[:-4]
        for k in z.files:
            if k != "tag":
                out[f"{key}/{k}"] = z[k]
    np.savez(outp, meta=json.dumps(dict(describe(ss, n, seeds, blind), tag=tag(n, blind, seeds))), **out); print(f"saved {outp}; {time.time() - t0:.0f} s", flush=True)

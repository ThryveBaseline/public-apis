"""ARC-15 predictions. Nothing is trained.

python3 -s build15.py <n> <scratch> <out.npz> <blind folder or -> <seed INSIDE> <BROAD> <DIAL> <CONST> <PLANT> <NOISE> <AMBIG> <BLIND>

A stream is a fleet of n systems read in order. Every system has 8 noisy training points in its own window and is asked
for 10 points inside the window and 10 points outside it (every coordinate outside the window, inside the box). Each
stream is read in two window modes: `shared` (every system measured in the same window; "outside" is seen by no system)
and `spread` (a window per system; "outside" is seen by other systems). Three kinds in every stream are laws inside the
language (one, two or three library features); the other kinds add a term the language lacks:

  INSIDE   nothing else
  BROAD    three terms without a dial, and one quantity outside the candidates
  DIAL     three families whose dial is drawn afresh for each system
  CONST    three terms whose dial is one number for the fleet, off the search grid
  PLANT1-3 two terms and two families drawn at random from the candidates (terms with a random dial)
  NOISElo, NOISEhi   CONST at 0.03 and 0.3 noise (all others: 0.1)
  AMBIG1-2 four terms drawn at random from the candidates that have a twin: another candidate, of another family, that agrees
           with the term inside the shared window (0.995 of its remainder once the library is taken out) and not on the box (at most 0.9)
  BLINDa... the quantities of the blind authors, six to a stream (skipped when no folder is given)

Arms: BASE (no invention), INV, NULL (candidates shuffled), BIG (no pooling), GIVEN (the right classes from the start;
not on BLIND), and the oracle (told each system's exact form and dial). Every (stream, mode, arm) is a part of its own,
seeded on its own and written to <scratch>/parts as it finishes; a part that is already there is not computed again."""
import json
import math
import multiprocessing as mp
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tool15 as T  # noqa: E402

NTR, NTE = 8, 10
ARMS = ["BASE", "INV", "NULL", "BIG", "GIVEN"]
MODES = ["shared", "spread"]
x1, x2, x3 = (lambda x: x[..., 0]), (lambda x: x[..., 1]), (lambda x: x[..., 2])
L3 = [{"name": "lang1", "sizes": [1]}, {"name": "lang2", "sizes": [2]}, {"name": "lang3", "sizes": [3]}]


def loguni(r, lo, hi):
    return math.exp(r.uniform(math.log(lo), math.log(hi)))


def famdial(fam, r):
    """a dial drawn across the range of a family's grid, and the raw term it gives"""
    g = fam["grid"]; t = loguni(r, g[0], g[-1]) if fam["log"] else r.uniform(g[0], g[-1])
    return t, fam["make"](t)


def planted(fams, seed):
    """two terms and two families drawn at random from the candidates"""
    r = np.random.default_rng(seed); dials = [f for f in fams if len(f["members"]) >= 2]; out = []
    while len(out) < 2:
        fam = fams[r.integers(len(fams))]
        if len(fam["grid"]) > 1:
            t, raw = famdial(fam, r); nm = fam["fmt"].replace("{t}", f"{t:.4g}")
        else:
            raw = fam["make"](None); nm = fam["name"]
        if T.vet(raw) is not None and all(nm != k["name"][2:] for k in out):
            out.append({"name": "t:" + nm, "maker": (lambda raw: lambda rr: raw)(raw), "given": ("term", raw), "cls": "term"})
    while len(out) < 4:
        fam = dials[r.integers(len(dials))]
        if all(fam["name"] != k["name"][2:] for k in out):
            def maker(rr, fam=fam):
                while True:
                    t, raw = famdial(fam, rr)
                    if T.vet(raw) is not None:
                        return raw
            out.append({"name": "f:" + fam["name"], "maker": maker, "given": ("family", fam["name"]), "cls": "family"})
    return out


def remainders(V, Q, sel):
    """rows of V on the selected reference points, standardised, with the library taken out: unit remainders, and the share of each row that is remainder"""
    Z = V[:, sel]; Z = (Z - Z.mean(1, keepdims=True)) / Z.std(1, keepdims=True); R = Z - (Z @ Q) @ Q.T; n = np.linalg.norm(R, axis=1, keepdims=True)
    return R / n, n[:, 0] / math.sqrt(Z.shape[1])


def ambiguous(fams, seed, k=4, win=0.995, box=0.9, share=0.2):
    """k candidate terms with a twin, from different families and not twins of one another"""
    mem = [(fi, nm, g) for fi, f in enumerate(fams) for nm, g, _ in f["members"]]; V = np.stack([g(T.REF) for _, _, g in mem]); fid = np.array([m[0] for m in mem])
    Rb, sb = remainders(V, T._Q, slice(None)); Rw, _ = remainders(V, T._QL, T.INLAB); Gb = (Rb @ Rb.T) ** 2; Gw = (Rw @ Rw.T) ** 2
    tw = (Gw >= win) & (Gb <= box) & (fid[:, None] != fid[None, :]); ok = np.where(tw.any(1) & (sb >= share))[0]; r = np.random.default_rng(seed); out = []; used = []
    for i in r.permutation(ok):
        if all(fid[i] != fid[j] and Gw[i, j] < 0.99 for j in used):
            j = np.where(tw[i])[0]; j = int(j[np.argmin(Gb[i, j])]); used.append(int(i)); g = mem[i][2]
            out.append({"name": "a:" + mem[i][1], "maker": (lambda g: lambda rr: g)(g), "given": ("term", g), "cls": "term", "twin": (mem[j][1], round(float(Gw[i, j]), 4), round(float(Gb[i, j]), 3))})
        if len(out) == k:
            break
    return out


def load_blind(folder):
    """the blind authors' quantities in order of author and position: (name, function of x1, x2, x3, a, dial)"""
    import importlib.util
    out = []; n = 1
    while os.path.exists(os.path.join(folder, f"author{n}.py")):
        spec = importlib.util.spec_from_file_location(f"arc15_author{n}", os.path.join(folder, f"author{n}.py")); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        for j, (nm, fn, dial) in enumerate(mod.LAWS):
            out.append((f"b{n}{j + 1}_{nm}", fn, dial))
        n += 1
    return out


def blind_raw(fn, a):
    return lambda x: fn(x[..., 0], x[..., 1], x[..., 2], a) + 0.0 * x[..., 0]


def blind_dials(dial, k=7):
    """dial values that stand for a blind quantity: the fixed one, or k across its range"""
    return [0.0] if dial is None else [float(dial)] if not isinstance(dial, (tuple, list)) else [float(v) for v in np.linspace(dial[0], dial[1], k)]


def vet_blind(laws):
    """keeps a quantity when it is finite and not explained by the library at every dial tried, and differs from every quantity kept before it"""
    kept = []; dropped = []
    for nm, fn, dial in laws:
        ok = all(T.vet(blind_raw(fn, a)) is not None for a in blind_dials(dial)); mid = blind_dials(dial)[len(blind_dials(dial)) // 2]
        if ok:
            fake = [{"members": [(k[0], T.vet(blind_raw(k[1], a))[0]) for a in blind_dials(k[2])]} for k in kept]
            if fake and T.rightness(fake, blind_raw(fn, mid))[0] > 0.9999:
                ok = False
        (kept if ok else dropped).append((nm, fn, dial))
    return kept, dropped


def blind_kind(nm, fn, dial):
    if isinstance(dial, (tuple, list)):
        def maker(rr):
            return blind_raw(fn, rr.uniform(dial[0], dial[1]))
    else:
        raw = blind_raw(fn, 0.0 if dial is None else float(dial))
        def maker(rr):
            return raw
    return {"name": nm, "maker": maker, "given": None, "cls": "blind"}


def streams(fams, blind, seeds):
    """every stream: name, kinds, noise, seed"""
    s = dict(zip(["INSIDE", "BROAD", "DIAL", "CONST", "PLANT", "NOISE", "AMBIG", "BLIND"], seeds)); fam = {f["name"]: f for f in fams}
    fx = lambda nm, raw: {"name": nm, "maker": (lambda rr: raw), "given": ("term", raw), "cls": "term"}
    dl = lambda nm, fname, lo, hi, log: {"name": nm, "maker": (lambda rr: fam[fname]["make"](loguni(rr, lo, hi) if log else rr.uniform(lo, hi))), "given": ("family", fname), "cls": "family"}
    const = [fx("exp-1.7", lambda x: np.exp(-1.7 * x1(x))), fx("pow-0.4", lambda x: x2(x) ** 0.4), fx("sin-3.3", lambda x: np.sin(3.3 * x3(x)))]
    out = [("INSIDE", [], 0.1, s["INSIDE"]),
           ("BROAD", [fx("inv", lambda x: 1 / x1(x)), fx("ratio", lambda x: x1(x) / x2(x)), fx("expo", lambda x: x2(x) * np.exp(-x1(x))),
                      {"name": "smooth*", "maker": (lambda rr: (lambda x: 1 / (x1(x) + x2(x) + x3(x)))), "given": None, "cls": "beyond"}], 0.1, s["BROAD"]),
           ("DIAL", [dl("exp-dial", "exp(-t*x1)", 0.4, 2.5, True), dl("pow-dial", "x2^t", -1.8, -0.3, False), dl("sat-dial", "x3/(t+x3)", 0.3, 2.5, True)], 0.1, s["DIAL"]),
           ("CONST", const, 0.1, s["CONST"])]
    out += [(f"PLANT{k + 1}", planted(fams, s["PLANT"] + k), 0.1, s["PLANT"] + 10 + k) for k in range(3)]
    out += [("NOISElo", const, 0.03, s["NOISE"]), ("NOISEhi", const, 0.3, s["NOISE"] + 1)]
    out += [(f"AMBIG{k + 1}", ambiguous(fams, s["AMBIG"] + k), 0.1, s["AMBIG"] + 10 + k) for k in range(2)]
    if blind is not None:
        kept, _ = vet_blind(load_blind(blind))
        for b in range(0, len(kept), 6):
            out.append((f"BLIND{'abcdefgh'[b // 6]}", [blind_kind(*k) for k in kept[b:b + 6]], 0.1, s["BLIND"] + b // 6))
    return [(nm, [dict(k, maker=None, given=None, cls="language") for k in L3] + [dict(k, sizes=[0, 1, 2]) for k in kinds], sig, seed) for nm, kinds, sig, seed in out]


def make(stream, mode, n):
    nm, kinds, sig, seed = stream; rng = np.random.default_rng([seed, MODES.index(mode)])
    return T.make_stream([(k["name"], k["maker"], k["sizes"]) for k in kinds], n, NTR, NTE, sig, rng, mode)


def given_classes(fams, kinds):
    fam = {f["name"]: f for f in fams}; out = []
    for k in kinds:
        if k["given"] is not None and k["given"][0] == "term":
            out.append(("term", k["name"], [(k["name"], T.vet(k["given"][1])[0])]))
        elif k["given"] is not None:
            out.append(("family", k["name"], T.fine(fam[k["given"][1]])))
    return out


def part(args):
    n, scratch, blind, seeds, sname, mode, arm = args; path = os.path.join(scratch, "parts", f"{sname}_{mode}_{arm}.npz")
    if os.path.exists(path):
        return path
    fams, _ = T.build(); stream = [s for s in streams(fams, blind, seeds) if s[0] == sname][0]; nm, kinds, sig, seed = stream; st = make(stream, mode, n); t0 = time.time()
    if arm == "ORC":
        out = {"mu": T.oracle(st, sig), "kind": st["kind"], "clean": np.concatenate([st["yin"], st["yout"]], 1), "names": json.dumps(st["names"]), "cls": json.dumps([k["cls"] for k in kinds])}
    else:
        cfg = {"BASE": dict(invent=False), "INV": dict(), "NULL": dict(null=True), "BIG": dict(invent=False, big=3), "GIVEN": dict(invent=False, given=given_classes(fams, kinds))}[arm]
        tool = T.Tool(fams, sig, seed=seed, **cfg); mu, lp, wad, top = T.run(tool, st); right = {}
        if arm == "INV":  # how much of each kind's true term the best adopted member explains: (on the box, in the shared window, member)
            for k in kinds:
                if k["maker"] is not None:
                    rr = np.random.default_rng([seed, 99]); right[k["name"]] = [T.rightness(tool, k["maker"](rr)) for _ in range(5 if k["cls"] in ("family", "blind") else 1)]
        terms = [{"kind": t["kind"], "name": t["name"], "members": [m[0] for m in t["members"]], "prior": [round(float(p), 4) for p in t["prior"] / t["prior"].sum()]} for t in tool.terms if t["kind"] != "big"]
        out = {"mu": mu.astype(np.float32), "lp": lp.astype(np.float32), "wad": wad.astype(np.float32), "top": top, "log": json.dumps(tool.log), "terms": json.dumps(terms), "right": json.dumps(right),
               "threshold": tool.T, "shares": tool.cls / tool.cls.sum()}
    out["sec"] = time.time() - t0; os.makedirs(os.path.dirname(path), exist_ok=True); np.savez(path + ".tmp.npz", **out); os.replace(path + ".tmp.npz", path)
    print(f"{sname:<8} {mode:<6} {arm:<5} {out['sec']:7.1f} s" + (f"  adopted {[(t['kind'], t['name']) for t in json.loads(str(out['terms']))]}" if arm in ("INV", "NULL") else ""), flush=True)
    return path


if __name__ == "__main__":
    n, scratch, outp, blind = int(sys.argv[1]), sys.argv[2], sys.argv[3], (None if sys.argv[4] == "-" else sys.argv[4]); seeds = [int(a) for a in sys.argv[5:13]]; t0 = time.time()
    fams, nraw = T.build(); ss = streams(fams, blind, seeds); only = os.environ.get("ARC15_ONLY")  # development only: a comma-separated list of streams
    ss = [s for s in ss if only is None or s[0] in only.split(",")]; print(f"{nraw} raw members, {len(fams)} families, {sum(len(f['members']) for f in fams)} members; {len(ss)} streams of {n} systems", flush=True)
    for nm, kinds, sig, seed in ss:
        print(f"  {nm:<8} noise {sig}  seed {seed}  kinds {[k['name'] for k in kinds[3:]]}", flush=True)
    tasks = [(n, scratch, blind, seeds, s[0], mode, arm) for arm in ["INV", "NULL", "BIG", "BASE", "GIVEN", "ORC"] for s in ss for mode in MODES
             if not (arm == "GIVEN" and not any(k["given"] for k in s[1]))]
    with mp.Pool(int(os.environ.get("ARC15_WORKERS", "3"))) as pool:
        paths = list(pool.imap_unordered(part, tasks, chunksize=1))
    out = {}
    for p in sorted(paths):
        z = np.load(p); key = os.path.basename(p)[:-4]
        for k in z.files:
            out[f"{key}/{k}"] = z[k]
    meta = {"n": n, "seeds": seeds, "streams": [{"name": s[0], "sigma": s[2], "seed": s[3], "kinds": [k["name"] for k in s[1]], "cls": [k["cls"] for k in s[1]], "twins": {k["name"]: k["twin"] for k in s[1] if "twin" in k}} for s in ss], "modes": MODES, "ntr": NTR, "nte": NTE}
    if blind is not None:
        kept, dropped = vet_blind(load_blind(blind)); meta["blind_kept"] = [k[0] for k in kept]; meta["blind_dropped"] = [k[0] for k in dropped]
    np.savez(outp, meta=json.dumps(meta), **out); print(f"saved {outp}; {time.time() - t0:.0f} s", flush=True)

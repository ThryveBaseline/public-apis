"""The restart path of pool18.py: the file itself (work/add_code/arc18, a copy of after/arc18 with the same hashes) run on
made-up panels, with two stand-ins: the fetch (curl) copies a file from a local folder, and the harness (real18.main)
reads the data with the true reader and writes, after a pause, a record of the true shape with numbers that depend only
on the data file and the columns. So this tests pool18.py's own logic (what is read, skipped, dropped, recorded), not
the harness.

usage: add_resume.py <audit folder> s1 s2 s3 s4 s5 s6 s7 s8 s9   (any of them)
       add_resume.py <audit folder> child <folder> <flags as json>   (one start; used by the scenarios)"""
import sys, os, json, time, hashlib, signal, subprocess, shutil, csv
sys.dont_write_bytecode = True
B = sys.argv[1]; W = os.path.join(B, "work", "fin_tmp"); CODE = os.path.join(B, "work", "fin_code", "arc18"); INDEX = os.path.join(W, "index")
HEAD = ["order", "chooser", "package", "item", "id", "t", "inputs", "y"]


# ---------------------------------------------------------------- one start of pool18.main, with the two stand-ins
def child(folder, flags):
    sys.path.insert(0, CODE)
    import pool18
    real_run = subprocess.run

    def fake_curl(args, **kw):
        o = args[args.index("-o") + 1]; pkg, item = args[-1].split("/csv/")[1][:-4].split("/"); name = f"{pkg}/{item}"; src = os.path.join(INDEX, pkg, item + ".csv")
        open(os.path.join(folder, "fetches.txt"), "a").write(f"{name} -> {os.path.basename(o)}\n")
        if name in flags.get("fail_fetch", []) or not os.path.exists(src):
            return subprocess.CompletedProcess(args, 22, "", "curl: (22) The requested URL returned error: 404")
        data = open(src, "rb").read()
        if name == flags.get("hang_fetch"):
            f = open(o, "wb"); f.write(data[:len(data) // 2]); f.flush(); open(os.path.join(folder, "marker"), "w").close(); time.sleep(600)
        open(o, "wb").write(data)
        return subprocess.CompletedProcess(args, 0, "", "")
    pool18.subprocess.run = fake_curl; R = pool18.real18

    def stand_in(path, idc, oc, xcs, yc, out, name=None, forms=None):
        subj = R.load(path, idc, oc, xcs, yc); d = len(xcs.split("+")); N, keep = R.plan(subj, d)
        rec = {"dataset": name, "columns": [idc, oc, xcs, yc], "inputs": d, "subjects_read": len(subj), "observations_read": int(sum(len(v) for v in subj.values())), "N": N, "subjects_kept": len(keep), "cells": []}
        h = hashlib.sha256(open(path, "rb").read() + repr(rec["columns"]).encode()).hexdigest()
        if len(keep) < R.MINSUBJ:
            rec["not_eligible"] = f"{len(keep)} subjects with at least {N + 2} observations and an outcome that varies; {R.MINSUBJ} are needed"
        else:
            for k, (mode, seed) in enumerate([("shared", 1)] + [("spread", s) for s in R.SEEDS]):
                rec["cells"].append({"mode": mode, "seed": seed, "N": N, "subjects": len(keep), "forms": {f: {"rmse": int(h[4 * k + j:4 * k + j + 4], 16) / 65536 + 0.01, "info": {"kind": "line"}} for j, f in enumerate(("T18", "GAMM"))}})
        if name in flags.get("error_for", []):  # what real18.cell records when a form raises anything (its guard is "except Exception")
            rec["cells"][1]["forms"]["T18"] = {"error": "MemoryError()", "rmse": None, "info": {}}
        time.sleep(flags.get("slow", 0.8))
        if name in flags.get("raise_for", []):
            raise RuntimeError("the stand-in harness was told to fail")
        text = json.dumps(rec, indent=1)
        if name == flags.get("cut_for"):
            f = open(out, "w"); f.write(text[:len(text) // 2]); f.close(); open(os.path.join(folder, "marker"), "w").close(); time.sleep(600)
        json.dump(rec, open(out, "w"), indent=1)  # as the true harness: once, at its end
        return rec
    R.main = stand_in
    pool18.main("multi", os.path.join(folder, "pool.csv"), os.path.join(folder, "data"), os.path.join(folder, "res"), flags.get("workers", 2))


# ---------------------------------------------------------------- the scenarios
def panel(seed, subjects=12, obs=12):
    import numpy as np
    g = np.random.default_rng(seed); rows = [["rownames", "firm", "year", "a", "b", "y"]]
    for s in range(subjects):
        for t in range(obs):
            rows.append([len(rows), f"s{s:02d}", 1990 + t] + [f"{v:.6f}" for v in g.normal(size=3)])
    return rows


def index():
    files = {("pkgA", "Alpha"): panel(1), ("pkgA", "Beta"): panel(2), ("pkgB", "Alpha"): panel(3), ("pkgA", "Gamma"): panel(2), ("pkgA", "Delta"): panel(5), ("pkgA", "Tiny"): panel(6, 5),
             ("pkgB", "Tiny"): panel(7), ("pkgA", "Eps"): panel(8), ("pkgA", "Grunfeld"): panel(9), ("pkgA", "Zeta"): panel(10), ("pkgA", "Big"): panel(11, 24)}
    for (p, i), rows in files.items():
        os.makedirs(os.path.join(INDEX, p), exist_ok=True)
        with open(os.path.join(INDEX, p, i + ".csv"), "w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(rows)


POOL = [("pkgA", "Alpha"), ("pkgA", "Beta"), ("pkgB", "Alpha"), ("pkgA", "Gamma"), ("pkgA", "Delta"), ("pkgA", "Tiny"), ("pkgB", "Tiny"), ("pkgA", "Eps"), ("pkgA", "Grunfeld"), ("pkgA", "Zeta"), ("pkgA", "Eta")]


def fresh(tag, pool=POOL):
    d = os.path.join(W, tag); shutil.rmtree(d, ignore_errors=True); os.makedirs(os.path.join(d, "data")); os.makedirs(os.path.join(d, "res", "real"))
    with open(os.path.join(d, "pool.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(HEAD)
        for n, (p, i) in enumerate(pool, 1):
            w.writerow([n, "ab"[n % 2], p, i, "firm", "year", "a+b", "y"])
    return d


def start(d, flags=None, kill_when=None):
    """one start; with kill_when, the whole process group is killed (SIGKILL) as soon as the condition holds"""
    m = os.path.join(d, "marker")
    if os.path.exists(m):
        os.remove(m)
    log = open(os.path.join(d, "log.txt"), "a"); p = subprocess.Popen([sys.executable, "-s", "-B", os.path.abspath(__file__), B, "child", d, json.dumps(flags or {})], stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    if kill_when is None:
        return p.wait()
    t0 = time.time()
    while p.poll() is None and not kill_when(d) and time.time() - t0 < 60:
        time.sleep(0.02)
    if p.poll() is None:
        os.killpg(p.pid, signal.SIGKILL); p.wait(); return "killed"
    return p.returncode


def results(d):
    return sorted(f for f in os.listdir(os.path.join(d, "res", "real")))


def rows(d):
    return json.load(open(os.path.join(d, "res", "pool.json")))["candidates"]


def show(d, only=None):
    for r in rows(d):
        if only is None or int(r["order"]) in only:
            print(f"      {r['order']:>2} {r['package']}/{r['item']:<9} {r['status']:<14} {r.get('detail', '')}" + ("  [read from a stopped run]" if r.get("read_from_a_stopped_run") else "") + (f"  subjects {r['subjects']}" if "subjects" in r else ""))


def same(a, b):
    """the two pool.json equal but for the mark; the result files named in them equal byte for byte"""
    ra = [{k: v for k, v in r.items() if k != "read_from_a_stopped_run"} for r in rows(a)]; rb = [{k: v for k, v in r.items() if k != "read_from_a_stopped_run"} for r in rows(b)]
    files = all(open(os.path.join(a, "res", "real", r["result"]), "rb").read() == open(os.path.join(b, "res", "real", r["result"]), "rb").read() for r in rows(a) if r["status"] == "in") if ra == rb else False
    return ra == rb, files


def s1():
    print("\ns1. A pool with every kind of duplicate, stopped between candidates and started again, against the same pool unbroken")
    u = fresh("s1_unbroken"); print("   unbroken: exit", start(u)); show(u)
    k = fresh("s1_stopped"); print("   stopped run: first start", start(k, kill_when=lambda d: len(results(d)) >= 2), "| result files then:", results(k), "| pool.json then:", os.path.exists(os.path.join(k, "res", "pool.json")))
    print("   second start: exit", start(k)); show(k)
    a, b = same(u, k); print(f"   pool.json equal to the unbroken run's but for the mark: {a}; result files equal byte for byte: {b}; rows in order and one for each candidate: {[int(r['order']) for r in rows(k)] == list(range(1, len(POOL) + 1))}")
    print("   fetches of the second start: " + (", ".join(open(os.path.join(k, "fetches.txt")).read().split("\n")[10:]) or "none") + " (the first start made 10: one for each candidate that reaches the fetch)")


def s2():
    print("\ns2. Stopped in the middle of a download (the fetch of candidate 5 has written half of its file)")
    k = fresh("s2"); print("   first start", start(k, {"hang_fetch": "pkgA/Delta"}, kill_when=lambda d: os.path.exists(os.path.join(d, "marker"))), "| data folder then:", sorted(os.listdir(os.path.join(k, "data"))))
    print("   second start: exit", start(k)); print("   data folder after:", sorted(os.listdir(os.path.join(k, "data"))))
    whole = open(os.path.join(k, "data", "pkgA__Delta.csv"), "rb").read() == open(os.path.join(INDEX, "pkgA", "Delta.csv"), "rb").read(); a, b = same(os.path.join(W, "s1_unbroken"), k)
    print(f"   the file of candidate 5 is whole: {whole}; pool.json and result files equal to the unbroken run's: {a}, {b}")


def s3():
    print("\ns3. Stopped in the middle of the writing of a result file (candidate 2's file holds the first half of its text)")
    k = fresh("s3"); print("   first start", start(k, {"cut_for": "pkgA/Beta", "workers": 1}, kill_when=lambda d: os.path.exists(os.path.join(d, "marker"))), "| result files then:", [(f, os.path.getsize(os.path.join(k, "res", "real", f))) for f in results(k)])
    print("   second start: exit", start(k)); show(k, (1, 2)); a, b = same(os.path.join(W, "s1_unbroken"), k); print(f"   pool.json and result files equal to the unbroken run's: {a}, {b}")


def s4():
    print("\ns4. The fetch of candidate 1 fails in the first start and works in the second (candidate 3 has the same item name)")
    u = fresh("s4_unbroken"); start(u, {"fail_fetch": ["pkgA/Alpha"]}); print("   unbroken run with that failure:"); show(u, (1, 3))
    k = fresh("s4_stopped"); print("   stopped run: first start", start(k, {"fail_fetch": ["pkgA/Alpha"]}, kill_when=lambda d: "003_pkgB__Alpha.json" in results(d)))
    print("   second start: exit", start(k)); show(k, (1, 3)); print("   result files in the folder:", results(k))


def s5():
    print("\ns5. A whole file with the candidate's name, dataset and columns that this run did not write (made by hand: errors 0.001, 250 subjects)")
    k = fresh("s5"); out = os.path.join(k, "res", "real", "001_pkgA__Alpha.json")
    rec = {"dataset": "pkgA/Alpha", "columns": ["firm", "year", "a+b", "y"], "written_by": "something else", "N": 5, "subjects_kept": 250, "cells": [{"mode": m, "seed": s, "forms": {"T18": {"rmse": 0.001, "info": {"kind": "line"}}}} for m, s in (("shared", 1), ("spread", 1), ("spread", 2), ("spread", 3))]}
    json.dump(rec, open(out, "w")); before = open(out, "rb").read(); print("   start: exit", start(k)); show(k, (1, 2)); print("   the file is untouched:", open(out, "rb").read() == before, "| the true file of this candidate has 12 subjects")


def s6():
    print("\ns6. The harness raises for candidate 5 in the first start (no result file is written) and not in the second")
    k = fresh("s6"); print("   first start: exit", start(k, {"raise_for": ["pkgA/Delta"]})); show(k, (5,)); print("   second start: exit", start(k)); show(k, (5,))


def s7():
    print("\ns7. A data file under its final name that is not whole (what a power cut after the rename could leave; I cannot make one). The whole file has 24 subjects")
    src = open(os.path.join(INDEX, "pkgA", "Big.csv"), "rb").read()
    for label, data in (("whole (fetched by this start)", None), ("empty", b""), ("the first half", src[:len(src) // 2])):
        k = fresh("s7", [("pkgA", "Big")])
        if data is not None:
            open(os.path.join(k, "data", "pkgA__Big.csv"), "wb").write(data)
        start(k); print(f"   {label}:"); show(k, (1,))
        r = rows(k)[0]; print(f"      fetched by this start: {'pkgA/Big' in open(os.path.join(k, 'fetches.txt')).read() if os.path.exists(os.path.join(k, 'fetches.txt')) else False}; sha256 in the record {r['sha256'][:12]}, of the whole file {hashlib.sha256(src).hexdigest()[:12]}")


def s8():
    print("\ns8. pool18.kept on the last rehearsal's result file for plm/Grunfeld, whole and cut")
    sys.path.insert(0, CODE)
    import pool18
    src = os.path.join(B, "rehearsal_out", "multi", "real", "001_plm__Grunfeld.json"); text = open(src, "rb").read(); c = json.load(open(os.path.join(B, "rehearsal_out", "multi", "pool.json")))["candidates"][0]
    os.makedirs(W, exist_ok=True); tmp = os.path.join(W, "s8.json"); n = len(text)

    def test(data, cand=c, name="plm/Grunfeld", part="multi"):
        open(tmp, "wb").write(data); return pool18.kept(part, cand, tmp, name) is not None
    cuts = sorted(set(range(0, n, 1009)) | set(range(max(0, n - 400), n))); took = [k for k in cuts if test(text[:k])]
    print(f"   the whole file ({n} bytes): taken {test(text)}; cut at {len(cuts)} lengths (every 1009th byte and each of the last 400): taken {len(took)}")
    rec = json.loads(text); print("   whole, zeros in place of the second half:", test(text[:n // 2] + b"\0" * (n - n // 2)), "| whole, for another item name:", test(text, name="plm/Cigar"), "| inputs in another order:", test(text, cand=dict(c, inputs="+".join(reversed(c["inputs"].split("+"))))),
          "| read as part one:", test(text, cand=dict(c, x=c["t"]), part="one"), "| without its cells:", test(json.dumps({k: v for k, v in rec.items() if k != "cells"}).encode()), "| a list, not a record:", test(b"[1, 2]"))
    os.remove(tmp)


def s9():
    print("\ns9. In the first start a form of candidate 2 fails for want of memory (the cell's guard records it and the file is written whole); the second start has memory")
    u = fresh("s9_unbroken", POOL[:2]); start(u); k = fresh("s9_stopped", POOL[:2]); print("   first start: exit", start(k, {"error_for": ["pkgA/Beta"]})); print("   second start: exit", start(k)); show(k, (2,))
    for label, d in (("a run that had memory throughout", u), ("the run started again", k)):
        print(f"   {label}: T18 in the first spread cell of candidate 2: " + json.dumps({a: b for a, b in json.load(open(os.path.join(d, "res", "real", "002_pkgA__Beta.json")))["cells"][1]["forms"]["T18"].items() if a != "info"}))


if __name__ == "__main__":
    if sys.argv[2] == "child":
        child(sys.argv[3], json.loads(sys.argv[4]))
    else:
        os.makedirs(W, exist_ok=True); index()
        for s in sys.argv[2:]:
            {"s1": s1, "s2": s2, "s3": s3, "s4": s4, "s5": s5, "s6": s6, "s7": s7, "s8": s8, "s9": s9}[s]()

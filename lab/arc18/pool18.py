"""ARC-18: the candidate datasets of one part, in the order the choosers gave them, through that part's harness.

  python3 -s -B pool18.py one   <pool.csv> <data folder> <results folder> [workers]
  python3 -s -B pool18.py multi <pool.csv> <data folder> <results folder> [workers]

pool.csv has the columns order, chooser, package, item, id, x, y (part one) or order, chooser, package, item, id, t,
inputs, y (part multi: t is the order column, inputs two or three columns joined with +; id may join several columns
with +). Every candidate is fetched from the public index at one fixed commit, hashed, and either dropped for a stated
mechanical reason or run. No candidate is dropped for its result. A candidate is dropped when: its package or item is
not a plain name; its item is on the list of datasets already seen (excluded.json), by name or by content; an earlier
candidate that reached the harness has the same item name or the same content (also when the harness then found that
earlier candidate not eligible); it cannot be fetched; no row has numbers
in the named columns; its subject, order, input and outcome columns are not all different columns; (multi) it does not
name two or three inputs; fewer than MINSUBJ subjects qualify; or fewer than two of its three spread cells are left.
Content is the sorted list of (order value, outcome) pairs the frozen ARC-17 reader returns for the subject, order and
outcome columns (the input column is the order value in part one), to nine significant digits: the same signature as
ARC-17's, so that a dataset seen there is recognised here under any name, in either part. (It recognises a dataset only
by the same order and outcome columns in the same units.) The pool file is checked before anything is fetched: exactly
the columns above, no empty cell, distinct whole numbers as orders.

Where the results folder already holds a candidate's result file, whole, for the same dataset and columns, the file is
read and the candidate is not run again, and the record says so (see kept). That is for a run the machine stopped:
run18.sh refuses a folder that is not empty unless it is told to resume."""
import csv
import hashlib
import json
import multiprocessing as mp
import os
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(1, os.path.join(HERE, "..", "arc17"))
import one18  # noqa: E402
import real17 as R17  # noqa: E402
import real18  # noqa: E402

COMMIT = "1dcc2bf5f955cc1224a3e1307256e1fe86b68dae"
COLS = {"one": ["order", "chooser", "package", "item", "id", "x", "y"], "multi": ["order", "chooser", "package", "item", "id", "t", "inputs", "y"]}
URL = "https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/" + COMMIT + "/csv/{package}/{item}.csv"


def signature(subj):
    pairs = sorted((float(x), float(y)) for v in subj.values() for x, y in v)
    return hashlib.sha256(";".join(f"{x:.9g},{y:.9g}" for x, y in pairs).encode()).hexdigest()


def kept(part, c, out, name):
    """the result file of this candidate left whole by an earlier start of the same run, or None. The harness writes the
    file once, at its end, and is deterministic on one machine: a whole file for the same dataset and columns is what a
    new fit would write, except for the seconds it records. A file that records a failure (a lost cell, or a form with
    no error figure) is not taken: the candidate is fitted again, so that a failure the stopping machine caused is not
    carried into the run. A failure of the code then comes back the same."""
    try:
        rec = json.load(open(out)); cols = [c["id"], c["x"], c["y"]] if part == "one" else [c["id"], c["t"], c["inputs"], c["y"]]
        if not (isinstance(rec, dict) and rec.get("dataset") == name and rec.get("columns") == cols and "cells" in rec):
            return None
        failed = bool(rec.get("cells_failed")) or any(r.get("rmse") is None or "error" in r for x in rec["cells"] for r in x["forms"].values())
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None
    return None if failed else rec


def fit(job):
    part, path, c, out = job; name = f"{c['package']}/{c['item']}"; rec = kept(part, c, out, name); mark = {} if rec is None else {"read_from_a_stopped_run": True}
    try:
        if rec is None:
            rec = one18.main(path, c["id"], c["x"], c["y"], out, name=name) if part == "one" else real18.main(path, c["id"], c["t"], c["inputs"], c["y"], out, name=name)
    except Exception as ex:  # outside the per-form guards: the harness or a learner's own start failed
        return c["order"], {"status": "harness failed", "detail": repr(ex)[:300]}
    if "not_eligible" in rec:
        return c["order"], dict({"status": "not eligible", "detail": rec["not_eligible"]}, **mark)
    spread = [x for x in rec["cells"] if x["mode"] == "spread"]
    if len(spread) < 2 and rec.get("cells_failed"):  # cells lost outside the per-form guards: a failure of the harness, counted against the learner
        return c["order"], dict({"status": "harness failed", "detail": ("cells failed: " + "; ".join(f"{m} {s} {e}" for m, s, e in rec["cells_failed"]))[:300]}, **mark)
    if len(spread) < 2:
        return c["order"], dict({"status": "not eligible", "detail": f"{len(spread)} spread cells with enough held-out observations; 2 are needed"}, **mark)
    return c["order"], dict({"status": "in", "result": os.path.basename(out), "subjects": rec["subjects_kept"], "N": rec["N"], "spread_cells": len(spread), "cells_failed": rec.get("cells_failed", [])}, **mark)


def main(part, pool, data, res, workers=4):
    cols = COLS[part]
    with open(pool, newline="", encoding="utf-8") as f:
        rd = csv.DictReader(f); cands = list(rd)
    if rd.fieldnames != cols or not cands:
        sys.exit("pool file: the header must be exactly " + ",".join(cols) + " and there must be at least one candidate")
    if any(set(c) != set(cols) or any(v is None or not v.strip() for v in c.values()) for c in cands):
        sys.exit("pool file: every row needs a non-empty cell in every column")
    if any(not c["order"].isascii() or not c["order"].isdigit() for c in cands) or len({int(c["order"]) for c in cands}) != len(cands):
        sys.exit("pool file: the orders must be distinct whole numbers")
    os.makedirs(data, exist_ok=True); os.makedirs(os.path.join(res, "real"), exist_ok=True)
    ex = json.load(open(os.path.join(HERE, "excluded.json"))); names = {n.lower() for n in ex["names"]}; sigs = set(ex["signatures"]); cands = sorted(cands, key=lambda c: int(c["order"]))
    seen_item, seen_sig, log, jobs = set(), dict(), {}, []
    for c in cands:
        key = c["item"].strip().lower(); rec = {k: c[k] for k in cols}; log[c["order"]] = rec; oc = c["x"] if part == "one" else c["t"]
        if any("/" in c[k] or "\\" in c[k] or c[k].strip() in (".", "..") for k in ("package", "item")):
            rec.update(status="dropped", detail="the package or the item is not a plain name"); continue
        if key in names:
            rec.update(status="dropped", detail="a dataset already seen, by name"); continue
        if key in seen_item:
            rec.update(status="dropped", detail="an earlier candidate with this item name reached the harness"); continue
        xs = c["inputs"].split("+") if part == "multi" else []; named = c["id"].split("+") + [oc, c["y"]] + xs
        if len(set(named)) != len(named):
            rec.update(status="dropped", detail="the subject, order, input and outcome columns must all be different columns"); continue
        if part == "multi" and not 2 <= len(xs) <= 3:
            rec.update(status="dropped", detail="two or three inputs are needed"); continue
        path = os.path.join(data, f"{c['package']}__{c['item']}.csv")
        if not os.path.exists(path):  # fetched under another name and renamed when whole, so that a stopped run leaves no cut file under the name
            r = subprocess.run(["curl", "-sS", "-f", "-L", "--max-time", "120", "-o", path + ".part", URL.format(package=c["package"], item=c["item"])], capture_output=True, text=True)
            if r.returncode != 0:
                if os.path.exists(path + ".part"):
                    os.remove(path + ".part")
                rec.update(status="dropped", detail="could not be fetched: " + r.stderr.strip()[:120]); continue
            with open(path + ".part", "rb") as fh:  # on the disk before it takes its name
                os.fsync(fh.fileno())
            os.replace(path + ".part", path)
        rec["sha256"] = hashlib.sha256(open(path, "rb").read()).hexdigest()
        try:
            pairs = R17.load(path, c["id"], oc, c["y"]); read = pairs if part == "one" else real18.load(path, c["id"], oc, c["inputs"], c["y"])
        except Exception as e:
            rec.update(status="dropped", detail="could not be read: " + repr(e)[:120]); continue
        if not pairs or not read:
            rec.update(status="dropped", detail="no row has numbers in the named columns"); continue
        sig = signature(pairs); rec["content"] = sig
        if sig in sigs:
            rec.update(status="dropped", detail="a dataset already seen, by content"); continue
        if sig in seen_sig:
            rec.update(status="dropped", detail=f"same content as candidate {seen_sig[sig]}"); continue
        seen_sig[sig] = c["order"]; seen_item.add(key); jobs.append((part, path, c, os.path.join(res, "real", f"{int(c['order']):03d}_{c['package']}__{c['item']}.json")))
    with mp.get_context("fork").Pool(workers) as p:
        for order, out in p.imap_unordered(fit, jobs):
            log[order].update(out); print(order, log[order]["package"], log[order]["item"], out["status"], out.get("detail", ""), "(read from a stopped run)" if out.get("read_from_a_stopped_run") else "", flush=True)
    rows = [log[c["order"]] for c in cands]; json.dump({"commit": COMMIT, "part": part, "candidates": rows}, open(os.path.join(res, "pool.json"), "w"), indent=1)
    print(f"{len(rows)} candidates: " + ", ".join(f"{sum(r['status'] == s for r in rows)} {s}" for s in ("in", "not eligible", "dropped", "harness failed")))


if __name__ == "__main__":
    if len(sys.argv) not in (5, 6) or sys.argv[1] not in COLS:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]) if len(sys.argv) > 5 else 4)

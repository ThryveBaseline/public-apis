"""ARC-17: the candidate datasets, in the order the choosers gave them, through the frozen harness.

  python3 -s -B pool17.py <pool.csv> <data folder> <results folder> [workers]

pool.csv has the columns order, chooser, package, item, id, x, y (id may join several columns with +). Every candidate is
fetched from the public index at one fixed commit, hashed, and either dropped for a stated mechanical reason or run. No
candidate is dropped for its result. A candidate is dropped when: it is a development dataset (by name or by content); an
earlier candidate that reached the harness has the same item name or the same content; it cannot be fetched; no row
has numbers in the named columns; fewer than MINSUBJ subjects qualify; or fewer than two of its three spread cells have
enough held-out observations. The pool file is checked before anything is fetched: exactly the seven columns, seven
non-empty cells in every row, distinct whole numbers as orders."""
import csv
import hashlib
import json
import multiprocessing as mp
import os
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import real17 as R  # noqa: E402

COMMIT = "1dcc2bf5f955cc1224a3e1307256e1fe86b68dae"; COLS = ["order", "chooser", "package", "item", "id", "x", "y"]
URL = "https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/" + COMMIT + "/csv/{package}/{item}.csv"


def signature(subj):
    """what the harness reads of a dataset, whatever its file or its subject names: the sorted (x, y) pairs (after any thinning
    of a subject's observations, so with very long series it can depend on the subject column)"""
    pairs = sorted((float(x), float(y)) for v in subj.values() for x, y in v)
    return hashlib.sha256(";".join(f"{x:.9g},{y:.9g}" for x, y in pairs).encode()).hexdigest()


def fit(job):
    path, c, out = job
    try:
        rec = R.main(path, c["id"], c["x"], c["y"], out, name=f"{c['package']}/{c['item']}")
    except Exception as ex:  # outside the per-form guards: the harness or the tool's own start failed
        return c["order"], {"status": "harness failed", "detail": repr(ex)[:300]}
    if "not_eligible" in rec:
        return c["order"], {"status": "not eligible", "detail": rec["not_eligible"]}
    spread = [x for x in rec["cells"] if x["mode"] == "spread"]
    if len(spread) < 2 and rec.get("cells_failed"):  # cells lost outside the per-form guards: a failure of the harness, counted against the tool
        return c["order"], {"status": "harness failed", "detail": ("cells failed: " + "; ".join(f"{m} {s} {e}" for m, s, e in rec["cells_failed"]))[:300]}
    if len(spread) < 2:
        return c["order"], {"status": "not eligible", "detail": f"{len(spread)} spread cells with enough held-out observations; 2 are needed"}
    return c["order"], {"status": "in", "result": os.path.basename(out), "subjects": rec["subjects_kept"], "N": rec["N"], "spread_cells": len(spread), "cells_failed": rec.get("cells_failed", [])}


def main(pool, data, res, workers=4):
    with open(pool, newline="", encoding="utf-8") as f:
        rd = csv.DictReader(f); cands = list(rd)
    if rd.fieldnames != COLS or not cands:
        sys.exit("pool file: the header must be exactly " + ",".join(COLS) + " and there must be at least one candidate")
    if any(set(c) != set(COLS) or any(v is None or not v.strip() for v in c.values()) for c in cands):
        sys.exit("pool file: every row needs seven non-empty cells")
    if any(not c["order"].isascii() or not c["order"].isdigit() for c in cands) or len({int(c["order"]) for c in cands}) != len(cands):
        sys.exit("pool file: the orders must be distinct whole numbers")
    os.makedirs(data, exist_ok=True); os.makedirs(os.path.join(res, "real"), exist_ok=True)
    ex = json.load(open(os.path.join(HERE, "excluded.json"))); cands = sorted(cands, key=lambda c: int(c["order"]))
    seen_item, seen_sig, log, jobs = set(), dict(), {}, []
    for c in cands:
        key = c["item"].strip().lower(); rec = {k: c[k] for k in ("order", "chooser", "package", "item", "id", "x", "y")}; log[c["order"]] = rec
        if any("/" in c[k] or "\\" in c[k] or c[k].strip() in (".", "..") for k in ("package", "item")):
            rec.update(status="dropped", detail="the package or the item is not a plain name"); continue
        if key in [n.lower() for n in ex["names"]]:
            rec.update(status="dropped", detail="a development dataset, by name"); continue
        if key in seen_item:
            rec.update(status="dropped", detail="an earlier candidate with this item name reached the harness"); continue
        path = os.path.join(data, f"{c['package']}__{c['item']}.csv")
        if not os.path.exists(path):
            r = subprocess.run(["curl", "-sS", "-f", "-L", "--max-time", "120", "-o", path, URL.format(package=c["package"], item=c["item"])], capture_output=True, text=True)
            if r.returncode != 0:
                if os.path.exists(path):
                    os.remove(path)
                rec.update(status="dropped", detail="could not be fetched: " + r.stderr.strip()[:120]); continue
        rec["sha256"] = hashlib.sha256(open(path, "rb").read()).hexdigest()
        try:
            subj = R.load(path, c["id"], c["x"], c["y"])
        except Exception as e:
            rec.update(status="dropped", detail="could not be read: " + repr(e)[:120]); continue
        if not subj:
            rec.update(status="dropped", detail="no row has numbers in the named columns"); continue
        sig = signature(subj); rec["content"] = sig
        if sig in ex["signatures"]:
            rec.update(status="dropped", detail="a development dataset, by content"); continue
        if sig in seen_sig:
            rec.update(status="dropped", detail=f"same content as candidate {seen_sig[sig]}"); continue
        seen_sig[sig] = c["order"]; seen_item.add(key); jobs.append((path, c, os.path.join(res, "real", f"{int(c['order']):03d}_{c['package']}__{c['item']}.json")))
    with mp.get_context("fork").Pool(workers) as p:
        for order, out in p.imap_unordered(fit, jobs):
            log[order].update(out); print(order, log[order]["package"], log[order]["item"], out["status"], out.get("detail", ""), flush=True)
    rows = [log[c["order"]] for c in cands]; json.dump({"commit": COMMIT, "candidates": rows}, open(os.path.join(res, "pool.json"), "w"), indent=1)
    print(f"{len(rows)} candidates: " + ", ".join(f"{sum(r['status'] == s for r in rows)} {s}" for s in ("in", "not eligible", "dropped", "harness failed")))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 4)

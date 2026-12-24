"""The last rehearsal (final/reh_last) against the fourth (final/reh_fourth), by code of my own, and the figures the
changed passages of the text take from them. usage: fin_check.py <audit folder>"""
import sys, os, json, math, hashlib, re, glob
B = sys.argv[1]; F = os.path.join(B, "final"); A, L, R = os.path.join(F, "reh_fourth"), os.path.join(F, "reh_last"), os.path.join(F, "arc18", "dev")
def diff(a, b, path, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b: out.append((path + "/" + k, "key on one side"))
            else: diff(a[k], b[k], path + "/" + k, out)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)): diff(x, y, path + f"[{i}]", out)
    elif a != b: out.append((path, "value"))
print("1. every difference between the two folders' json files, by the name of the key that differs")
for part in ("one", "multi"):
    na, nb = sorted(os.listdir(os.path.join(A, part, "real"))), sorted(os.listdir(os.path.join(L, part, "real"))); keys = {}; n = 0
    for f in na:
        out = []; diff(json.load(open(os.path.join(A, part, "real", f))), json.load(open(os.path.join(L, part, "real", f))), "", out); n += bool(out)
        for p, w in out: k = (re.sub(r"\[\d+\]", "", p).split("/")[-1], w); keys[k] = keys.get(k, 0) + 1
    print(f"   part {part}: {len(na)} and {len(nb)} result files, same names {na == nb}; files with a difference {n}; differing entries by key: {keys}")
    out = []; diff(json.load(open(os.path.join(A, part, "pool.json"))), json.load(open(os.path.join(L, part, "pool.json"))), "", out); keys = {}
    for p, w in out: k = (re.sub(r"\[\d+\]", "", p).split("/")[-1], w); keys[k] = keys.get(k, 0) + 1
    rows = json.load(open(os.path.join(L, part, "pool.json")))["candidates"]; print(f"   part {part}, pool.json: differing entries {keys}; rows {len(rows)}, in {sum(r['status'] == 'in' for r in rows)}, marked read {sum(bool(r.get('read_from_a_stopped_run')) for r in rows)}")
out = []; diff(json.load(open(os.path.join(A, "planted.json"))), json.load(open(os.path.join(L, "planted.json"))), "", out); print("   planted.json: differing entries", sorted({re.sub(r"\[\d+\]", "", p).split("/")[-1] for p, _ in out}), len(out))
print("   analysis18.json equal:", json.load(open(os.path.join(A, "analysis18.json"))) == json.load(open(os.path.join(L, "analysis18.json"))), "| the files' bytes equal:", open(os.path.join(A, "analysis18.json"), "rb").read() == open(os.path.join(L, "analysis18.json"), "rb").read())
print("\n2. dev/rehearsal against final/reh_last, dev/rehearsal_before_restart against final/reh_fourth (bytes)")
same = lambda a, b: open(a, "rb").read() == open(b, "rb").read()  # noqa: E731
for d, s in (("analysis18.txt", "analysis18.txt"), ("analysis18.json", "analysis18.json"), ("run_log.txt", "run_log.txt"), ("one_log.txt", "one_log.txt"), ("multi_log.txt", "multi_log.txt"), ("planted_log.txt", "planted_log.txt"), ("planted.json", "planted.json"), ("pool_one.json", "one/pool.json"), ("pool_multi.json", "multi/pool.json")):
    print(f"   rehearsal/{d} = reh_last/{s}: {same(os.path.join(R, 'rehearsal', d), os.path.join(L, s))}")
for d in sorted(os.listdir(os.path.join(R, "rehearsal_before_restart"))):
    print(f"   rehearsal_before_restart/{d} = reh_fourth/{d}: {same(os.path.join(R, 'rehearsal_before_restart', d), os.path.join(A, d)) if os.path.exists(os.path.join(A, d)) else 'no such file there'}")
h = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()  # noqa: E731
rid = open(os.path.join(L, "run_id.txt")).read().split("\n"); print("   run_id.txt lines 2 and 3 are the SHA-256 of rehearsal/pool_one.csv and pool_multi.csv:", rid[1].split()[0] == h(os.path.join(R, "rehearsal", "pool_one.csv")), rid[2].split()[0] == h(os.path.join(R, "rehearsal", "pool_multi.csv")))
print("   pool_one.csv rows:", len(open(os.path.join(R, "rehearsal", "pool_one.csv")).read().strip().split("\n")) - 1, "| pool_multi.csv rows:", len(open(os.path.join(R, "rehearsal", "pool_multi.csv")).read().strip().split("\n")) - 1)
print("\n3. figures of the changed passages, from final/reh_last/multi")
rows = [r for r in json.load(open(os.path.join(L, "multi", "pool.json")))["candidates"] if r["status"] == "in"]; data = [(r, json.load(open(os.path.join(L, "multi", "real", r["result"])))) for r in rows]
adv = lambda c, rv: math.log(max(c["forms"][rv]["rmse"], 1e-3) / max(c["forms"]["T18"]["rmse"], 1e-3))  # noqa: E731
per = {}; allc = []
for r, d in data:
    sp = [c for c in d["cells"] if c["mode"] == "spread"]; per[d["dataset"]] = [adv(c, "GAMM") for c in sp]; allc += [(d["dataset"], c) for c in d["cells"]]
print("   subjects:", [d["subjects_kept"] for _, d in data], "| by panel against GAMM:", [f"{sum(v) / len(v):+.2f}" for v in per.values()], f"| mean {sum(sum(v) / len(v) for v in per.values()) / len(per):+.3f}; panels ahead {sum(sum(v) > 0 for v in per.values())}")
cap = [(n, c["mode"], c["seed"]) for n, c in allc if c["forms"]["GAMM"].get("info", {}).get("capped")]; print("   GAMM fits at the cap:", cap, "of", len(allc))
n0, m0, s0 = cap[0]; print(f"   {n0} spread cells against GAMM: {[f'{v:+.3f}' for v in per[n0]]}; mean over panels without the capped cell: " + f"{(sum(sum(v) / len(v) for k, v in per.items() if k != n0) + sum(v for i, v in enumerate(per[n0]) if i + 1 != s0) / 2) / len(per):+.3f}")
print("   final fits at the cap, by form:", {f: [(n, c["mode"], c["seed"], "T18 took " + str(c["forms"]["T18"]["info"].get("kind"))) for n, c in allc if c["forms"][f].get("info", {}).get("capped")] for f in ("T18", "T18f", "T18s", "T18a", "T18d0", "T18l", "T18n", "T18fn")})
print("   kinds left out after a failed fit, any form:", sum(len(c["forms"][f].get("info", {}).get("failed", [])) for n, c in allc for f in c["forms"]), "| forms that failed:", sum(c["forms"][f].get("rmse") is None for n, c in allc for f in c["forms"]), "| cells failed:", sum(len(d.get("cells_failed", [])) for _, d in data))
t = [c["forms"]["T18"]["info"] for n, c in allc]; print("   T18 cross-fits at the cap:", sum(i["cross_fits_at_cap"] for i in t), "| kept cross-fits:", sum(sum(i["cross_fits_kept_from"].values()) for i in t), "| line moved in folds:", sum(i["line_moved_in_folds"] for i in t), "| the largest GAMM error in a first-window cell:", max((c["forms"]["GAMM"]["rmse"], n) for n, c in allc if c["mode"] == "shared"))
one = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(L, "one", "real", "*.json")))]; print("   part one: forms that failed:", sum(c["forms"][f].get("rmse") is None for d in one for c in d["cells"] for f in c["forms"]), "| cells failed:", sum(len(d.get("cells_failed", [])) for d in one), "| files", len(one))

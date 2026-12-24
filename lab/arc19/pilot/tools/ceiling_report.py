import json, os, sys, math, collections
import numpy as np
D = sys.argv[1]; recs = [json.load(open(os.path.join(D, f))) for f in sorted(os.listdir(D))]
def summ(v):
    v = np.array(v); rng = np.random.default_rng(19); b = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(2000)]
    return f"{v.mean():+.3f} [{np.percentile(b, 2.5):+.3f}, {np.percentile(b, 97.5):+.3f}] ahead {int((v > 1e-6).sum())}, behind {int((v < -1e-6).sum())} of {len(v)}; median {np.median(v):+.3f}"
L = lambda a, b: math.log(max(a, 1e-3) / max(b, 1e-3))  # positive when b has the lower error
print(len(recs), "datasets; held-out counts equal to the saved run's in", sum(r["held_out"] == r["held_out_saved"] for r in recs))
ok = lambda r: [l for l in r["laws"] if "rmse" in l]
print("failed fits:", sum("error" in l for r in recs for l in r["laws"]), "of", sum(len(r["laws"]) for r in recs))
line = [L(r["saved"]["T18line"], [l for l in ok(r) if l["family"] == "line"][0]["rmse"]) for r in recs]
print("check: my line against the saved T18line (should be 0):", summ(line))
for ref in ("SMOOTH", "CV", "T18line"):
    print(f"\nagainst {ref} (positive = the law form has the lower error)")
    print("   best law and dial in hindsight:        ", summ([L(r["saved"][ref], min(l["rmse"] for l in ok(r))) for r in recs]))
    print("   law and dial with the highest criterion:", summ([L(r["saved"][ref], max(ok(r), key=lambda l: l["J"])["rmse"]) for r in recs]))
    for fam in ("sat", "mm", "pow", "log", "logis", "exp"):
        print(f"   {fam:<6} best dial in hindsight:           ", summ([L(r["saved"][ref], min(l["rmse"] for l in ok(r) if l["family"] == fam)) for r in recs]))
        print(f"   {fam:<6} dial with the highest criterion:  ", summ([L(r["saved"][ref], max((l for l in ok(r) if l["family"] == fam), key=lambda l: l["J"])["rmse"]) for r in recs]))
print("\none fixed law for every dataset, against SMOOTH: the five best by mean")
keys = sorted({(l["family"], json.dumps(l["dial"])) for r in recs for l in ok(r)})
fx = sorted(((np.mean([L(r["saved"]["SMOOTH"], [l for l in ok(r) if (l["family"], json.dumps(l["dial"])) == k][0]["rmse"]) for r in recs if any((l["family"], json.dumps(l["dial"])) == k for l in ok(r))]), k) for k in keys), reverse=True)
for m, k in fx[:5] + fx[-2:]:
    print(f"   {k[0]} {k[1]}: {m:+.3f}")
print("\nwhich family is best in hindsight:", dict(collections.Counter(min(ok(r), key=lambda l: l["rmse"])["family"] for r in recs).most_common()))
print("which family the criterion takes:", dict(collections.Counter(max(ok(r), key=lambda l: l["J"])["family"] for r in recs).most_common()))
print("\nper dataset: window reaches u, held-out sd, SMOOTH, CV, line, best law (family dial rmse), criterion's law (family dial rmse)")
for r in recs:
    b = min(ok(r), key=lambda l: l["rmse"]); j = max(ok(r), key=lambda l: l["J"]); ln = [l for l in ok(r) if l["family"] == "line"][0]
    print(f"   {r['dataset']:<36} u<= {r['u_window_max']:.2f}  sd {r['y_test_sd']:6.2f}  SMOOTH {r['saved']['SMOOTH']:6.2f}  CV {r['saved']['CV']:6.2f}  line {ln['rmse']:6.2f}  best {b['family']} {b['dial']} {b['rmse']:.2f}  crit {j['family']} {j['dial']} {j['rmse']:.2f}")

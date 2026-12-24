"""Check 1: is SEASONAL exactly NAIVE in the 2024 table where no subject has prev (rki_rsv)? 2024 values only."""
import json
rows = json.load(open("lab/arc20/dev2024/rules.json"))
for r in rows:
    a = r["adv"]; d = a["SEASONAL"] - a["NAIVE"]
    if r["checks"]["with_prev"] == 0 or abs(d) < 1e-6:
        print(r["panel"], "with_prev", r["checks"]["with_prev"], "NAIVE", repr(a["NAIVE"]), "SEASONAL", repr(a["SEASONAL"]), "diff", repr(d), "naive_diff", r["checks"]["naive_diff"],
              "max over (NAIVE, SEASONAL) picks", max(("NAIVE", "SEASONAL"), key=lambda k: a[k]), "| sign test (d > 0):", d > 0)
print("naive_diff per panel:", {r["panel"]: r["checks"]["naive_diff"] for r in rows})

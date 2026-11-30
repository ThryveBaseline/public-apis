# CG02 enumeration source (provenance fix: the ruling described this
# computation but the original commit bc67b4c omitted the source; added
# at ChatGPT's correction. Run: python3 -I cg02_enumeration.py)
bonly = set(); pairs = set()
for e_ov in range(max(0, 54+48-60), min(54, 48)+1):        # easy overlap 42..48
    for h_ov in range(max(0, 20+32-40), min(20, 32)+1):    # hard overlap 12..20
        b_only = (48-e_ov) + (32-h_ov)
        a_only = (54-e_ov) + (20-h_ov)
        bonly.add(b_only); pairs.add((b_only, a_only))
assert min(bonly) == 12 and max(bonly) == 26
assert all(b - a == 6 for b, a in pairs)
print("feasible tables:", len(pairs), "| B-only range:", min(bonly), "..", max(bonly),
      "| B-only minus A-only always 6:", all(b-a == 6 for b, a in pairs))

"""ARC-19 pilot, post-hoc 2: where the numbers-only arm's lead over a rule sits, from section D of read19b_out.txt
(the printed table, two decimals).   python3 -s -B lead19.py <read19b_out.txt> [rule]"""
import re
import sys

rule = sys.argv[2] if len(sys.argv) > 2 else "FORWARDslow"; rows = []
for l in open(sys.argv[1]):
    if re.match(r"^   \S+/\S+\s+N ", l):
        v = dict(re.findall(r"(\w+) ([+-]\d+\.\d+)", l)); rows.append((float(v["N"]) - float(v[rule]), l.split()[0], float(v["N"]), float(v[rule]), float(v["K"])))
rows.sort(); tot = sum(r[0] for r in rows)
print(f"{len(rows)} datasets; arm N minus {rule}, summed over datasets {tot:+.2f} (mean {tot / len(rows):+.3f})")
for w in (0.05, 0.10):
    print(f"   within {w:.2f} of each other on {sum(abs(r[0]) <= w + 1e-9 for r in rows)} datasets")
for k in (2, 4, 6):
    print(f"   the {k} largest differences sum to {sum(r[0] for r in rows[-k:]):+.2f}; the {k} lowest to {sum(r[0] for r in rows[:k]):+.2f}")
print("   the six largest and the four lowest (dataset, arm N, the rule, arm K):")
for r in rows[-6:][::-1] + rows[:4]:
    print(f"      {r[1]:<36} N {r[2]:+.2f}  {rule} {r[3]:+.2f}  K {r[4]:+.2f}")
print(f"   lowest dataset of arm N: {min(rows, key=lambda r: r[2])[1]} {min(r[2] for r in rows):+.2f}; of arm K: {min(rows, key=lambda r: r[4])[1]} {min(r[4] for r in rows):+.2f}; of {rule}: {min(rows, key=lambda r: r[3])[1]} {min(r[3] for r in rows):+.2f}")

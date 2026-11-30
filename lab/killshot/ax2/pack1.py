# Pack 1: paired binary outcomes, only marginals retained.
# Group E: n=40, A=26, B=30. Group H: n=60, A=42, B=39.
# Per group, pairing fully parametrized by x = #both-solved:
#   max(0, a+b-n) <= x <= min(a,b)
#   B-only = b-x, A-only = a-x, neither = n-a-b+x
# Enumerate all (xE, xH) worlds exhaustively.

def group_range(n, a, b):
    return range(max(0, a + b - n), min(a, b) + 1)

E = (40, 26, 30)
H = (60, 42, 39)

worlds = []
for xE in group_range(*E):
    for xH in group_range(*H):
        nE, aE, bE = E
        nH, aH, bH = H
        w = dict(
            xE=xE, xH=xH,
            bonly_E=bE - xE, bonly_H=bH - xH,
            aonly_E=aE - xE, aonly_H=aH - xH,
            neither_E=nE - aE - bE + xE, neither_H=nH - aH - bH + xH,
        )
        w['bonly'] = w['bonly_E'] + w['bonly_H']
        w['aonly'] = w['aonly_E'] + w['aonly_H']
        w['neither'] = w['neither_E'] + w['neither_H']
        w['both'] = xE + xH
        w['disc'] = w['bonly'] + w['aonly']
        worlds.append(w)

print("worlds:", len(worlds))
print("xE range:", min(w['xE'] for w in worlds), max(w['xE'] for w in worlds))
print("xH range:", min(w['xH'] for w in worlds), max(w['xH'] for w in worlds))

# Claim 1: B-only exceeds A-only by exactly 1 in every world
diffs = {w['bonly'] - w['aonly'] for w in worlds}
print("C1 diff set (expect {1}):", diffs)

# Claim 2: sharp range of overall B-only is 4..32 inclusive, all attainable
bvals = sorted({w['bonly'] for w in worlds})
print("C2 B-only min/max:", bvals[0], bvals[-1],
      "contiguous:", bvals == list(range(bvals[0], bvals[-1] + 1)))

# Claim 3: neither==20 -> B-only==12 ; antecedent feasibility
ante3 = [w for w in worlds if w['neither'] == 20]
print("C3 antecedent worlds:", len(ante3),
      "B-only values:", sorted({w['bonly'] for w in ante3}))

# Claim 4: exists world with discordant == 30
dvals = sorted({w['disc'] for w in worlds})
print("C4 discordant values:", dvals[0], "..", dvals[-1],
      "30 feasible:", 30 in set(dvals), "parities:", {d % 2 for d in dvals})

# Claim 5: both==60 -> both_in_H >= 34
ante5 = [w for w in worlds if w['both'] == 60]
print("C5 antecedent worlds:", len(ante5),
      "min xH:", min(w['xH'] for w in ante5) if ante5 else None)

# Claim 6: bonly_H == 12 -> overall B-only >= 16
ante6 = [w for w in worlds if w['bonly_H'] == 12]
print("C6 antecedent worlds:", len(ante6),
      "min overall B-only:", min(w['bonly'] for w in ante6) if ante6 else None)

# Claim 7: max neither == 29?
print("C7 max neither:", max(w['neither'] for w in worlds))

# Claim 8: exists world with B-only==4 and A-only==3
hits8 = [w for w in worlds if w['bonly'] == 4 and w['aonly'] == 3]
print("C8 feasible:", len(hits8) > 0, hits8[:1])

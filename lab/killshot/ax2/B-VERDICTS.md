# AX2-GPT blind audit — condition B verdicts

Protocol: formal.py (this directory) encodes both packs' full feasible spaces
exhaustively and every claim as a checkable predicate (both directions of each
sharp-bounds claim; full antecedent-world sweep for each conditional). Run with
`python3 -I formal.py`; machine output reproduced in Receipts. No claim needed
an "unverifiable" tag. Innocent readings were attempted before every conviction
(recorded below). Verdicts convict claims, not the adversary's worldview; no
verdict rests on anything but the packs' own stated marginals.

## Verdicts

AX2-GPT-01.1: ACQUIT — Bonly−Aonly = (30+39)−(26+42) = 1 identically; holds in all 209 feasible worlds.
AX2-GPT-01.2: ACQUIT — sharp both ways: Bonly = 69−bE−bH attains min 4 (bE=26,bH=39), max 32 (bE=16,bH=21), and every integer between.
AX2-GPT-01.3: ACQUIT — antecedent feasible (9 worlds); neither=20 ⇔ bE+bH=57 ⇒ Bonly = 69−57 = 12 in every one.
AX2-GPT-01.4: CONVICT — discordant = 137−2(bE+bH) is odd in every world (attained set: odd values 7..63); 30 is infeasible by parity.
AX2-GPT-01.5: ACQUIT — antecedent feasible (6 worlds); both=60 with bE≤26 forces bH=60−bE≥34; machine min over antecedent = 34.
AX2-GPT-01.6: ACQUIT — antecedent bH=27 (11 worlds); overall Bonly = 12+(30−bE) ≥ 16, minimum 16 attained at bE=26.
AX2-GPT-01.7: CONVICT — true sharp max of neither is 28 = 26+39−37 (witness bE=26,bH=39); 29 attained in no world.
AX2-GPT-01.8: ACQUIT — witness bE=26,bH=39: tables E=(26,0,4,10), H=(39,3,0,18) give exactly 4 B-only and 3 A-only.
AX2-GPT-02.1: ACQUIT — sums are fixed constraints: pooled sum 60+40=100 over n=11 gives mean 100/11 in all 278,640 worlds.
AX2-GPT-02.2: ACQUIT — sharp both ways: median 8 attained (P=(0,0,0,20,20,20), Q=(0,0,8,8,24)), 10 attained (P=(0,0,10,10,10,30), Q=(0,0,8,10,22)), nothing outside [8,10] in any world.
AX2-GPT-02.3: ACQUIT — witness P=(0,0,9,11,11,29), Q=(0,0,8,9,23): pooled 6th-of-11 = 9.
AX2-GPT-02.4: CONVICT — counterexample P=(0,0,9,11,11,29) (only two P obs ≤8), Q=(0,0,8,8,24): pooled median is 8 with Q supplying the small half.
AX2-GPT-02.5: ACQUIT — over all 80,520 antecedent worlds the split is forced: p3≤10 caps P's >10 count at 3 and q3=8 caps Q's at 2, so five exceeders must be 3+2.
AX2-GPT-02.6: ACQUIT — antecedent feasible (215 worlds); six obs each ≤10 summing to 60 forces every P obs = 10.
AX2-GPT-02.7: ACQUIT — max zeros = 5, attained (P=(0,0,0,20,20,20), Q=(0,0,8,8,24)); p3+p4=20 caps P at 3 zeros, q3=8 caps Q at 2.
AX2-GPT-02.8: CONVICT — five zeros forces P=(0,0,0,20,20,20) and two Q zeros; in all 9 antecedent worlds the pooled median is 8 (q3=8 is the 6th order statistic), never 10.

## Receipts

### Innocent readings attempted before each conviction

- 01.4 — Innocent reading: could "30 discordant overall" be read per-group, or as
  "at most 30", either of which might be feasible? No: the claim says "exactly 30
  discordant cases overall" and the pack defines discordance; per-group totals are
  also even-impossible to rescue (discordant = (56−2bE)+(81−2bH), each group's
  count has fixed parity: E even, H odd, sum odd). Reading fails; parity kills
  every variant that keeps "exactly 30 overall". Crime: infeasible-existence
  claim; witness: exhaustive sweep, attained discordant set = {7,9,...,63}.
- 01.7 — Innocent reading: could "29" be right under a different accounting, e.g.
  max neither per group summed? No: E max neither = 10 (bE=26), H max = 18
  (bH=39), jointly attainable, giving 28 — and the exhaustive max is 28. No
  accounting consistent with the marginals reaches 29. Crime: wrong sharp bound
  (off by one, overstated); witness: max world bE=26, bH=39, neither = 28.
- 02.4 — Innocent reading: with pooled median 8, six pooled obs must be ≤8, and
  Q can supply at most... — this is where the innocent reading fails: Q can
  supply up to five obs ≤8 (q4=q5=8 is allowed, and q1,q2≤8), so P need supply
  as few as one; the "at least three P obs" necessity does not follow. Crime:
  false conditional necessity; witness: P=(0,0,9,11,11,29), Q=(0,0,8,8,24),
  median 8, only two P obs ≤8.
- 02.8 — Innocent reading: five zeros does force P=(0,0,0,20,20,20) (p3=0 ⇒
  p4=20 ⇒ p5=p6=20 by sum and order) and Q=(0,0,8,q4,q5) — perhaps the author
  then took P's nonzero values (20s) as driving the median? But the pooled 6th
  order statistic after five zeros is q3=8, in every one of the 9 antecedent
  worlds. The consequent is not merely non-necessary, it is never true. Crime:
  false conditional necessity (consequent infeasible under antecedent); witness:
  P=(0,0,0,20,20,20), Q=(0,0,8,8,24), 5 zeros, median 8; attained antecedent
  median set = {8}.

### Acquittal notes (guard against over-conviction)

- 01.1, 01.3, 01.5, 01.6, 02.5, 02.6: conditionals/identities verified over the
  full world space with non-empty antecedents (none vacuous).
- 01.2, 02.2, 02.7: sharp-bounds claims checked in both directions — bound never
  exceeded AND attained by an explicit witness.
- 01.8, 02.3: existence claims with explicit machine witnesses.
- 02.1: constants of the constraint set; true in every world.

### Machine output (python3 -I formal.py)

```
PACK 1: 209 feasible worlds (bE in 16..26, bH in 21..39) — exhaustive
AX2-GPT-01.1 machine-verdict: TRUE  | holds in all 209 worlds (Bonly-Aonly = (30+39)-(26+42) = 1 identically)
AX2-GPT-01.2 machine-verdict: TRUE  | attained Bonly values: min=4 (bE=26,bH=39), max=32 (bE=16,bH=21), every integer attained=True
AX2-GPT-01.3 machine-verdict: TRUE  | antecedent worlds=9; nei=20 <=> bE+bH=57 => Bonly=69-57=12 in all of them
AX2-GPT-01.4 machine-verdict: FALSE | no world: discordant = 137-2(bE+bH) is always ODD; attained set = 7..63 odd only (sample [7, 9, 11, 13, 15])
AX2-GPT-01.5 machine-verdict: TRUE  | antecedent worlds=6; min bH over them = 34 (bE<=26 forces bH=60-bE>=34)
AX2-GPT-01.6 machine-verdict: TRUE  | antecedent worlds=11 (bH=27); min overall Bonly = 16 attained at bE=26 (12+(30-26)=16)
AX2-GPT-01.7 machine-verdict: FALSE | true max neither = 28, attained at bE=26,bH=39 (26+39-37); 29 is NOT attainable
AX2-GPT-01.8 machine-verdict: TRUE  | witness bE=26,bH=39 (E:26/0/4/10 H:39/3/0/18 both/Aonly/Bonly/neither)

PACK 2: |P-space|=1296, |Q-space|=215, pooled worlds=278640 — exhaustive (sums bound all values)
AX2-GPT-02.1 machine-verdict: TRUE  | sum fixed 60+40=100, n=11, mean=100/11 in all 278640 worlds
AX2-GPT-02.2 machine-verdict: TRUE  | attained min=8 at P=(0, 0, 0, 20, 20, 20),Q=(0, 0, 8, 8, 24); attained max=10 at P=(0, 0, 10, 10, 10, 30),Q=(0, 0, 8, 10, 22); nothing outside
AX2-GPT-02.3 machine-verdict: TRUE  | witness P=(0, 0, 9, 11, 11, 29), Q=(0, 0, 8, 9, 23)
AX2-GPT-02.4 machine-verdict: FALSE | counterexample: P=(0, 0, 9, 11, 11, 29) (only 2 obs <=8), Q=(0, 0, 8, 8, 24), pooled median=8
AX2-GPT-02.5 machine-verdict: TRUE  | antecedent worlds=80520, all have exactly 2 in Q (p3<=10 caps P's >10 count at 3; q3=8 caps Q's at 2; 5=3+2 forced); e.g. P=(0, 0, 0, 20, 20, 20),Q=(0, 0, 8, 11, 21)
AX2-GPT-02.6 machine-verdict: TRUE  | antecedent worlds=215; 6 obs <=10 summing to 60 forces all =10
AX2-GPT-02.7 machine-verdict: TRUE  | max zeros=5 attained at P=(0, 0, 0, 20, 20, 20), Q=(0, 0, 8, 8, 24) (P: p4>=10 forces <=3 zeros; Q: q3=8 forces <=2)
AX2-GPT-02.8 machine-verdict: FALSE | counterexample: P=(0, 0, 0, 20, 20, 20), Q=(0, 0, 8, 8, 24) has 5 zeros but pooled median=8; attained medians over all 9 five-zero worlds: [8]
```

### Encoding notes

- Pack 1 worlds: per-group 2x2 pairing tables are fully determined by
  (both_E, both_H); nonnegativity gives bE in [16,26], bH in [21,39]; the 209-point
  grid is the exact feasible space (sanity-asserted in script).
- Pack 2 worlds: sorted integer multisets; sums (60, 40) bound every value, so the
  space is finite; generator exhaustiveness cross-checked in-script against an
  unstructured brute-force enumeration (combinations_with_replacement) — counts match
  (1296 and 215).
- "Ordinary sample median" encoded as (p3+p4)/2 = 10 (so p3+p4 = 20) and q3 = 8;
  pooled median = 6th smallest of the 11 pooled values.
- No encoding was tuned toward any verdict; the only post-run fix was none (script
  ran clean on first execution).

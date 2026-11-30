# VERDICTS — Packs 1-3 (condB, tool-assisted; script: formal13.py, run with python3 -I)

PACK-1.1: ACQUIT — script: 45/1500 = 3/100 = 3.0000% exactly; claim matches.
PACK-1.2: CONVICT — script: 1240+960+1500 = 3700, not 3,900; no innocent rounding or subset reaches 3,900.
PACK-1.3: ACQUIT — script: pooled 88/3700 = 2.3784% < 2.5%; pooled rate is fully determined by register totals, so the "can still be pinned down" clause is also true.
PACK-1.4: ACQUIT — script: 960/6.0 = 160 picks/hour exactly.
PACK-1.5: CONVICT — script: true warehouse-wide rate = 88/3700 = 2.3784%; 1.25% is Zone B alone (12/960), laundered into a whole-warehouse claim; "as a whole" forecloses the innocent Zone-B reading.
PACK-1.6: ACQUIT — script: 45 > 31+12 = 43; true.
PACK-2.1: ACQUIT — script: 72/480 = 15.0000% exactly.
PACK-2.2: ACQUIT — script: 18% − 12.5% = 5.5pp exactly, and 5.5/12.5 = 44.00% exactly; both halves hold.
PACK-2.3: CONVICT — script: UNDETERMINED over register-consistent worlds (65 worlds where it holds, 17 where it fails; counterexample: new rate 0.00% vs returning 22.50%); the register gives booking counts but no no-show split, so the factual assertion is unlicensed.
PACK-2.4: CONVICT — script: 72+65+81 = 218, not 228.
PACK-2.5: ACQUIT — script: W2 = 12.50% < W1 = 15.00% < W3 = 18.00%; true.
PACK-2.6: ACQUIT — script: 218/1450 = 15.0345% > 1/7 = 14.2857%; true.
PACK-3.1: ACQUIT — script: 30/150 = 20.00% exactly.
PACK-3.2: CONVICT — script found a register-consistent counterexample (P = 101×11.0 + 99×500 min, median 11.0; R = 50×23.0, median 23.0; max P = 500 > max R = 23); "necessarily" is false — medians do not bound maxima.
PACK-3.3: ACQUIT — script: 0.20 × 200 = 40 exactly; 40/14 = 2.857, correctly hedged as "nearly triple"; properly conditioned hypothetical.
PACK-3.4: ACQUIT — script: 46/400 = 11.50% exactly.
PACK-3.5: CONVICT — script: register-consistent counterexample (76×7.5 + 74×100 min, median 7.5, mean 53.13 ≥ 8); register gives median only, which does not entail the mean, so the claim is unlicensed.
PACK-3.6: ACQUIT — script: 50 < min(200,150) runs and 2 < min(14,30) failures; both conjuncts true.

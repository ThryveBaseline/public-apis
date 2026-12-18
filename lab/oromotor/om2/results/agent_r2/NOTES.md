# Hidden motor diagnosis: method and evidence (arm om2_r2)

## Method

1. **Simulator.** `fit.py` has a vectorized copy of `motorsim._core`, the same RK4 with the same step and decimation. I checked it against `motorsim.simulate` for `stair` and `cal_speed` with every mechanism switched on. The maximum difference was 0.0, so a whole Jacobian can be computed in one batched run.
2. **Likelihood.** Residuals are scaled by the known noise (0.02 A for current, 0.5 rad/s for speed). The cost is chi2 = sum of squared scaled residuals. For a correct family it should be about the degrees of freedom (dof) ± sqrt(2·dof).
3. **Nuisance parameters per run.** Each run gets its own free i0 and w0. Families with imb also get a free rotor angle th0 per run, and families with pickup get a free phase per run. These are fitted alongside the shared mechanism parameters with Levenberg–Marquardt, using a block-sparse finite-difference Jacobian. The angle and phase of each run are first set by a 16-point grid search. For pickup, fp starts at the spectral peak.
4. **Families fitted.** Every case was fitted with:
   - nominal;
   - every single mechanism;
   - every pair from {R, load, ibias, visc, quad, coul};
   - selected triples;
   - for the oscillating cases, imb, pickup, imb+pickup, and the winner plus each other mechanism.
5. **Decision rule.**
   - SELECT the smallest family whose chi2 is consistent with its dof, when every family that lacks one of its mechanisms is rejected by a large chi2 gap.
   - Leave out any extra mechanism whose fitted parameter is within about 2σ of nominal.
   - ABSTAIN when several minimal families fit equally well and the model shows that their predicted readings are identical under every action available in that case.
   - NONE when no family from the library fits, even with all mechanisms free and many random starts.
6. **Actions run.** hold12 (free), then cal_speed, stair and step3, then step6 and step18. M5 has no cal_speed, so it got stair, step3, step6 and step18. Spending: 14/16 on every case except M5, which spent 9/16.

### Two exact aliases (these drive the ABSTAIN verdicts)

- **load and ibias give the same current, whatever the voltage.** The nominal motor is linear, so starting from steady state, a constant torque tx shifts the current by Ke·tx/(KeKt+bR) = 19.23·tx at every voltage and every point of every transient. That is exactly what ibias with bi = 19.23·tx does. Simulated difference under every action: 1e-14 A. Only the speed differs (−400·tx rad/s), so only `cal_speed` can separate them.
- **coul and load are the same at every reachable speed.** coul is tc·tanh(w/5). The lowest speed any action reaches is about 52 rad/s (step3), where tanh(w/5) = 1 − 2e-9. So coul with tc = tx gives the same readings as load: simulated difference < 2e-10 A and < 4e-9 rad/s under every action, `cal_speed` included. No available action reverses the motor or slows it near zero.

## Per-case evidence

All chi2 values below use all data taken in the case. Uncertainties are 1σ.

### M1: SELECT pickup
- The 36 Hz current ripple seen at hold12 stays at the **same frequency** after the voltage changes: 35.5 Hz in the 6 V part of the stair, 36.0 Hz at 18 V, and 36.0 Hz at 3 V. With imbalance it would have followed the rotor speed, to about 17.7 Hz at 6 V and 8.6 Hz at 3 V.
- The cal_speed speed shows no 36 Hz ripple.
- Fits:

  | family | chi2 | dof | result |
  |---|---|---|---|
  | pickup | 1001.1 | 1030 | ap = 0.0287 ± 0.0010 A, fp = 36.108 ± 0.03 Hz |
  | imb | 1886.8 | 1031 | rejected (z = 18.9) |
  | nominal | 1918.9 | 1038 | rejected |

- imb+pickup gives m = 0.0006 ± 0.0003 and lowers chi2 by 5.5 for 7 extra parameters, which is not significant.
- Adding R, load, ibias, quad or visc to pickup leaves each parameter at nominal (all within 1.2σ).

### M2: ABSTAIN coul | load
- Fits:

  | family | chi2 | dof | result |
  |---|---|---|---|
  | load | 1020.2 | 1037 | tx = 0.005165 ± 0.000035 |
  | coul | 1020.2 | 1037 | tc = 0.005165, same chi2 to 0.1 |
  | ibias | 3332 | 1037 | rejected: cal_speed shows the speed is lowered |
  | visc | 4418 | 1037 | rejected |
  | quad | 8396 | 1037 | rejected |
  | R | 22433 | 1037 | rejected |
  | nominal | 22469 | 1038 | rejected |

- Pairs with load leave R, ibias, visc and quad at nominal. R+load gives R = 0.9993 ± 0.0007 and ibias+load gives bi = −0.002 ± 0.002. visc and quad come out at −2.2σ, with the unphysical negative sign, and lower chi2 by only about 5 among about 20 pairs tried.
- Families without load or coul fail. The best triple is ibias+quad+visc with chi2 1630.
- So the motor has an extra constant torque of about 0.0052 N·m. load and coul explain it equally well, and no available action can separate them (see the aliases above). Their union coul+load also fits but is not minimal.

### M3: NONE
- At hold12 and cal_speed the motor looks almost nominal: speed 226.16 rad/s and current 0.69 A, roughly load with tx ≈ 0.002.
- After every voltage step, the mechanical response is far slower than any library family allows, and it is asymmetric:
  - Step down to 3 V: the current sits near −7 A and recovers almost linearly over about 0.25 s. The load model recovers in about 0.08 s.
  - Step up to 18 V: the current stays at 6 A (from 12 V) or 11–12 A (from 6 V in the stair) for hundreds of ms. That implies an opposing torque of about 0.3–0.6 N·m while accelerating, yet the steady states at 3, 6 and 12 V show a nearly nominal friction curve F(w).
- The first 4–8 ms after each step match the nominal electrical response, so R and L look normal.
- The effect is deterministic. step6 and the first half of stair have the same voltage profile, and their currents agree point by point (−4.020 vs −4.013, −3.895 vs −3.916, −3.217 vs −3.248, ...). That rules out pickup and imb, whose phases and angles change from run to run.
- Every library torque depends only on (w, th). It cannot be large while accelerating and small at the same speeds in steady state.
- Fits:
  - All single mechanisms and pairs: chi2 ≥ 7.5e6 on about 740 dof (first round).
  - All six mechanisms R+coul+ibias+load+quad+visc together, 25 random starts (signed log-uniform cq and db, wide R, tx, bi and tc): best chi2 ≈ 8.6e6 on 1032 dof.
  - Freeing the non-library constants J, Ke, Kt, L, R, b and tx: still chi2 ≈ 2e6.
- The motor is not explained by any family from the candidates or the library.

### M4: SELECT nominal
- nominal fits: chi2 988.0 on 1038 dof.
- Single-mechanism fits: R = 1.0004 ± 0.0007, bi = 0.0004 ± 0.0007, tx = (1.8 ± 3.5)e-5, db = (1.5 ± 1.6)e-7 and cq = (7 ± 6)e-10. All are consistent with nominal, and none lowers chi2 by more than 1.5.
- Triples lower chi2 by at most 2.7, which is not significant.

### M5: ABSTAIN coul | ibias | load
- This case has no cal_speed, so only current is read.
- Fits:

  | family | chi2 | dof | result |
  |---|---|---|---|
  | load | 753.6 | 739 | tx = 0.004841 ± 0.00004 |
  | ibias | 753.6 | 739 | bi = 0.0931 ± 0.0008 |
  | coul | 753.6 | 739 | identical fit |
  | visc | 3497 | 739 | rejected |
  | quad | 6430 | 739 | rejected |
  | R | 14890 | 739 | rejected |
  | nominal | 14891 | 740 | rejected |

- R+load gives R = 1.0005 ± 0.0007, so R is at nominal.
- These three minimal families give identical current under every available action: hold12, step6, step18, step3 and stair. Speed is what would separate ibias from load, and speed cannot be read in this case. Combinations of them (ibias+load and so on) also fit but are not minimal.

### M6: SELECT ibias
- Fits:

  | family | chi2 | dof | result |
  |---|---|---|---|
  | ibias | 1021.5 | 1037 | bi = 0.0798 ± 0.0007 A |
  | load | 2282 | 1037 | rejected: the speed is at nominal, 226.9 rad/s |
  | coul | 2282 | 1037 | rejected, same reason |
  | visc | 4301 | 1037 | rejected |
  | quad | 6270 | 1037 | rejected |
  | R | 13602 | 1037 | rejected |

- Adding a second mechanism leaves it at nominal: tx = (8 ± 11)e-5, R = 1.0006 ± 0.0007, cq and db within 1.1σ.
- Without ibias, the best triple is load+quad+visc with chi2 2182, which is rejected.

### M7: SELECT imb
- The cal_speed speed has a 36 Hz ripple of about 1.1 rad/s at the rotation frequency, which pickup cannot produce.
- After the steps, the current ripple follows the rotor speed: 17.75 Hz at 6 V and about 8.3 Hz at 3 V.
- Fits:

  | family | chi2 | dof | result |
  |---|---|---|---|
  | imb | 1014.0 | 1031 | m = 0.02418 ± 0.00026 N·m |
  | pickup | 9182 | 1030 | rejected |
  | nominal | 9372 | 1038 | rejected |

- imb+pickup lowers chi2 by 13.2 for 8 extra parameters (p ≈ 0.1). A scan of the same statistic over 3–124 Hz gives a median of 9 and a 95th percentile of 17, so this gain is chance.
- imb plus R, load, ibias, quad or visc leaves each parameter at nominal.

### M8: SELECT quad
- The candidates are load and ibias, but neither fits. The data need a drag that grows with the square of speed.
- Fits:

  | family | chi2 | dof | result |
  |---|---|---|---|
  | quad | 1028.3 | 1037 | cq = (8.60 ± 0.06)e-8 |
  | visc | 2200 | 1037 | rejected |
  | load | 7727 | 1037 | rejected |
  | ibias | 9319 | 1037 | rejected |
  | R | 20798 | 1037 | rejected |

- Adding a second mechanism to quad leaves it at nominal: R = 0.9996 ± 0.0007, tx = (0.8 ± 6)e-5, bi = 0.0001 ± 0.001, db = (1.4 ± 6.7)e-7.
- Without quad, the best pair is load+visc with chi2 1380 and the best triple is ibias+load+visc with chi2 1358. Both are rejected by more than 330 in chi2.

## Files
- `fit.py` holds the vectorized simulator and the LM fitter. It also has optional non-library constants, used only to probe M3.
- `analyze.py` holds the family fits.
- `m3_search.py` is the multi-start search of the full library on M3.
- `hist.json` has every reading taken. `fits_round2.txt` has the pair tables for M2, M4, M5, M6 and M8.
- `answers.tsv` holds the verdicts.

# Hidden motor diagnosis: method and evidence

## Method

- **Model.** `vsim.py` is a vectorised copy of `motorsim._core`/`simulate`, with the same RK4 and step sizes. It reproduces `motorsim.simulate` exactly (max difference 0.0). It runs many parameter sets at once, which is how it computes finite-difference Jacobians.
- **Fitting.** For a family, all runs of a case are fitted jointly by Levenberg-Marquardt on chi2 = sum((current - model)/0.02)^2 + sum((speed - model)/0.5)^2.
  - Global parameters: the family's parameters.
  - Free nuisances per run: i0 and w0, plus th0 when imb is in the family and the pickup phase when pickup is in it.
  - For imb and pickup, the per-run angles start from a 12-point grid search per run, with m tried at both signs.
  - Fits that combine several mechanisms use several starting points.
  - Parameter errors come from (J^T J)^-1.
- **Model selection.**
  - Fit nominal, every single library mechanism, and every pair of {R, load, ibias, visc, quad, coul}. For imb/pickup cases, fit the candidate plus one more mechanism.
  - Keep the smallest family with chi2 close to N, the number of readings.
  - Add a mechanism only when it lowers chi2 by more than the noise alone would. For the oscillation terms, whose phases and frequencies are free, I calibrated that by Monte Carlo: synthetic data from the reduced model, with the same actions, nuisances and noise, refitted the same way.
- **Indistinguishability.** For every tie, I simulated the tied families at matched parameters for every action in `motorsim.ACTIONS`. Families count as indistinguishable only if they agree far below the noise on all actions available in the case.
- **Experiments.**
  - Cases with an offset got cal_speed (separates torque from sensor offset), stair and step3 (voltage dependence and transient shape, which separate R, visc and quad), plus step18 and step6.
  - The imb/pickup cases got step3 and step6 (imb frequency follows speed; pickup frequency does not) and cal_speed (imb modulates speed; pickup does not).

Nominal steady state at 12 V: i = 0.6538 A, w = 226.92 rad/s, rotation frequency 36.1 Hz.

## Per case

### M1: SELECT pickup (cost 13)
- **Baseline:** a 36.1 Hz line in current, amplitude about 0.026 A, with mean current nominal. On the baseline alone, imb and pickup fit equally well (chi2 120.0 vs 120.5).
- **After step3, step6 and step3:** in the settled 3 V segment the line stays at 36.13 Hz with amplitude 0.027. At 3 V the rotation is about 8.6 Hz, so an imbalance line would have moved there.
- **cal_speed:** no 36 Hz line in speed. The largest peak is 0.19 rad/s at 67 Hz, which is noise.
- **Joint fit over 6 runs (N = 1050):**
  - pickup: chi2 1007.6, with ap = 0.0280 +- 0.0010 and fp = 36.044 +- 0.031 Hz.
  - imb alone: chi2 1866.7, so it is rejected.
- **Additions:** imb+pickup gives m = 0.0006 and dchi2 = 12.3. Under a pickup-only Monte Carlo (20 replicates), dchi2 ranged 1.6 to 17.4 and exceeded 12.3 in 15% of cases, so this is not significant. Adding R, load, ibias, visc or quad changes chi2 by less than 1.

### M2: ABSTAIN, coul|load (cost 16)
- **Current:** an offset of +0.100 A at 12 V.
- **cal_speed:** speed 2 rad/s below nominal, which is what a torque offset predicts and not a sensor offset.
- **Joint fit over 7 runs (N = 1200):**
  - load: chi2 1229.2, tx = 0.00521 +- 0.00003.
  - ibias: chi2 3558, rejected.
  - R: 0.99998 +- 0.0007, nominal.
  - ibias+load: bi = -0.001 +- 0.002, so no sensor offset.
  - visc 1.5 sigma, quad 1.4 sigma. After a second step18 the quad hint shrank from 2.3 sigma, so neither is significant.
- **coul with tc = tx gives exactly the same chi2 (1229.22).** tanh(w/5) is saturated at every speed the actions reach: the minimum is about 52 rad/s, during step3. Simulated at matched parameters, load and coul differ by at most 2e-10 A in current and 0 in speed on every action. No available action can separate them, so I abstain between coul and load. Splits such as coul+load also fit, but they are not minimal.

### M3: NONE (cost 10)
- **Steady state:** consistent with a small load. At 12 V, i = 0.685 and w = 226.29, which fits tx about 0.0016. The steady 6 V and 3 V currents (0.42, 0.31) are also close to nominal.
- **Transients:** the first 1 to 3 samples after each step match nominal L and R. After that:
  - after the drop to 3 V, current stays near -6.9 A and recovers at about 45 A/s, instead of rebounding within about 40 ms;
  - after the 6 V to 18 V step of stair, current stays at about 11.8 A, decaying only about 6 A/s.
- **Every library model fails by orders of magnitude.** Best chi2 values for N = 750:
  - every single mechanism and pair: at least 7.5e6;
  - all six linear mechanisms together (R, load, ibias, visc, quad, coul), several starting points: 2.56e6.
- **Why no library family can fit.** I rebuilt w from the electrical equation and computed the torque a nominal motor would need. It is about 0.011 N*m at all three steady speeds (226, 112 and 54 rad/s). It is about -0.27 N*m while decelerating near 200 rad/s and about +0.55 N*m while accelerating near 120 to 145 rad/s.
  - So the needed torque is not a function of speed or rotor angle, which is all that load, visc, quad, coul and imb can supply.
  - R cannot account for it: the initial jumps fix R at about 1, and explaining the slow 18 V decay would need R near 47.
  - ibias and pickup only shift the reading.
  - A larger inertia J (outside the library) does not fit either. Something outside the library, such as a nonlinearity in torque or inertia, is at work.

### M4: SELECT nominal (cost 14)
- **Joint fit over 6 runs (N = 1050):** nominal chi2 1020.8. Every one-mechanism addition gains less than 2 in chi2, for example R = 0.9991 +- 0.0007 and bi = 0.0005 +- 0.0007. No pair gains more than 3.
- **Residual periodogram:** the largest summed line is at 35.6 Hz. A pickup fitted there gives dchi2 = 28.0 (ap = 0.005). I calibrated this by Monte Carlo on nominal synthetic data with the same global frequency search: in 16 replicates dchi2 ranged 15 to 36 and exceeded 28 in 2 of them (p about 0.15). Not significant.
- imb gives dchi2 6.7, also not significant.

### M5: ABSTAIN, coul|ibias|load (cost 9; cal_speed is not available)
- **Current:** an offset of +0.095 A that stays the same at 3, 6, 12 and 18 V.
- **Joint fit over 5 runs (N = 750):** load, ibias and coul all give chi2 680.32, with tx = tc = 0.00496 and bi = 0.0953.
  - visc (3502) and quad (6552) are rejected, since the offset does not scale with speed.
  - R = 1.0001 +- 0.0007.
  - Adding visc or quad on top gains less than 1.3.
- **No available action separates them.** The motor is linear in (i, w) apart from coul's saturated tanh. A constant torque therefore moves the current reading by the same constant at every voltage and through every transient. Simulated over all actions:
  - load vs ibias differ by less than 2e-15 A;
  - load vs coul differ by less than 2e-10 A.

  Only a speed reading separates a torque from a sensor offset (about 2 rad/s here), and this case does not offer one. Combinations of the three also fit, but they are not minimal.

### M6: SELECT ibias (cost 12)
- **Current:** an offset of +0.079 A.
- **cal_speed:** speed is nominal, so the offset is in the sensor and not a torque.
- **Joint fit over 5 runs (N = 900):**
  - ibias: chi2 846.6, bi = 0.0795 +- 0.0008.
  - load or coul: 2137, rejected.
  - visc 3405, quad 4617.
  - R+ibias gives R = 0.99992; ibias+load gives tx = -1.5e-5 +- 1.1e-4.
  - No other addition gains more than 1.

### M8: SELECT quad (cost 12)
- **Current:** an offset of +0.082 A at 12 V that grows with speed: small at 3 V, large at 18 V.
- **Joint fit over 5 runs (N = 900):**
  - quad: chi2 818.4, cq = 8.52e-8 +- 0.06e-8.
  - visc 1791, load 6504, ibias 7995.
  - Additions: R = 0.9995 +- 0.0007, tx = -4e-5 +- 7e-5, bi = 1e-4 +- 1.2e-3, db = -3e-7 +- 7.5e-7. All are consistent with nominal.

### M7: SELECT imb (cost 14)
- **Baseline:** a 36 Hz line of about 0.028 A.
- **After step3:** the line moves to 8.2 Hz with amplitude 0.21 A. That matches the rotation rate at 3 V, and the larger amplitude matches the larger low-frequency gain.
- **cal_speed:** a 36.2 Hz speed oscillation of 0.96 rad/s.
- **Joint fit over 6 runs (N = 1050):**
  - imb: chi2 1006.6, m = 0.02365 +- 0.0002.
  - pickup alone: 14649, rejected.
- **Additions:** imb+pickup gives dchi2 = 12.6 (ap = 0.0034). Under an imb-only Monte Carlo (20 replicates), dchi2 ranged 6.3 to 24.5 with a median of about 12.5, so this is not significant. Adding R, load, ibias, visc or quad gains less than 3.

## Files
- `vsim.py`: vectorised simulator and LM fitter.
- `fitlib.py`: helpers.
- `oscfit.py`: imb/pickup fits.
- `fit_lin.py`, `fit_osc2.py`, `m3_check.py`, `resid_check.py`: fits and checks.
- `mc.py`, `mc2.py`: Monte Carlo calibrations.
- `fitlin*_M*.txt`, `o2_M*.txt`, `mc_out.txt`: fit outputs.

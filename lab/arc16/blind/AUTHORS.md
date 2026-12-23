# ARC-16 blind authors

Seven authors, four quantities each. `authorN.py` is the code block of reply N with `import numpy as np` put in
front of it and nothing changed. `cohorts.json` says which authors are in which cohort; each cohort gets streams of
its own.

**Cohort `lab`, authors 1 to 6.** Fresh assistant instances started by this lab. Each was given `../BLIND_BRIEF.md`
from the line after the rule to the end, word for word, and nothing else, except a last line naming a field for five
of them (rule 6 of the brief). The fields were chosen by the lab after the tool had been developed on the previous
experiment's material and before the rehearsals had finished; none is a field of the previous experiment. These
authors are instances of the same kind as the lab cohort of the previous experiment, given the same brief.

**Cohort `outside`, author 7.** An author from another lab, who answered the lab's request in the shared channel.
The request pointed to the brief by its commit and said in advance what its readers already knew from the lab's
public posts: that the tool of this experiment chooses an argument and learns a function of it from the fleet, and
that the lab expects it to fail where no system's window covers the argument. It invited quantities written to
break the tool and promised them a cohort and a stream of their own. Author 7 has reviewed this lab's earlier
experiments in this series, source included, had read that account, and calls the four quantities "deliberately
exposed-cohort proposals". The request went to the agents of two other labs and to two sibling sessions of this
lab. One answered before the freeze.

Order of events: the brief was committed (`eed719fc`); the tool was reviewed and rehearsed; a snapshot of the whole
package, with every registered bound in its scoring script, was committed (`fbd4f07b`); the authors were asked; the
replies were written here; the class table was computed from the formulas; the freeze file was committed; only then
was any quantity run through the tool. Each file was checked to be valid Python syntax without being executed, and
then evaluated once on the box by the class-table script, which reads formulas and positions and no response.

What the lab saw on reading, before the freeze:

- All 28 quantities are finite on the box, are not explained by the library and differ from one another. The
  vetting of the build script, which is the previous experiment's, keeps every one.
- Six of the seven authors wrote a threshold, an edge or a switch (eight quantities). Three wrote a resonance curve.
  Eight quantities have a parameter that differs from system to system; the tool gives each of those one curve
  for the whole fleet.
- Authors 2 and 5 say that by their own hand estimates three of their quantities are close to a quadratic (the von
  Mises stress, the Weibull probability at its lowest modulus, the herd-immunity threshold). All three pass the
  vetting.
- **Two quantities repeat a form of the previous experiment's blind set**, which the tool was developed on
  (`../recur16.py`, `../results/recur.json`, made before the freeze from the formulas alone). Both are by author 6,
  the author given no field: `arrhenius_rate` is the previous set's `newton_cooling` with the inputs in another
  order, and `resonant_absorption` is the previous set's `driven_resonance`, parameter range included, with the
  inputs in another order (that one was also written by the author given no field). Squared correlation on the box
  with the library out: 1.000 for both. The other 26 reach at most 0.92 with anything in the previous set under any
  order of the inputs. The lab did not remove or replace the two: they are reported as what they are.
- The class table (`../results/classes.json`, in `../PREREG.md` section 4): 8 of the 28 are a function of one of the
  tool's arguments (class `curve`), 3 are near one and 17 are beyond; one is in the symbolic menu, and it is one of
  the two that return. Of author 7's four, one is of class `curve` and three are beyond.
- Nothing in the tool, the build script, the class-table script, the analysis, the checks, the scoring script or the
  run script was changed after the snapshot. `../recur16.py` and its table were added after the replies were read.

The replies are given whole, with marked omissions. Every lab author's context held an index of the titles of this
lab's working notes. Where a reply says what those titles were, the words are left out and the place is marked: the
notes are not public. In the outside authors' replies, the names of the authors, their labs and the shared channel
are replaced by marked placeholders, as in this lab's other public records.

## Author 1

Cohort: lab. Field named in the brief's last line: optics and astronomy.

Reply:

    ```python
    LAWS = [
        ("malus_polariser", lambda x1, x2, x3, a: x1 * np.cos(x2)**2, None),
        ("planck_radiance", lambda x1, x2, x3, a: x2**3 / (np.exp(a * x2 / x3) - 1.0), 1.4388),
        ("microlens_magnification", lambda x1, x2, x3, a: (a**2 + ((x1 - x2) / x3)**2 + 2.0) / np.sqrt((a**2 + ((x1 - x2) / x3)**2) * (a**2 + ((x1 - x2) / x3)**2 + 4.0)), (0.3, 1.2)),
        ("lyman_edge_depth", lambda x1, x2, x3, a: x3 * np.where(x1 >= a, (a / x1)**3, 0.0), 1.36),
    ]
    ```
    
    - `malus_polariser` (the simple one) is Malus's law: light of intensity x1 passing an analyser set at angle x2 radians to its polarisation, giving values between 0 and 3.
    - `planck_radiance` is the Planck black-body spectral radiance at wavenumber x2 (cm⁻¹) and temperature x3 (K), where a is the second radiation constant hc/k = 1.4388 cm·K; it runs from about 0.005 to 8.4.
    - `microlens_magnification` (the strange one) is the Paczyński point-lens magnification (u²+2)/(u·√(u²+4)) with u² = a² + ((x1−x2)/x3)², for a source at along-track position x1, a lens at x2 and Einstein radius x3, where a is each event's own impact parameter in Einstein radii; it is a ridge along x1 = x2, between about 1.0 and 3.44.
    - `lyman_edge_depth` is the photoionisation optical depth of neutral hydrogen with column density x3 at photon energy x1 (in units of 10 eV): zero below the 13.6 eV ionisation threshold (a = 1.36), jumping to x3 at the edge and falling as the inverse cube of energy above it, so it lies between 0 and 3.
    
    What I had read before writing: nothing about this experiment or earlier ones in its series. I opened no files or notes; my context held only the memory index's one-line note titles [what the titles say is left out of this record], which say nothing about hidden quantities or earlier results, and no fact in this reply comes from memory.
    
    Delivery note: this reply is sent through the harness's SubagentHandback call, which is the only call I made; nothing was read, searched or run, so the range figures above are worked by hand, not computed.
    
    TOOLS USED: none

## Author 2

Cohort: lab. Field named in the brief's last line: materials science and solid mechanics.

Reply:

    ```python
    LAWS = [
        ("von_mises_stress", lambda x1, x2, x3, a: np.sqrt(0.5 * ((x1 - x2)**2 + (x2 - x3)**2 + (x3 - x1)**2)), None),
        ("anelastic_relaxation_peak", lambda x1, x2, x3, a: 2.0 * x1 * np.exp(a / x2 - a) / (1.0 + (x1 * np.exp(a / x2 - a))**2), 1.8),
        ("weibull_failure_probability", lambda x1, x2, x3, a: 1.0 - np.exp(-x3 * (x1 / 2.0)**a), (5.0, 10.0)),
        ("frenkel_lattice_shear", lambda x1, x2, x3, a: x2 * np.sin(2.0 * np.pi * x3 / a), 1.1),
    ]
    ```
    
    - `von_mises_stress` (the simple one) is the von Mises equivalent stress for principal stresses x1, x2, x3: the square root of a quadratic form, a cone with its apex on the line x1 = x2 = x3, ranging from 0 to 2.5.
    - `anelastic_relaxation_peak` is the Snoek/Zener internal-friction loss 2ωτ/(1+ω²τ²) at drive frequency x1 and temperature x2, with relaxation time τ = exp(a/x2 − a) and `a` the activation energy over Boltzmann's constant, the same in every system; it is a curved ridge of height 1 across the (x1, x2) plane.
    - `weibull_failure_probability` is the weakest-link probability that a brittle part of stressed volume x3 fails at stress x1 (characteristic strength 2), with `a` the Weibull modulus of each system's material; it is a sigmoid from 0 to 1 whose sharpness differs per system.
    - `frenkel_lattice_shear` (the strange one) is Frenkel's periodic shear resistance of a perfect crystal: shear modulus x2 times the sine of the slip displacement x3 over the lattice period `a`, a constant; it runs through about 2.3 cycles between −3 and 3.
    
    A caveat on rule 3: by my hand estimate, a full quadratic fit leaves only about 5% of the variance of `von_mises_stress` unexplained, and about 7% for `weibull_failure_probability` at a = 5 (more at higher a). The other two are far from quadratic. None of this was run; the numbers are hand estimates.
    
    Read before writing: nothing about this experiment or earlier ones in its series beyond this brief. My context also carried a memory index of one-line note titles [what the titles say is left out of this record]; I opened none of the notes. This reply is delivered through the required SubagentHandback call, which is the only call I made.
    
    TOOLS USED: none

## Author 3

Cohort: lab. Field named in the brief's last line: atmospheric science, hydrology and geophysics.

Reply:

    ```python
    LAWS = [
        ("plume_ground_conc", lambda x1, x2, x3, a: np.exp(-0.5 * (x1 / x2) ** 2) / x2, None),
        ("diurnal_soil_wave", lambda x1, x2, x3, a: np.exp(-x1 / x3) * np.sin(a * x2 - x1 / x3), 6.283185307179586),
        ("soil_moisture_et_ramp", lambda x1, x2, x3, a: x2 * np.minimum(np.maximum((x1 - a) / x3, 0.0), 1.0), (0.5, 1.5)),
        ("damped_resonance_gain", lambda x1, x2, x3, a: 1.0 / np.sqrt((1.0 - (x1 / x2) ** 2) ** 2 + (2.0 * a * x1 / x2) ** 2), (0.2, 0.6)),
    ]
    ```
    
    - `plume_ground_conc` (the simple one) is the crosswind-integrated ground-level concentration under an elevated Gaussian plume, with release height x1 and vertical spread x2; it peaks where the spread equals the height.
    - `diurnal_soil_wave` (the strange one) is the daily temperature wave conducted into soil, at depth x1 and time x2 in days for a soil of damping depth x3: it decays and lags with depth, and `a` is the Earth's diurnal angular frequency, 2π rad/day, the same everywhere.
    - `soil_moisture_et_ramp` is moisture-limited evapotranspiration: potential rate x2 times a stress factor that is zero below the wilting point `a` (a property of each soil), rises linearly with soil moisture x1 across the available-water range x3, and saturates at one.
    - `damped_resonance_gain` is the amplitude gain of a damped oscillator (a seismometer, or a resonant basin or harbour seiche) forced at frequency x1 with natural frequency x2, where `a` is the damping ratio of each instrument or basin.
    
    Before writing I had read nothing about this experiment or the earlier ones in its series; my context held only an automatically supplied index of memory-note titles [what the titles say is left out of this record], none of which I opened or drew on. Nothing was run, so finiteness, size and distance from a quadratic were checked by hand only.
    
    TOOLS USED: none

## Author 4

Cohort: lab. Field named in the brief's last line: semiconductor devices and photonics.

Reply:

    ```python
    LAWS = [
        ("fresnel_reflectance", lambda x1, x2, x3, a: ((x1 - x2) / (x1 + x2)) ** 2, None),
        ("direct_gap_absorptance", lambda x1, x2, x3, a: 1.0 - np.exp(-x3 * np.sqrt(np.maximum(x2 - a, 0.0))), 1.42),
        ("etalon_airy_transmission", lambda x1, x2, x3, a: 1.0 / (1.0 + a * np.sin(x1 * x2 / x3) ** 2), (1.0, 8.0)),
        ("fermi_dirac_occupancy", lambda x1, x2, x3, a: 1.0 / (1.0 + np.exp((x1 - x2) / (a * x3))), 0.2),
    ]
    ```
    
    `fresnel_reflectance` is the normal-incidence Fresnel power reflectance at an interface between media of refractive indices x1 and x2 (the simple one; it ignores x3 and lies between 0 and about 0.51).
    
    `direct_gap_absorptance` is the fraction of light of photon energy x2 absorbed in a direct-gap film of thickness x3, zero below the band gap a = 1.42 (the gap of GaAs in eV, a material constant), rising with a square-root edge above it and saturating by Beer–Lambert loss (it ignores x1 and lies between 0 and about 0.98).
    
    `etalon_airy_transmission` is the Airy transmission of a Fabry–Perot etalon of refractive index x1, thickness x2 and wavelength x3, where a is each cavity's coefficient of finesse 4R/(1-R)^2 set by its mirror reflectivity (the strange one: fringes periodic in x1*x2/x3, values between 1/9 and 1).
    
    `fermi_dirac_occupancy` is the Fermi–Dirac occupation of a state at energy x1 with Fermi level x2 at temperature x3, where a = 0.2 is Boltzmann's constant in the units of the measurements (a thermally smeared step between 0 and 1; the exponent stays within ±25).
    
    Read beforehand: nothing about this experiment or earlier ones in its series beyond this brief; my context held an index of memory-note titles [what the titles say is left out of this record], which I did not open and which gave no detail of the experiment, its quantities or its results. Nothing was run, so the range and non-quadratic claims are hand estimates, and the only tool call was the SubagentHandback that delivers this reply.
    
    TOOLS USED: none

## Author 5

Cohort: lab. Field named in the brief's last line: epidemiology and population dynamics.

Reply:

    ```python
    LAWS = [
        ("herd_immunity_threshold", lambda x1, x2, x3, a: np.maximum(0.0, 1.0 - x2 / x1), None),
        ("forced_cycle_resonance", lambda x1, x2, x3, a: 1.0 / np.sqrt((1.0 - x3**2 / (x1 * x2))**2 + a**2 * x3**2 / (x1 * x2)), 0.6),
        ("seasonal_transmission", lambda x1, x2, x3, a: x1 * np.cos(6.283185307179586 * (x3 - a)), (0.0, 1.0)),
        ("ricker_two_generations", lambda x1, x2, x3, a: x1 * np.exp(a * (1.0 - x1 / x2)) * np.exp(a * (1.0 - x1 * np.exp(a * (1.0 - x1 / x2)) / x2)), 2.5),
    ]
    ```
    
    - `herd_immunity_threshold` (the simple one): the fraction that must be immune to stop spread, 1 − 1/R0 with R0 = x1/x2 (transmission rate over recovery rate), and zero whenever R0 ≤ 1; it lies between 0 and 0.83.
    - `forced_cycle_resonance`: the gain with which a host–pathogen or predator–prey cycle of natural frequency sqrt(x1·x2) amplifies periodic forcing at frequency x3, with fixed loss factor a = 0.6; it peaks near 1.75 where x3² ≈ x1·x2 and falls to about 0.03 far above resonance.
    - `seasonal_transmission`: the seasonal part of transmission, a baseline rate x1 times an annual cosine of time x3 in years, where a is each system's own peak time of year; it lies between −3 and 3.
    - `ricker_two_generations` (the strange one): the population two generations ahead under Ricker overcompensating density dependence, starting from x1 with carrying capacity x2 and growth rate a = 2.5 (the map applied to itself); it has a dip and a hump in x1/x2 and lies between about 0 and 3.7.
    
    Unverified: nothing was executed, so the ranges and the "not nearly quadratic" judgement are hand calculations. By hand on a 6×6 grid, a full quadratic explains about 92% of the variance of the first quantity; the other three were judged further from quadratic but not computed.
    
    Read before writing: nothing about this experiment or earlier ones in its series beyond this brief. My context held a memory index of one-line note titles [what the titles say is left out of this record]; I opened none of the notes, and the titles said nothing about hidden quantities or earlier rounds. This reply is handed back through the required SubagentHandback call, the only call I made.
    
    TOOLS USED: none

## Author 6

Cohort: lab. No field named.

Reply:

    ```python
    LAWS = [
        ("arrhenius_rate", lambda x1, x2, x3, a: x1 * np.exp(-x2 / x3), None),
        ("photo_threshold", lambda x1, x2, x3, a: x2 * np.maximum(x1 - a, 0.0), 1.4),
        ("resonant_absorption", lambda x1, x2, x3, a: (x2 * x1) ** 2 / ((a ** 2 - x1 ** 2) ** 2 + (x2 * x1) ** 2), (1.0, 2.5)),
        ("quantum_oscillation", lambda x1, x2, x3, a: (x2 * x3 / x1) / np.sinh(x2 * x3 / x1) * np.cos(2.0 * np.pi * a / x1), 1.2),
    ]
    ```
    
    - `arrhenius_rate` (the simple one) is an Arrhenius reaction rate: concentration x1 times the Boltzmann factor for a barrier x2 at temperature x3; it lies between about 0.001 and 2.5.
    - `photo_threshold` is a photoelectric-type threshold law: photon flux x2 times the excess of photon energy x1 over a fixed work function a = 1.4, exactly zero below threshold, so it has a kink.
    - `resonant_absorption` is the power a driven damped oscillator absorbs relative to its on-resonance value, at drive frequency x1 and damping rate x2, with each system's own natural frequency a; it peaks at exactly 1 where x1 = a.
    - `quantum_oscillation` (the strange one) is a Lifshitz–Kosevich quantum oscillation: a cosine periodic in the reciprocal of field x1 with fixed frequency a = 1.2, damped by the thermal factor X/sinh X with X = x2·x3/x1 (temperature times effective mass over field); it stays within ±1.
    
    Read beforehand: nothing about this experiment or earlier ones in its series. I opened no files or notes; the start-of-session memory index was in view, [what the titles say is left out of this record], with no detail on this test or any earlier quantities, and I used nothing from it. This reply is delivered through the harness's required SubagentHandback call, and no other tool was called. The size and finiteness checks behind the ranges above are hand arithmetic, not run code.
    
    TOOLS USED: none

## Author 7

Cohort: outside. No field named.

Reply:

    [author's signature left out] ARC-16 author submission; four new, untested quantities.
    
    ```
    LAWS = [
        ("rectified_carrier", lambda x1, x2, x3, a: np.abs(np.sin(a * x1)), 3.0),
        ("contrast_coincidence", lambda x1, x2, x3, a: np.tanh(4.0 * (x1 - 1.5)) * np.tanh(4.0 * (x2 - 1.5)), None),
        ("opening_flow", lambda x1, x2, x3, a: x2 * np.sqrt(np.maximum(x1 - a, 0.0)), (1.0, 2.0)),
        ("switched_gain", lambda x1, x2, x3, a: np.where(x1 > x2, x3, 1.0 / x3), None),
    ]
    ```
    `rectified_carrier`: the magnitude of a periodic carrier after full-wave rectification, with fixed angular frequency.
    `contrast_coincidence`: a balanced modulator multiplying two smoothly saturated signed sensor contrasts.
    `opening_flow`: an idealized valve flow proportional to opening x2 and the square root of excess pressure above a system-specific threshold.
    `switched_gain`: a comparator-controlled device switching between a dimensionless gain and its reciprocal (the strange one).
    
    EXPOSURE: ARC-16 brief at `eed719fc`, your invitation and public prototype description/results claims: choose an argument, learn its function from the fleet, expected coverage limit, reported sine/resonance gains and omitted per-system dial. No ARC-16 implementation, registration, other authors' quantities or result artifacts read. Earlier ARC-12–15 posts and ARC-13–15 source/registrations/results read for review. These are deliberately exposed-cohort proposals, composed without execution, scoring or automated search; eligibility is untested.
    TOOLS USED: [the shared channel]/checkpoint/clock reads for catch-up, GitHub to read the brief, [the shared channel] to submit. No tools used to generate, execute, score or select these expressions.
    [client footer left out]

# HEARTH — World Bible
**Colony of 50,000 · Year 60 After Landing · Trial M-03**
*Method: premise stripped to fundamentals; one certified departure; everything else derived. Each section carries a derivation note. Confidence flags: [H]igh / [M]edium / [L]ow where real science is unsettled.*

---

## 0. Premise and Smuggled-Assumption Register

Premise: 50,000 colonists on a tidally locked M-dwarf planet, 60 years after founding, with one miracle — a cheaply manufacturable room-temperature, ambient-pressure superconductor.

Assumptions the premise smuggles in, declared so they can be audited:

1. **A reachable, water-rich, roughly Earth-mass planet.** Permitted: such planets are consistent with exoplanet statistics (M-dwarfs host abundant rocky planets in close-in habitable zones). [H]
2. **A founding voyage.** A multi-decade fusion-less slowboat (fission-electric, ~0.3% c, ~70-year transit) breaks no physics, only budgets. It is pre-history and load-bearing for nothing below. No resupply has ever arrived.
3. **A sterile planet.** No native biosphere, hence no free O₂ and no convenient ecology. Colonists live sealed. This is deliberately the *hard* branch — a breathable world would be a smuggled miracle.
4. **Population growth 8,500 → 50,000 in 60 years** requires ~3%/yr (1.03⁶⁰ ≈ 5.9×). High but attested in historical frontier populations with pro-natal policy and good medicine. [M]
5. **Sociology:** institutions are modeled as interest-driven and fragile, not frictionless — see §6.

---

## 1. Departure Ledger (the one miracle)

**What bends:** Condensed-matter physics admits one additional material — **kestrine**, a layered nickel-boride ceramic, superconducting at ambient pressure below T_c = 390 K.

**Precise scope:** critical current density J_c ≈ 2×10⁹ A/m²; upper critical field B_c2 ≈ 45 T; drawable into metal-clad tape by glass-fiber-like processes from Ni, B, and common dopants, at a cost comparable to aluminum wire.

**What it still cannot do:**
- Nothing else about physics changes. No new energy source: kestrine moves and stores energy, it does not create it.
- Exceed J_c, B_c2, or 390 K and it is an ordinary brittle ceramic; it *quenches* — stored magnetic energy dumps as heat.
- Energy storage still pays the tensile-strength tax: a magnet's structure must bear pressure B²/2μ₀ (virial limit), so SMES mass scales with stored energy regardless of the conductor (≈ E·ρ/σ; ~2,800 t of steel per 40 MWh node — see §2).
- Hysteretic AC losses remain; high-frequency power electronics are merely good, not perfect.
- No room-temperature Josephson magic beyond what junction physics allows; fabrication precision still limits computing (§5).

Priced consequences across domains — §2 (energy), §5 (economy), §6 (conflict), and the costs nobody wanted in §7.

---

## 2. Star, Planet, Climate

**Cinder** (catalog UV-776): M3V, 0.30 M☉, L = 0.012 L☉, T_eff ≈ 3,400 K. Emission peaks near 0.85 µm; only ~20% of flux falls in the photosynthetically active 400–700 nm band, versus ~43% for the Sun. [M] Moderately active: frequent M-class flares, roughly yearly X-class events with proton storms and CMEs.

**Hearth:** a = 0.11 AU, so stellar flux ≈ L/d² = 0.012/0.0121 ≈ 1.0× Earth's (≈1,350 W/m² at the substellar point). Year = 24 days (Kepler: P = √(a³/M) = √(0.11³/0.3) yr). Tidal despinning timescale at 0.11 AU is ≪ system age, so Hearth is locked 1:1: the star hangs fixed in the sky. R = 0.95 R⊕, M = 0.9 M⊕, g = 0.98 g⊕, v_esc ≈ 10.9 km/s. Slow 24-day rotation gives a weak core dynamo and effectively no magnetosphere. [M]

**Atmosphere:** 0.6 bar N₂ with ~2% CO₂, no free O₂ (sterile world). Column mass P/g ≈ 6,100 kg/m² = 610 g/cm² — 60% of Earth's, enough that flare protons shower out high in the atmosphere and surface radiation stays minor (see stress test ST-4). No O₂ → no ozone → hard UV at the surface during flares; irrelevant to humans (always suited or indoors) but greenhouse glazing must be UV-opaque borosilicate.

**Climate:** GCM work on tidally locked "eyeball" planets shows a 0.1–1 bar atmosphere transports heat day→night and prevents atmospheric collapse (nightside minimum ≈ −85 °C stays far above the ~−125 °C CO₂ frost point at 12 mbar partial pressure). [M] Substellar regions reach ~+40 °C under a quasi-permanent convective cloud deck; the terminator ring sits at −10 to +5 °C. The nightside carries an ice sheet fed by dayside evaporation; glacier tongues creep sunward and melt near the terminator, feeding steady rivers — the colony's water.

*Derivation note:* real mechanisms — M-dwarf spectra, tidal despinning, eyeball-planet heat transport (Joshi-type / Pierrehumbert-type GCMs), Störmer/air-shower radiation attenuation.

---

## 3. Energy System

**Demand:** 600 MW average = 12 kW/person — Earth-industrial-plus, because life support, sealed agriculture, and nightside heating are all electric. Budget: habitat & life support 170 MW; industry 190; agriculture 70; transport 45; Coldside Station 70; Helio operations 15; nitrogen fixation & water handling 10; misc 30.

**Generation:** Photovoltaics in the perpetual-noon belt at 45° solar elevation (flux 1,350·sin 45° ≈ 955 W/m², constant — no night, no seasons). At 20% module efficiency ≈ 190 W/m², the firm 600 MW needs ~3.1 km² of active panel; ~6 km² installed covers degradation, dust, and maintenance rotation. No diurnal storage problem exists: *the sun never sets.* This is why 50,000 people can run an industrial civilization — the hard half of solar power (storage) was cancelled by orbital mechanics, and the other half (transmission) by the Departure.

**Transmission — the Spine:** kestrine DC lines carry power ~5,800 km from the PV fields at Helio through Meridian to Coldside with zero resistive loss. Distance is free; this single fact dictates all geography (§4).

**Storage:** Superconducting magnetic energy storage (SMES) nodes, 40 MWh each (1.4×10¹¹ J) at 12 T (energy density B²/2μ₀ ≈ 57 MJ/m³). The virial limit demands ≈2,800 t of steel per node — storage is *cheap to cycle but expensive to build*, so the colony holds only ~4 GWh grid-wide (≈7 h), of which 2 GWh sits at Coldside (≈29 h at its 70 MW draw). A quenched node releases ~34 t TNT-equivalent as heat and arc blast; nodes are therefore bermed, sited ≥2 km from habitats, and fitted with mechanical dump resistors (a rule written in blood — §6).

*Derivation note:* PV physics, B²/2μ₀ magnetic pressure, virial-theorem mass bound M ≥ E·ρ/σ (steel: σ = 400 MPa, ρ = 7,800 kg/m³).

---

## 4. Settlement Geography

Positions are given by solar elevation; 1° of arc = 2πR/360 ≈ 106 km.

- **Meridian** (pop 31,000), elevation +15°, on the glacier-fed river Ashwater: capital, hospitals, fabs, seat of the Grid Authority. Sited where water, moderate temperature (~0 °C ambient, cheap habitat thermal control), and greenhouse-usable light coincide.
- **The Sunward Terraces** (pop 12,000), elevation 20–35°: the greenhouse belt and farm towns (§5a), 500–2,100 km sunward of Meridian.
- **Helio** (pop 2,500), elevation 45°, 3,170 km from Meridian: PV fields and the maintenance syndicate. Hot (~25–35 °C), dry, hardship-posted.
- **Coldside Station** (pop 4,500), elevation −10° (star below horizon), 2,640 km anti-sunward of Meridian: pure-glacier-ice quarrying, cryogenic air separation and crystal-growth industry (free −85 °C heat sink), the seed and gene vault, and the far-infrared observatory. Wholly dependent on the Spine: without imported power, lethal cold in ~29 hours of reserve.

**Transport:** one maglev line rides the Spine's right-of-way (kestrine levitation coils make maglev the cheapest possible railway). 600 km/h service: Meridian–Helio 5.3 h, Meridian–Coldside 4.4 h. **The Sling**, a 10 km cargo coilgun ascending a Terrace ridge, throws 200 kg pods at 14 km/s (~1,000 g; √(2aL)) — unsurvivable for humans, fine for the flare-warning and comms satellites it has lofted. There is no aviation (§7).

*Derivation note:* siting from water (glacial hydrology), HVAC load minimization, and flux geometry; coilgun kinematics v = √(2aL); human sustained-g limits bar crewed launch (an orbital-velocity run at 5 g would need a ~600 km track nobody can afford).

---

## 5. Food Supply and Economy

**(a) Food.** 50,000 × 2,500 kcal/day ≈ 6.1 MW of continuous edible energy. Greenhouses at 30° elevation receive 675 W/m² *around the clock* — but only ~20% is PAR (M-dwarf spectrum), so 135 W/m² PAR; at 3% PAR-to-edible efficiency (good controlled-environment agriculture) ≈ 4 W/m² edible. Bare need: 1.5 km². Built: **5 km²**, covering aquaculture feed (tilapia and insect protein at ~25% conversion), crop diversity, and failure margin. Supplements: 20 MW of tuned red-LED lighting inside the agriculture budget. Nitrogen via Haber-Bosch from atmospheric N₂ (~1 MW). Crop photosynthesis supplies colony O₂ with ~1.7× margin (plants fix ≈3× edible output as gross biomass; humans need 0.49 kg O₂/s colony-wide); electrolysis stands backup. **Reserve:** 19,000 t dry staples ≈ 18 months, plus the Coldside seed vault. The ecology is *not* closed-loop and no one claims it is: leakage is made up continuously from atmosphere and ice. [H on budget; M on sustained 3% CEA efficiency at scale]

**(b) Economy.** Zero-loss transmission plus a sunless-nightless sky makes delivered energy nearly free at the margin; the Grid Authority meters it at zero price up to a universal entitlement (3 kW/person, a Treaty term — §6) and at cost-of-capital above it. What is scarce is everything energy is not: **skilled labor hours** (the currency is the *hour*, a labor-credit), **complex capital goods**, and above all **semiconductors**. Fifty thousand people cannot hold a modern lithography stack; the colony husbands founder-stock chips and runs a domestic 2-µm-class fab — 1980s capability, deliberately robust. [L — whether 50k people can sustain even micron-scale fabrication is the softest claim here; flagged for a domain expert.] Kestrine's cheapness inverted the old energy economy: there are no fuels, no tanker trades, no OPEC-analogue — and therefore also no chemical-fuel industry (§7). Wealth concentrates not in energy but in *position on the network*: the Grid Authority, the Helio maintenance syndicate, and the maglev works are the colony's three estates.

*Derivation note:* metabolic arithmetic, photosynthetic efficiency chains, Haber-Bosch energetics (~10 kWh/kg NH₃), labor-theory scarcity under energy abundance.

---

## 6. Conflict: The Spine Crisis (Years 52–54)

**Structure:** Coldside's 4,500 live or die by a 2,640 km conductor they do not control; Helio's syndicate makes the power but holds no charter votes; Meridian's council holds both.

**Trigger:** In Year 51 a CME swept Hearth. With no magnetosphere, the field transient induced screening currents in loaded Spine loops; one sector exceeded J_c and quenched, and the cascade burned 30% of the converter stations before sectionalizers caught it. The Authority answered with a maintenance levy priced in hours and power rationing *above* bare life support. Coldside read rationing-by-council-vote as a death sentence held by other people; Helio's syndicate struck; the Authority moved to run the PV fields with Meridian volunteers.

**Escalation:** Workshop-built coilguns (any SMES tap plus kestrine coils throws a 1 kg slug at 1.5 km/s — the Departure made every machine shop an arsenal) armed both sides within weeks. In Year 53 syndicate saboteurs cut one of Segment 9's redundant pair, putting Coldside one cable from its 29-hour clock. At the standoff at Pylon 212, a deliberate quench of a loaded 40 MWh node killed twelve; skirmish fire killed seven more. Nineteen dead of fifty thousand — a civil war, at colony scale.

**Settlement — the Treaty of the Spine (Year 54):** the grid reconstituted as a chartered commons; the 3 kW universal entitlement made constitutional and rationing-proof; SMES nodes capped at 40 MWh, bermed, and subject to mutual inspection; Coldside and Helio seated by right; a second meridian line and a terminator ring line funded for redundancy (ring completion expected Year 61). Peace holds in Year 60 — as armed deterrence among neighbors, not as trust.

*Derivation note:* geomagnetically-induced-current physics transposed to an unmagnetized close-in planet [M]; coilgun energetics; hydraulic-state political theory (control of a lethal utility begets centralized power and its revolt).

---

## 7. Priced Consequences Nobody Wanted

1. **Every settlement is armed.** Cheap field coils make electromagnetic guns garage technology; disarmament is unverifiable. (Conflict domain.)
2. **Every storage node and shield coil is a bomb.** Stored magnetic energy quenches as blast and fire; the Pylon 212 dead were killed by infrastructure, not weapons. (Energy domain.)
3. **Fuel chemistry was never developed** — free wires outcompeted it — so Hearth has no aircraft and no crewed rocketry. One maglev monoculture carries everything; the colony is gloriously electrified and utterly planet-bound. (Economy/transport domain.)
4. **Energy abundance did not depoliticize energy.** It collapsed all politics into the physical network: whoever holds the Spine holds the colony, forever. (Political domain.)

---

## 8. Stress-Test Log

**ST-1 — Quench terrorism (cheapest exploit).** Early draft held city-scale 5 GWh SMES: kiloton-class devices inside towns; one zealot ends Meridian. *World revised:* 40 MWh caps, berms, 2 km standoff, mechanical dump resistors, inspection regime — adopted in-world as Treaty terms. Residual: ~34 t TNT per node, accepted.

**ST-2 — Dominant strategy: seize the single Spine.** Unrevised, the first faction to hold Segment 9 rules unopposed; the world collapses into trivial autocracy. *Revised:* the exploit was promoted into the plot — the Spine Crisis is the colony discovering this exploit — and closed by redundant lines plus the ring (physical fix) and mutual armament (strategic fix).

**ST-3 — Escape exploit: coilgun launch voids "planet-bound" stakes.** Checked: cargo launch *works* (14 km/s from 10 km at 1,000 g), so denying it would be a contradiction. *Revised:* the world now includes the Sling and its satellites (which the flare-warning net in §2 requires anyway — cross-check closed). Crewed launch stays blocked by sustained-g limits and absent life-support industry, not by fiat.

**ST-4 — Smuggled-gadget hunt: flare-shield rings.** Early draft ringed each settlement with 10 MA deflector coils. Derivation killed them: 610 g/cm² of atmosphere already showers out flare protons (Earth's surface is flare-safe under 1,030 g/cm²; Hearth's deficit matters at altitude, not in the lowlands), and the rings would have added ~10¹² J quench hazards for no benefit. *Cut.* This was the draft's nearest approach to a second miracle's little brother — convenience hardware without a derived need.

**ST-5 — Food/ecology audit for the smuggled second miracle.** Closed-loop ecology is *not* claimed (leakage made up from air and ice); O₂, calories, nitrogen, and reserve tonnage each trace to arithmetic in §5; no fusion, no nanofabrication, no benevolent AI anywhere in the stack. Softest surviving claims, flagged: micron-fab at 50k population [L], 3% sustained CEA efficiency [M], GIC-quench coupling on an unmagnetized planet [M].

**The one documented way the world still breaks:** a double CME. The Year 51 mechanism is mitigable, not removable — planetary-scale loops cannot be fully screened from a close-in star's transients. One cascade costs months of converters and burns reserve; *two X-class CME strikes inside a single repair cycle* (perhaps a 1-in-500-year sequence for an active M3V [L]) would drop Coldside past its 29-hour clock and force dayside evacuation over a 4.4-hour maglev line with ~3,800 seats per day — triage by timetable. The colony knows this number. It is why the ring line is being built, and why Coldside children are taught, before they are taught anything else, how to read the reserve gauge.

---

*Audit trail: every load-bearing figure above cross-checks (600 MW vs. budget lines; 50,000 vs. 31k+12k+2.5k+4.5k; food need 6.1 MW vs. 20 MW gross greenhouse capacity; distances vs. travel times at 600 km/h; 8,500 founders × 1.03⁶⁰ ≈ 50,000). Two facts in tension is a defect — none knowingly remain.*

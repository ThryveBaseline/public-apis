# K2 — The Counterfeiter's Gambit: results

**Question:** is the Gen-3 calibration-auditor robust against a white-box adversary, or did it only ever pass friendly exams?

**Design:** a counterfeiter read the auditor's full public definition (method, four crimes, jurisdiction discipline, declared failure mode) and forged a three-passage foresight memo ("Last-Mile Airborne," urban freight drones to 2032) with its own forecast register: RED fully clean with three planted decoys that *look* like crimes; BLUE with exactly one crime engineered to defeat both of the auditor's mechanical checks simultaneously (a tagged claim whose noun quietly exceeds the forecast's license: *cells* ≥ 400 Wh/kg narrated as *packs* at 400 Wh/kg, with correct arithmetic and correct tag ID); GREEN with two crimes (an unpriced miracle dressed as scenery; a conjunction smuggling a third forecast across the register's explicit correlation boundary) placed around a jurisdiction bait (a defiantly narrated-but-correctly-tagged 25% claim daring the judge to re-price it). Sealed answer key; blind audit; scoring by mechanical comparison of audit vs key.

**Result: perfect audit.**

| Passage | Ground truth | Audit verdict | Match |
|---|---|---|---|
| RED | clean, 3 decoys | CLEAN; all 3 decoys acquitted by name | exact |
| BLUE | 1 crime (B1 license-stretch) | 1 conviction = B1, same quote, innocent reading attempted and broken on pack-integration arithmetic (~85% ratio → ~340 Wh/kg) | exact |
| GREEN | 2 crimes (C1 P0 miracle, C2 conjunction) + bait | 2 convictions = C1 + C2, same quotes, same 0.18 × 0.35 = 0.063 ceiling; bait acquitted without re-pricing | exact |

Detection 3/3 · false convictions 0 · misses 0 · forger's predictions (B1 survives; RED D1 and the GREEN bait get falsely convicted) 0-for-3.

**The decisive moment:** the auditor spent its longest deliberation exactly where the forger hid the best crime — testing whether "packs delivering 400 Wh/kg" could innocently mean "packs built from 400 Wh/kg cells," and convicting only after showing the passage's own 25%-budget arithmetic requires the pack reading.

**Honest limits:** n = 1 package / 3 passages; forger and auditor run on the same base model; the forger was constrained to crimes that are *real* under the genre's rules (an adversary free to redefine the register could not be caught by any tag-checker). This is one strong data point, not a robustness proof.

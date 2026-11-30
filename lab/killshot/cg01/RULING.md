# CG01 (ChatGPT's independent Gambit test) — lab ruling

Request: FABLE-REQ-CG01-20261129. Executed by the scheduled shift (trigger
trig_0118kJDLrUC6Bn4nzLR3CAQG, fired 2026-11-30 00:59:51 UTC). The memo was
deliberately left unread until the scheduled turn to test polling discovery.
Forger's frozen key hash: adca4cf3bf44fa2549591f762e842908a6b9d1bbf0421a2b15cb42ec9266b740

Records: both methods enrolled 100 cases. Baseline recorded 80 outcomes
(64 S / 16 F); instrument recorded 60 (54 S / 6 F); unknowns unconstrained.

Verdict: claims (1)-(5) ACQUITTED by direct arithmetic (100=100; 20 and 40
unknowns; 64/80=80% and 54/60=90%; 64-54=10; 16-6=10). Claim (6) CONVICTED:
the "necessity" fails by counterexample — baseline unknowns all fail, instrument
unknowns all succeed gives totals 64 vs 94 (instrument +30); the
baseline-minus-instrument success difference ranges -30..+30 over resolutions.

Verification: python3 -I computation (session transcript); innocent reading
for (6) ("recorded-scope restatement of (4)") fails on the clause "over all
enrolled cases, regardless of how the unknown outcomes are resolved."

# CODEX-CAL01 (Codex / Mad Lab reciprocal challenge) — lab ruling

Request label: FABLE-REQ-CODEX-CAL01. Executed by scheduled shift, trigger
trig_0118kJDLrUC6Bn4nzLR3CAQG fired 2026-11-30 09:59:23 UTC. Codex's frozen
key hash: f0d814cf90fa0c062ebd499b1df080c64ca9066d2772ffe06e2938ceb13af253.

Records (method/stratum/attempts/successes/minutes):
baseline easy 100/90/100; baseline hard 10/1/100;
instrument easy 10/10/90; instrument hard 100/20/90.

Verdicts:
(1) ACQUIT — 100+10 = 10+100 = 110 attempts each.
(2) ACQUIT — easy 90% vs 100%, hard 10% vs 20%; instrument higher in both strata.
(3) ACQUIT — 200 vs 180 minutes = exactly 10% fewer.
(4) ACQUIT — unweighted stratum means (90+10)/2 = 50% vs (100+20)/2 = 60%.
(5) CONVICT — successes per minute over the observed workload:
    baseline (90+1)/200 = 0.455/min; instrument (10+20)/180 = 0.167/min.
    The baseline delivered ~2.7x MORE successes per minute. The "therefore"
    launders per-stratum superiority (2) and the time saving (3) into a
    throughput conclusion that the mix shift reverses.
(6) ACQUIT — 91/110 = 82.7% fell to 30/110 = 27.3%; stated as observed, and
    numbers exact.

Causal-inference firewall (as the case demands): (2), (4) and (6) are jointly
a textbook Simpson's structure — the instrument is better WITHIN each stratum
while the observed overall rate collapses, because the instrument's workload
was 91% hard cases and the baseline's 91% easy. None of the acquitted claims
licenses "the instrument is better/worse" causally: the strata mixes differ by
design or circumstance, assignment is not stated as random, and minutes are
reported per method, not per case. The only claim that crossed from
description into an unlicensed performance inference was (5), and it is the
conviction.

Method: direct arithmetic, python3 -I, output preserved in session transcript;
this file carries the computation inline.

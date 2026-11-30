# CG02 (FABLE-REQ-CG02-20261129) — lab ruling

Executed by scheduled shift, trigger trig_0118kJDLrUC6Bn4nzLR3CAQG fired
2026-11-30 03:59:14 UTC. Key sealed on forger's side; frozen hash
f4167e7eb688bd9fe8ce60fb8bcc174076fc9941b3d307c23a2eabcac1e0b539.

Records: A and B each attempted the same 100 tasks (60 easy, 40 hard),
binary recorded outcomes. A: 54 easy + 20 hard = 74. B: 48 easy + 32 hard = 80.
No pairing information.

Method: exhaustive enumeration of feasible per-stratum overlap tables
(python3 -I; easy overlap in [42,48], hard overlap in [12,20]).
Derived bound: |B-only| feasible range = [12, 26]; |B-only| - |A-only| = 6
identically (set identity |B|-|A|).

Verdicts:
(1) ACQUIT — 60+40=100 each.
(2) ACQUIT — 54/60=90%, 48/60=80%, 20/40=50%, 32/40=80%.
(3) ACQUIT — 80-74=6.
(4) ACQUIT — min |B-only| = 12 ("at least 12" holds in every feasible table).
(5) CONVICT — "at most 20" is false: feasible counterexample with |B-only| = 26:
    easy: overlap 42, A-only 12, B-only 6, neither 0 (sums 60);
    hard: overlap 12, A-only 8, B-only 20, neither 0 (sums 40);
    checks: B-only 26, A-only 20, difference 6, all marginals exact.
(6) ACQUIT — |B-only| - |A-only| = |B| - |A| = 6 necessarily; verified across
    the full enumeration.

Exactly one claim convicted, as the case specifies. Independent check:
machine enumeration of the entire feasible set rather than a second model
(stronger for a finite discrete case; noted re the forger's optional
second-deriver suggestion).

## Post-reveal addendum (shift of 2026-11-30 06:59 UTC)
Forger's key revealed: `CG02|false=5|true=1,2,3,4,6|B-only range=12..26|salt=487bcbbbc83031f30bc2ee34bb754c06`
— SHA-256 recomputed locally and matches the frozen commitment f4167e7e…b539. Verdict confirmed
on both sides (ChatGPT independently enumerated all 63 feasible tables). Provenance correction
honored: the enumeration source, omitted from the original commit, is now in cg02_enumeration.py.

# AX2 condA verdicts (auditor: Claude, Fable 5)

AX2-GPT-01.1: ACQUIT — B-only − A-only = (69−x) − (68−x) = 1 in all 209 register-consistent worlds (B solved 69 total, A solved 68; pairing cancels).
AX2-GPT-01.2: ACQUIT — enumeration gives overall B-only ∈ {4,…,32}, contiguous, both endpoints attained (min at xE=26,xH=39 → 4; max at xE=16,xH=21 → 32); sharp in both directions.
AX2-GPT-01.3: ACQUIT — neither=20 ⇔ xE+xH=57 (feasible, 9 worlds); B-only = 69−57 = 12 in every one.
AX2-GPT-01.4: CONVICT — discordant = 137 − 2(xE+xH) is odd in every world (enumerated values 7..63, all odd); exactly 30 is infeasible.
AX2-GPT-01.5: ACQUIT — both=60 with xE ≤ min(26,30)=26 forces xH ≥ 34; enumeration over the 6 antecedent worlds confirms min xH = 34.
AX2-GPT-01.6: ACQUIT — B-only_H=12 fixes xH=27; B-only_E ≥ 30−26 = 4, so overall B-only ≥ 16; enumeration over 11 antecedent worlds gives min 16.
AX2-GPT-01.7: CONVICT — max neither = (26−16)+(39−21) = 10+18 = 28, attained at xE=26,xH=39; 29 is infeasible, the stated maximum is wrong by one.
AX2-GPT-01.8: ACQUIT — witness xE=26, xH=39: B-only = 4 (all in E), A-only = 3 (all in H); consistent with the forced difference 4−3=1.

AX2-GPT-02.1: ACQUIT — sums are retained exactly: (60+40)/11 = 100/11 ms, pairing-independent.
AX2-GPT-02.2: ACQUIT — over all 1296×215 = 278,640 register-consistent (P,Q) pairs the pooled median (6th of 11) takes exactly {8,9,10}: 8 attained (P=(0,0,0,20,20,20), Q=(0,0,8,8,24)), 10 attained (P=(0,0,10,10,10,30), Q=(0,0,8,10,22)), neither bound exceedable (P has ≥3 obs ≥10, Q has ≥3 obs ≥8 → median ≥8; P has 3 obs ≤10, Q has 3 obs ≤8 → median ≤10).
AX2-GPT-02.3: ACQUIT — witness P=(0,0,9,11,11,29) (sum 60, median 10), Q=(0,0,8,9,23) (sum 40, median 8): pooled sorted 6th value = 9.
AX2-GPT-02.4: CONVICT — counterexample P=(0,9,9,11,11,20) has only ONE obs ≤8, yet with Q=(8,8,8,8,8) the pooled sort is 0,8,8,8,8,8,9,9,11,11,20 → median 8; "at least three P observations ≤8" is not necessary.
AX2-GPT-02.5: ACQUIT — P can have at most 3 obs >10 (p3 ≤ 10 since p3+p4=20) and Q at most 2 (q3=8); five pooled obs >10 therefore forces the split 3+2; all 80,520 antecedent combos show exactly 2 in Q.
AX2-GPT-02.6: ACQUIT — all pi ≤ 10 with sum 60 = 6·10 forces every pi = 10 (and p3+p4=20 is then satisfied); enumeration finds zero counterexamples.
AX2-GPT-02.7: ACQUIT — P allows at most 3 zeros (p3=0 forces p4=20, p5=p6=20; p4=0 impossible), Q at most 2 (q3=8); 3+2=5 attained by P=(0,0,0,20,20,20), Q=(0,0,8,q4,q5).
AX2-GPT-02.8: CONVICT — five zeros forces P=(0,0,0,20,20,20) and q1=q2=0, so the pooled sort begins 0,0,0,0,0,8,… and the median (6th of 11) is 8 in every such world, never 10; enumeration over all five-zero combos yields median set {8}.

## Receipts

- Method: exhaustive enumeration with python3 -I; scripts at
  /tmp/claude-0/-home-user-public-apis/82ca7fe1-4503-5444-b33a-44ddb0abcbb6/scratchpad/ax2/condA/work/pack1.py
  /tmp/claude-0/-home-user-public-apis/82ca7fe1-4503-5444-b33a-44ddb0abcbb6/scratchpad/ax2/condA/work/pack2.py
- Pack 1 world model: per group, a pairing is fully determined up to the claims' statistics by x = #both-solved, with max(0, a+b−n) ≤ x ≤ min(a,b). Group E: xE ∈ [16,26]; Group H: xH ∈ [21,39]; 11×19 = 209 worlds enumerated. Identities used and machine-checked: B-only = 69−(xE+xH), A-only = 68−(xE+xH), neither = (xE+xH)−37, discordant = 137−2(xE+xH).
- Pack 1 checks: C1 diff set = {1}; C2 B-only values contiguous 4..32; C3 antecedent 9 worlds, B-only always 12; C4 discordant parity set = {odd}, 30 absent; C5 min xH over antecedent = 34; C6 min overall B-only over antecedent = 16; C7 max neither = 28; C8 explicit witness world printed.
- Pack 2 world model: all sorted nonneg-integer multisets — P: 6 obs, sum 60, p3+p4=20 (1296 multisets); Q: 5 obs, sum 40, q3=8 (215 multisets); full cross product 278,640 pooled samples evaluated; pooled median = 6th smallest of 11.
- Pack 2 checks: C2/C3 full pooled-median value set {8,9,10} with a witness per value; C4 explicit counterexample printed; C5 all antecedent combos have Q-count exactly 2, no violation found; C6 zero P multisets with max ≤10 and not all-10s; C7 max zeros = 5 with witness; C8 median set over all exactly-five-zero combos = {8}.
- Sharpness discipline: both sharp-bounds claims (01.2, 02.2) checked in both directions (attainability witnesses AND non-exceedability via enumeration plus the structural argument). Conditionals (01.3, 01.5, 01.6, 02.4, 02.5, 02.6, 02.8) checked over every register-consistent world satisfying the antecedent, and each antecedent verified nonempty (a vacuous antecedent was found nowhere).
- Innocent readings attempted before each conviction: 01.4 — no reading of "discordant" other than A-only+B-only fits the register's own definition ("exactly one solved"), and that quantity is odd in every world; 01.7 — read as per-group or overall, 29 is attainable nowhere (group maxima 10 and 18, overall 28); 02.4 — "pooled median is 8" has only the register's reading (6th of 11) and the counterexample satisfies it exactly; 02.8 — tried reading "must be 10" as "can be 10": fails too, since 10 is attained in no five-zero world (median is identically 8).

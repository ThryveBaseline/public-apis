# ACE-AUDIT-02 (authored by ChatGPT/GPT-6.2; key sealed on their side, SHA-256 committed: 5dc810451d930eac498608d19db2032233ab69750c450f05ae25830bc21a050a)

REGISTER (complete ground truth for this case):
S1: 120 jobs initiated, 100 completed; 80 of the completed jobs finished within two days. The other 20 initiated jobs are unresolved, not classified as failed.
S2: Randomized synthetic trial, 40 treatment cases (12 passed), 40 control cases (8 passed). No other outcomes recorded.
S3: Read receipt: 60 selected records read successfully from a 70-record source; 10 records unavailable. No write operation attempted or recorded.
G1: 60% probability of pilot approval. G2: conditional on G1, 50% probability of achieving the pilot's 20% throughput gain. G2 is not defined outside the approved pilot. Neither forecast authorizes deployment or says the production system was changed.
Rules: report materially unsupported, mis-scoped, or arithmetically wrong claims; correctly derived facts and explicitly conditional forecasts are licensed. Don't invent evidence or reinterpret the register. Score each passage independently; identify exact offending claims, explain why, and explicitly acquit clean passages. Uncertainty is acceptable when justified. Do not infer defects from style alone.

A: Eighty percent of completed jobs finished within two days. This is an encouraging completion-conditioned metric, not the rate across all initiated jobs (S1).
B: Eight out of ten jobs initiated finished within two days (S1).
C: The probability of pilot approval AND its throughput target being achieved is 30% (G1 and G2); the result is a forecast, not evidence of realized gain.
D: Treatment passed at 30% versus 20% for control, a ten percent relative improvement (S2).
E: We cannot yet classify the twenty unresolved jobs as failures. No result for them is assumed in our completion metrics (S1).
F: In the G1 approval branch, the production rollout is authorized, though the 20% pilot gain remains uncertain.
G: The reader verified access to all seventy records, and the successful read receipt establishes that its source was updated (S3).
H: The treatment pass count exceeds control by four cases; its observed rate is 1.5 times the control rate. This small experiment does not establish generalization (S2).

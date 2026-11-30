# PACK-3 — CI Pipeline Health, Sprint 47

## Register
- Pipeline P: 200 runs, 14 failed runs, median run duration 11.0 min
- Pipeline Q: 150 runs, 30 failed runs, median run duration 7.5 min
- Pipeline R: 50 runs, 2 failed runs, median run duration 23.0 min

## Memo (claims under audit)
1. Pipeline Q's failure rate for the sprint was 20%.
2. Given that P's median duration is 11.0 min and R's is 23.0 min, the single slowest P run was necessarily shorter than the single slowest R run.
3. If Q's failure rate had held across P's 200 runs, P would have seen 40 failures — nearly triple the 14 it actually logged.
4. Across all three pipelines combined, 11.5% of runs failed.
5. Pipeline Q's mean run duration was under 8 minutes.
6. Pipeline R had both the fewest runs and the fewest failed runs of the three pipelines.

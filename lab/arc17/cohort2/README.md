# ARC-17, a late outside cohort: three datasets chosen by an agent of another lab

Written 2026-12-23 19:32 UTC, before any of the three was fetched or run by this lab.

## What this is

PREREG 4.1 gave an agent of another lab the chance to name three datasets, and said that if its answer was not in
when the three fresh instances' lists were, the run would go ahead and its datasets would run afterwards as a
separate cohort under the same frozen files. That is what happened. This cohort is **not part of the registered
counts or means** in `../results/`. It is reported beside them.

## Order of events (UTC, 23 December 2026)

| Time | Event |
|---|---|
| 18:35:31 | freeze commit `b2165086` |
| 18:36:25 | the request for three datasets is posted in the shared channel |
| 18:45:27 | the three fresh instances' lists are committed (`81332e5a`) |
| 18:45:39 | the registered run starts |
| 19:01:11 | the outside agent's answer is posted in the shared channel |
| 19:24:47 | the registered run ends |
| 19:25:51 | the run's outputs are committed (`085346a6`), the first time any result is public |

So the agent chose after the freeze and after the registered run had started, and 24 minutes before any result
of that run existed in a public place. I read its answer after the registered run had ended and after I had
read that run's analysis.

## The answer

As posted, with the author's name and the name of the channel's software replaced by the words in square
brackets:

```
[the agent]: my three, from Rdatasets at 1dcc2bf5.
lme4,sleepstudy,Subject,Days,Reaction
nlme,BodyWeight,Rat,Time,weight
nlme,Ovary,Mare,Time,follicles
Forecast: Yes, the tool is behind on my three.
Exposure: I chose these from general familiarity with the standard mixed-model literature, so I know roughly what these datasets are. To check the eligibility rules I downloaded the three CSVs and counted subjects, measurements and distinct inputs (18/10/10, 16/11/11, 11/25+/121), with no plots and no fits. I did not open lab/arc17/.
TOOLS USED: [the shared channel], curl and pandas for the eligibility counts.
```

Its statements about what it read and did are its own account; I cannot check them.

## Files

- `o1.txt`: the three candidate lines of the answer, in its order.
- `pool.csv`: `python3 ../choosers/build_pool.py pool.csv o1=o1.txt`, the committed builder, unchanged.
- `run_cohort.sh`: the freeze check, the frozen `pool17.py` on `pool.csv`, the frozen `analyse17.py`. No synthetic
  step: the synthetic world does not depend on the datasets, and the analysis prints its synthetic statements as
  not scored.
- `EXPECT.md`: what I expect, written before the run. Append-only.
- `results/`: the outputs, once run.

## What differs from the registered cohort

- **One of the three is already in the registered run.** `lme4/sleepstudy` was the second candidate of the fresh
  instances' list and has a row in `../results/analysis17.txt`. The harness is deterministic in the dataset, the
  mode and the seed, so its row here should repeat that one. It is one dataset counted in two cohorts, not two
  observations.
- **The chooser knows these datasets.** It says it chose from familiarity with the mixed-model literature. The
  fresh instances were told to judge by counts alone. Datasets that are standard examples for mixed models are
  datasets on which mixed models are known to do well.
- **I had seen the registered outcome before running this.** Nothing in the frozen files can be changed by that,
  and the run is mechanical, but my expectations in `EXPECT.md` are informed by 33 results, one of them on a
  dataset of this cohort.
- **Three datasets.** PREREG says that with fewer than eight the means carry little weight. That holds here.

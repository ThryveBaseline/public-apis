# ARC-05 — Results

Run 2026-12-18 from the registration commit (fff8501d). 3 new models (TX, seeds 0–2, 4000 steps), plus ARC-04b's TS
models reused (hashes checked by the run script). CPU only.

What is in `results/`:
- `eval5.json`: the evaluator's output.
- `score5.json`: re-run by `score5.py` from that committed file.
- `run5_log.txt` and `eval5_log.txt`.
- `train_logs/`: the `{"it"` lines only.

The post-hoc stress test in §4 is `posthoc/outside5.py`. It was committed with its expectations before it was run
(2373e3c1), and its output is `posthoc/outside5.json`.

## 1. Verdicts (means of 3 seeds)

| | claim | prior | verdict |
|---|---|---|---|
| C1 | ID: TX's SHIFT excess after contradiction ≤ ½ × TS's | 0.85 | **held** (0.215 vs 1.799) |
| C2 | primary: NOVEL (NEG, DBL, never seen in training): TX's after-contradiction excess ≤ ½ × TS's | 0.5 | **held** (0.108 vs 1.886) |
| C3 | ID: TX's SHIFT excess before contradiction ≥ 0.8 × TS's | 0.75 | **held** (0.373 vs 0.371) |
| C4 | ID: TX's HAW excess ≤ TS's + 0.01 | 0.8 | **held** (0.0095 vs 0.0074) |
| C5 | ID: TX's mixture excess ≤ ½ × TS's | 0.7 | **held** (0.0808 vs 0.4498) |
| C6 | NOVEL: TX's after-contradiction excess < the repairing tool's own | 0.6 | **held** (0.108 vs 0.529) |

Each seed satisfies every criterion on its own.

## 2. Excess NLL over the exact oracle (mean of 3 seeds; before/after: from t = 3 on, split at the first contradiction of the HAW family)

**ID** (ARC-04's test set; 76.7% of SHIFT positions from t = 3 on are after a contradiction):

| arm | mixture | HAW | SHIFT before | SHIFT after | SHIFT after, tool off | SHIFT accuracy |
|---|---|---|---|---|---|---|
| TS (ARC-04b) | 0.4498 | 0.0074 | 0.371 | 1.799 | 1.803 | 0.16 |
| TX | **0.0808** | 0.0095 | 0.373 | **0.215** | 1.817 | 0.64 |
| TS+repair (descriptive) | 0.3605 | 0.0074 | 0.371 | 1.417 | 1.805 | 0.49–0.55 |

**NOVEL** (STATIC, HAW, NEG, DBL; NEG and DBL never occur in training):

| arm | mixture | NEG before / after | DBL before / after | NEG / DBL accuracy |
|---|---|---|---|---|
| TS | 0.7106 | 0.869 / 1.886 | 0.872 / 1.886 | 0.14–0.16 |
| TX | **0.1282** | 0.886 / **0.089** | 0.894 / **0.126** | 0.69 / 0.67 |
| TS+repair | 0.5640 | 0.869 / 1.439 | 0.872 / 1.443 | 0.51–0.58 |

**The tools alone, with no network.**
- After the first contradiction, the repaired tool's active family is the true one on 92.3% of SHIFT positions, 98.0%
  of NEG positions and 96.6% of DBL positions.
- Its own after-contradiction excess is 1.69 on SHIFT, and 0.34 on NEG and 0.72 on DBL. ARC-04's tool alone scores
  about 15 there.
- Before the contradiction, both tools alone score about 13. They commit to HAW and can put probability 0 on the truth.

## 3. What happened

**Developing a mechanism broke the ceiling that selecting one could not.** ARC-04b found that after a contradiction
every arm was equally lost with the tool on or off. Give the tool a four-family grammar it can repair itself from, and
that loss falls from 1.80 to 0.21. The mixture excess falls by 82% (0.450 → 0.081), and SHIFT accuracy goes from
chance (0.16) to 0.64. The network is the same architecture, on the same training stream; only the tool changed.

**The learned trust transferred to worlds the network had never seen.** TX saw only STATIC, HAW and SHIFT in
training. On NEG and DBL its after-contradiction excess is 0.089 and 0.126, against TS's 1.886, and its accuracy is
0.69 and 0.67 instead of chance.

It does even better there than on SHIFT, the world it was trained on (0.215). The NEG and DBL families have 6
parameters where OFFSET has 36, so the repaired tool settles on them faster and more often correctly (98% and 97%,
against 92%). What the network learned is evidently about the tool's record — trust the tool when its recent
predictions hold — and not about SHIFT.

**The network adds robustness the tool lacks (C6).** Alone, the repaired tool commits to one family. When that family
is wrong it can give the truth probability 0. The network's excess after contradiction on NOVEL is 0.108, against the
tool's own 0.529.

**The trust has to be learned with the repair present.** TS's networks were trained with a tool that never recovers
after a contradiction. Given the repairing tool at test time, they use it only partly: 1.80 → 1.42 on SHIFT, and
1.89 → 1.44 on NEG and DBL.

**Repair does nothing before the evidence (C3).** SHIFT before contradiction stays at 0.37, and NEG and DBL before
stay near 0.88. That is what ARC-04b's diagnosis predicts. On NOVEL, this is now most of what remains: about 70% of TX's
excess on NEG and DBL sequences lies before the first contradiction. Only a tool that hedges across families
from the start could reach it, and this one commits.

## 4. Post hoc: worlds outside the repair grammar (the result to be most careful with)

`posthoc/outside5.py` was written after scoring, with two expectations, and committed before it ran. It uses a fresh
set (seed 961) of STATIC, HAW and two worlds no edit in the grammar fits:
- TRI: x' = a x + 3u;
- NEGOFF: NEG composed with OFFSET. The grammar has each edit, but not their composition.

| arm | mixture | TRI before / after | NEGOFF before / after | after (mean) |
|---|---|---|---|---|
| TS | 0.660 | 0.917 / 1.880 | 0.331 / 1.748 | 1.814 |
| TX | **1.271** | 0.928 / **3.728** | 0.341 / **3.618** | **3.673** |

O1 ("no harm": TX no more than 0.2 above TS) **failed**. O2 held: TX was no better than TS.

**Outside its repair space, the self-repairing system is twice as bad as the one that never repairs.** When no edit
fits, the tool keeps switching among wrong families. Each wrong family can agree with the data for a while. The
network learned in training that repairs work, so it follows them, and it pays heavily at each failure.

The trust that transferred so well to NEG and DBL transfers just as readily to worlds where it is unwarranted. The
record features the network sees (the surprise at each revealed state) are the same in both cases until the failures
pile up.

This is the double edge of a system that modifies its own mechanism:
- inside the space its repairs can reach, learned trust in the repair generalises;
- outside it, the same trust becomes confident error, worse than no repair at all.

A self-modifying system also needs a learned sense of when its repair space has run out, for example repeated
repairs as evidence that the grammar is inadequate. It must be trained on cases where the grammar fails. That is the
next experiment to register.

## 5. What this means for the questions asked

- *Could an AI dynamically modify its own cognitive architecture depending on the problem?* In this toy, the
  mechanism (the tool's model) changed itself in response to evidence, and the network learned when to rely on the
  changed mechanism. That combination beat everything that only selected among fixed routes, by 82% on the mixture.
- *Does it generalise?* To unseen problems inside the repair space, yes: after-contradiction loss fell by a factor of
  about 17 on NEG and DBL. Outside it, no, and it does harm (§4).
- *Recognise insufficiency, then develop a different mechanism* (the discovery-engine direction): ARC-04b showed that
  recognising was learnable but selecting was useless. ARC-05 shows that developing, even from a fixed four-family
  grammar, is where the gain is. It also shows the new risk that comes with it.

## 6. Limits

- The grammar was written by hand and contains the right edit for SHIFT, NEG and DBL. The system chooses among four
  families; it discovers nothing outside them. §4 shows what happens when the right edit is missing.
- One toy family, one model size, 4000 steps, 3 seeds. TS models are reused from ARC-04b; they were not re-trained
  alongside TX.
- The repaired tool commits to one family and switches only on contradiction, so it cannot hedge before the evidence.
  Other repair rules (averaging over families, switching on accumulated surprise) were not tried.
- §4 is post hoc and uses one fresh set with two outside worlds.

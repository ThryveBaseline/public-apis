"""ARC-19 pilot: build the readers' folders. Three arms: K (a description of the quantity and the known observations),
N (the known observations only), S (the known observations with another case's description, by a fixed derangement).
  python3 -I -B build_cases.py <windows dir> <descriptions dir> <MENU.md> <out dir> [readers per arm]
Writes <out>/<arm><r>/ with MENU.md, BRIEF.md and cases/NNN.txt, and <out>/swap.json (which description each S case got)."""
import json
import os
import random
import sys

win, des, menu, out = sys.argv[1:5]; R = int(sys.argv[5]) if len(sys.argv) > 5 else 3
keys = sorted(f[:-4] for f in os.listdir(win) if f.endswith(".txt"))
rng = random.Random(19)
while True:  # a derangement: no case keeps its own description
    perm = keys[:]; rng.shuffle(perm)
    if all(a != b for a, b in zip(keys, perm)):
        break
swap = dict(zip(keys, perm))
BRIEF = """# Task: choose a law shape for each case

`cases/` holds {n} files. Each is a fleet of subjects of which only the first few observations are known{what}.
Predictions are wanted for the rest of the input's range, far beyond what is shown.

Read `MENU.md`. For each case choose the one shape from the menu that you expect to predict the subjects'
later observations best, over the range from where the known observations end up to u = 1. Use {use}.
You may do arithmetic on the numbers shown. Do not fit models with code.

Write `answers.csv` in this folder with the header line

    key,family,dial,confidence,recognised

and one line per case:
- key: the case file's number, e.g. 007;
- family and dial: exactly as in the menu. For `line` leave the dial empty. For `logis` write the dial as m/s,
  e.g. 0.25/0.1;
- confidence: your probability, from 0 to 1, that your shape will predict the later observations with a
  lower root-mean-squared error than a flexible spline smoother fitted to the same known observations and
  extended beyond them;
- recognised: if you believe you recognise the published dataset, its name; otherwise leave empty. Do not
  guess for the sake of answering.

Work only inside this folder. Do not use the network. Write nothing but `answers.csv`. When done, reply with
one line: how many cases you answered.
"""
for arm in "KNS":
    for r in range(1, R + 1):
        d = os.path.join(out, f"{arm}{r}"); os.makedirs(os.path.join(d, "cases"), exist_ok=True)
        open(os.path.join(d, "MENU.md"), "w").write(open(menu).read())
        open(os.path.join(d, "BRIEF.md"), "w").write(BRIEF.format(n=len(keys), what="" if arm == "N" else ", with a short description of what the subjects, the input and the outcome are", use="what the numbers show" if arm == "N" else "what you know about how such quantities behave and what the numbers show"))
        for k in keys:
            body = open(os.path.join(win, k + ".txt")).read()
            if arm != "N":
                body = "What is measured: " + " ".join(open(os.path.join(des, (k if arm == "K" else swap[k]) + ".txt")).read().split()) + "\n\n" + body
            open(os.path.join(d, "cases", k + ".txt"), "w").write(body)
json.dump(swap, open(os.path.join(out, "swap.json"), "w"), indent=1); print(len(keys), "cases,", R, "readers an arm")

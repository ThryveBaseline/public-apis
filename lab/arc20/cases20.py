"""ARC-20: build the readers' folders for one season. Two arms: K (what the subjects and the outcome are and when the
weeks fall, with the known observations) and N (the known observations only).
  python3 -I -B cases20.py <season dir> <MENU20.md> <out dir> <readers per arm>
Reads <season dir>/pool.json, windows/ and descriptions/. Writes <out dir>/<arm><r>/ with MENU.md, BRIEF.md and
cases/NNN.txt. Reads no measurement beyond what windows/ already holds (the first five weeks)."""
import json
import os
import sys

d, menu, out, R = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
pool = json.load(open(os.path.join(d, "pool.json"))); keys = [f"{int(c['order']):03d}" for c in pool["candidates"]]
BRIEF = """# Task: choose how to predict each case

`cases/` holds {n} files. Each is a fleet of subjects followed week by week, of which only the first five
weekly observations are known{what}. Predictions are wanted for every later week up to the end of the range,
far beyond what is shown.

Read `MENU.md`. For each case choose the one answer from the menu (persist, seasonal, or a law shape) that you
expect to predict the subjects' later observations best, over the range from where the known observations end
up to u = 1. Use {use}. You may do arithmetic on the numbers shown. Do not fit models with code.

Write `answers.csv` in this folder with the header line

    key,family,dial,confidence,recognised

and one line per case:
- key: the case file's number, e.g. 007;
- family and dial: exactly as in the menu. For `persist`, `seasonal` and `line` leave the dial empty. For
  `logis` write the dial as m/s, e.g. 0.25/0.1;
- confidence: your probability, from 0 to 1, that your answer will predict the later observations with a
  lower root-mean-squared error than `persist` would. If your answer is `persist`, leave it empty;
- recognised: if you believe you recognise the published data series, its name; otherwise leave empty. Do not
  guess for the sake of answering.

Work only inside this folder. Do not use the network, and do not look anything up anywhere. Write nothing but
`answers.csv`. When done, reply with two lines: how many cases you answered; and `outside: no` if you used
nothing but the files in this folder, or `outside: yes` with what you used.
"""
for arm in "KN":
    for r in range(1, R + 1):
        f = os.path.join(out, f"{arm}{r}"); os.makedirs(os.path.join(f, "cases"), exist_ok=True)
        open(os.path.join(f, "MENU.md"), "w").write(open(menu).read())
        open(os.path.join(f, "BRIEF.md"), "w").write(BRIEF.format(n=len(keys), what="" if arm == "N" else ", with a short description of what the subjects and the outcome are and when the weeks fall",
                                                               use="what the numbers show" if arm == "N" else "what you know about how such quantities behave and what the numbers show"))
        for k, c in zip(keys, pool["candidates"]):
            body = open(os.path.join(d, "windows", k + ".txt")).read().rstrip("\n") + f"\nsubjects with values from the year before (used only by `seasonal`): {c['with_prev']} of {c['subjects']}\n"
            if arm == "K":
                body = "What is measured: " + " ".join(open(os.path.join(d, "descriptions", k + ".txt")).read().split()) + "\n\n" + body
            open(os.path.join(f, "cases", k + ".txt"), "w").write(body)
print(len(keys), "cases,", R, "readers an arm, arms K and N")

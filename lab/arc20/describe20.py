"""ARC-20: write the description of each case from the panel table alone (no measurement is read).
  python3 -I -B describe20.py <season dir>     writes <season dir>/descriptions/NNN.txt"""
import datetime
import json
import os
import sys

SUNDAY = {"flusight", "covidhub"}  # these two sources count a week from Sunday to Saturday: it is placed in the ISO week that holds its Saturday
d = sys.argv[1]; pool = json.load(open(os.path.join(d, "pool.json"))); year = pool["season"]; os.makedirs(os.path.join(d, "descriptions"), exist_ok=True)
for c in pool["candidates"]:
    w0, w1 = c["weeks"]; a = datetime.date.fromisocalendar(year, w0, 1); b = datetime.date.fromisocalendar(year, w1, 1)
    if c["package"] in SUNDAY:
        a, b = a - datetime.timedelta(days=1), b - datetime.timedelta(days=1)
    fmt = lambda t: f"{t.day} {t.strftime('%B %Y')}"  # noqa: E731
    text = (f"Each subject is {c['who']}. The outcome is {c['what']}. The input is the week, counted from 0: week 0 is the week beginning {fmt(a)}, "
            f"and the last week for which a prediction is wanted, week {w1 - w0}, is the week beginning {fmt(b)}. The known observations are the first five weeks.")
    open(os.path.join(d, "descriptions", f"{int(c['order']):03d}.txt"), "w").write(text + "\n")
print(len(pool["candidates"]), "descriptions")

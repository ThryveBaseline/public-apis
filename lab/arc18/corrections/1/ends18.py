"""Count the cells in which the classical chooser left a form out of its choice without a record of why.

In both harnesses the chooser refits each classical form without the two ends of every window; when that
refit raises, or gives an error that is not a number, the form is left out of the choice and nothing is
written but the missing entry in the chooser's `ends` (`../arc17/real17.py` and `real18.py`, the guard
"a form that cannot be refitted without the ends cannot be chosen"). This script reads the result files of
a run and lists every cell where a classical form has an error figure of its own and no entry there.

Written after the freeze, before any dataset was chosen (CORRECTIONS.md, entry 1). It reads result files
only and changes nothing.

Usage: python3 ends18.py <output folder of run18.sh>
"""
import glob, json, os, sys

CLASSIC = {"one": ["ALONE", "LINE", "MEAN", "MEANF", "SCALE", "SCALEF", "SMOOTH"],   # ../arc17/real17.py, CLASSIC
           "multi": ["OWN", "WITHIN", "RC", "ADD", "GAMM"]}                           # real18.py, CLASSIC


def main(out):
    total = 0
    for part in ("one", "multi"):
        files = sorted(glob.glob(os.path.join(out, part, "real", "*.json")))
        cells = lacking = failed = 0; shapes = {}; rows = []
        for p in files:
            with open(p) as fh:
                rec = json.load(fh)
            for k, c in enumerate(rec.get("cells", [])):
                forms = c.get("forms", {}); cv = forms.get("CV")
                if not isinstance(cv, dict):
                    continue
                cells += 1
                if cv.get("rmse") is None:   # the chooser failed in this cell: recorded as a failure, not counted here
                    failed += 1; continue
                ends = cv.get("ends") or {}; shapes[len(ends)] = shapes.get(len(ends), 0) + 1
                out_of = [f for f in CLASSIC[part] if isinstance(forms.get(f), dict) and forms[f].get("rmse") is not None and f not in ends]
                if out_of:
                    lacking += 1; rows.append((os.path.basename(p), k, out_of, cv.get("picked")))
        total += lacking
        print(f"part {part}: {len(files)} result files, {cells} cells with a chooser's record ({failed} of them a recorded failure of the chooser); "
              f"forms in its choice, by number of cells: {dict(sorted(shapes.items()))}; "
              f"cells where a classical form has a figure and was left out of the choice: {lacking}")
        for name, k, out_of, picked in rows:
            print(f"   {name} cell {k}: left out {out_of}; the chooser took {picked}")
    print("cells in all where a form was left out without a record:", total)


if __name__ == "__main__":
    main(sys.argv[1])

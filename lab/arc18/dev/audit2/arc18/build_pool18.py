"""ARC-18: a part's candidate list, built from the choosers' answers by the rule of PREREG 4.1. It reads only the answers.

    python3 build_pool18.py one   pool_one.csv   LABEL=answer.txt [LABEL=answer.txt ...]
    python3 build_pool18.py multi pool_multi.csv LABEL=answer.txt [LABEL=answer.txt ...]

An answer's candidates are its lines of exactly five (part one: Package,Item,subject column(s),input column,outcome
column) or six (part multi: Package,Item,subject column(s),order column,input columns joined with +,outcome column)
comma-separated non-empty fields none of which holds a blank, wherever they stand in the answer; other lines are passed
over. A line may be wrapped in backticks and may start with a list marker (a number or a dash). The first twelve count.
An answer with no such line gives no candidates and is not asked again. Order: the answers interleaved in the order
given on the command line (PREREG 4.1 fixes it): their first choices, then their second choices, and so on. Nothing
else is dropped here; pool18.py applies the mechanical conditions."""
import csv
import re
import sys

HEAD = {"one": ["order", "chooser", "package", "item", "id", "x", "y"], "multi": ["order", "chooser", "package", "item", "id", "t", "inputs", "y"]}


def candidates(path, width):
    out = []
    for line in open(path, encoding="utf-8"):
        t = re.sub(r"^(\d+[.)]|[-*])\s+", "", line.strip()).strip("`").strip()
        f = [x.strip() for x in t.split(",")]
        if len(f) == width and all(f) and not any(" " in x or "\t" in x for x in f):
            out.append(f)
    return out[:12]


def main(argv):
    part, out, args = argv[0], argv[1], argv[2:]; lists = [(a.split("=", 1)[0], candidates(a.split("=", 1)[1], len(HEAD[part]) - 2)) for a in args]; rows = []
    for k in range(max([len(cs) for _, cs in lists] or [0])):
        rows += [(lab, cs[k]) for lab, cs in lists if k < len(cs)]
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(HEAD[part])
        for n, (lab, c) in enumerate(rows, 1):
            w.writerow([n, lab] + c)
    for lab, cs in lists:
        print(f"{lab}: {len(cs)} candidates")
    print(f"{len(rows)} rows written")


if __name__ == "__main__":
    if len(sys.argv) < 4 or sys.argv[1] not in HEAD:
        sys.exit(__doc__)
    main(sys.argv[1:])

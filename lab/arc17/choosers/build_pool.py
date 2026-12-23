"""ARC-17: the candidate list, built from the choosers' answers by the rule of PREREG 4.1. Written after the freeze, before
any candidate was fetched by the run; it reads only the answers.

    python3 build_pool.py pool.csv LABEL=answer.txt [LABEL=answer.txt ...] [--first LABEL]

An answer's candidates are its leading lines of five comma-separated non-empty fields
(Package,Item,subject column(s),input column,outcome column) whose first two fields hold no blank, up to the first other
non-blank line. A line may be wrapped in backticks and may start with a list marker (a number or a dash). Order: the answer named by --first (the other lab's agent), then the remaining answers interleaved in the
order given: their first choices, then their second choices, and so on. Nothing is dropped here; pool17.py applies the
mechanical conditions."""
import csv
import re
import sys


def candidates(path):
    out = []
    for line in open(path, encoding="utf-8"):
        t = re.sub(r"^(\d+[.)]|[-*])\s+", "", line.strip()).strip("`").strip()
        if not t:
            continue
        f = [x.strip() for x in t.split(",")]
        if len(f) != 5 or not all(f) or any(" " in x or "\t" in x for x in f[:2]):
            break
        out.append(f)
    return out


def main(argv):
    out = argv[0]; first = None; args = argv[1:]
    if "--first" in args:
        i = args.index("--first"); first = args[i + 1]; args = args[:i] + args[i + 2:]
    lists = [(a.split("=", 1)[0], candidates(a.split("=", 1)[1])) for a in args]
    rows = [(lab, c) for lab, cs in lists if lab == first for c in cs]
    rest = [(lab, cs) for lab, cs in lists if lab != first]
    for k in range(max([len(cs) for _, cs in rest] or [0])):
        rows += [(lab, cs[k]) for lab, cs in rest if k < len(cs)]
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["order", "chooser", "package", "item", "id", "x", "y"])
        for n, (lab, c) in enumerate(rows, 1):
            w.writerow([n, lab] + c)
    for lab, cs in lists:
        print(f"{lab}: {len(cs)} candidates")
    print(f"{len(rows)} rows written")


if __name__ == "__main__":
    main(sys.argv[1:])

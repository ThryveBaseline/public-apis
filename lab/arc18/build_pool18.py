"""ARC-18: a part's candidate list, built from the choosers' answers by the rule of PREREG 4.1. It reads only the answers.

    python3 build_pool18.py one   pool_one.csv   LABEL=answer.txt [LABEL=answer.txt ...]
    python3 build_pool18.py multi pool_multi.csv LABEL=answer.txt [LABEL=answer.txt ...]

An answer's candidates are its lines of exactly five (part one: Package,Item,subject column(s),input column,outcome
column) or six (part multi: Package,Item,subject column(s),order column,input columns joined with +,outcome column)
comma-separated non-empty fields none of which holds a blank, wherever they stand in the answer; other lines are passed
over. Before that test a line loses a list marker at its start (a number, a dash, a star or a bullet, with or without a
blank after it), backticks, stars and quotation marks (straight or curved) around it, around each field and around
each name of a list joined with +, a full stop at its end and blanks around a plus sign or a comma. A line in which a
field still holds one of those marks after that is passed over. The brief's own header and example are not
candidates. A second line for a package and item already in the answer is dropped. The first twelve that remain
count. Lines passed over that hold four or more commas, a plus sign or a vertical bar are printed, so that the record
shows them; they are not repaired. An answer with no candidate line gives no candidates and is not asked again. Order: the answers interleaved in the order
given on the command line (PREREG 4.1 fixes it): their first choices, then their second choices, and so on. Nothing
else is dropped here; pool18.py applies the mechanical conditions."""
import csv
import re
import sys

HEAD = {"one": ["order", "chooser", "package", "item", "id", "x", "y"], "multi": ["order", "chooser", "package", "item", "id", "t", "inputs", "y"]}


MARKS = "`*\"'\u201c\u201d\u2018\u2019"


def bare(t):
    """a piece of a line without blanks and marks around it"""
    return t.strip().strip(MARKS).strip()


def candidates(path, width):
    out = []; seen = set(); passed = []
    for line in open(path, encoding="utf-8-sig", errors="replace"):
        t = re.sub(r"^(\(?\d+[.)]|[-*\u2022\u2013\u2014])\s*", "", bare(line)); t = bare(t[:-1] if t.endswith(".") else t)
        f = ["+".join(bare(y) for y in x.split("+")) for x in t.split(",")]
        if len(f) == width and all(f) and not any(" " in x or "\t" in x or any(m in x for m in MARKS) for x in f) and (f[0].lower(), f[1].lower()) not in (("package", "item"), ("somepkg", "somepanel"), ("somepkg", "somedata")):
            if (f[0].lower(), f[1].lower()) not in seen:
                seen.add((f[0].lower(), f[1].lower())); out.append(f)
        elif line.count(",") >= 4 or "+" in line or "|" in line:
            passed.append(line.strip())
    return out[:12], passed


def main(argv):
    part, out, args = argv[0], argv[1], argv[2:]; got = [(a.split("=", 1)[0], candidates(a.split("=", 1)[1], len(HEAD[part]) - 2)) for a in args]; lists = [(lab, c) for lab, (c, _) in got]; rows = []
    for k in range(max([len(cs) for _, cs in lists] or [0])):
        rows += [(lab, cs[k]) for lab, cs in lists if k < len(cs)]
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(HEAD[part])
        for n, (lab, c) in enumerate(rows, 1):
            w.writerow([n, lab] + c)
    for lab, (cs, passed) in got:
        print(f"{lab}: {len(cs)} candidates" + "".join(f"\n   passed over: {t[:160]}" for t in passed))
    print(f"{len(rows)} rows written")


if __name__ == "__main__":
    if len(sys.argv) < 4 or sys.argv[1] not in HEAD:
        sys.exit(__doc__)
    main(sys.argv[1:])

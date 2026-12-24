"""Unwrap a markdown text into one line a paragraph / list item / table row, then split into sentences, for diffing."""
import re, sys
def unwrap(path):
    out = []; cur = None
    for raw in open(path):
        line = raw.rstrip("\n")
        if not line.strip():
            if cur is not None: out.append(cur); cur = None
            continue
        if line.startswith("|") or line.startswith("#"):
            if cur is not None: out.append(cur); cur = None
            out.append(line.strip()); continue
        if line.startswith("- "):
            if cur is not None: out.append(cur)
            cur = line.strip(); continue
        cur = line.strip() if cur is None else cur + " " + line.strip()
    if cur is not None: out.append(cur)
    return out
def sentences(paras):
    s = []
    for p in paras:
        if p.startswith("|") or p.startswith("#"):
            s.append(p); continue
        parts = re.split(r"(?<=[.:;?]) (?=[A-Z*`\"+\-0-9(])", p)
        s.extend(parts)
    return s
if __name__ == "__main__":
    for x in sentences(unwrap(sys.argv[1])):
        print(x)

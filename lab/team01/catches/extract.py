"""Extract the explicitly labelled correction blocks of this lab's public record
(lab/veritas/**.md).  A block starts at a line that opens with a heading or a
bold or quoted label containing correct*, errat*, repair* or retract*.  A
heading block ends at the next heading of the same or a higher level; a bold
or quoted block ends at the next heading or the next label."""
import os, re, json, sys
root = "/home/user/public-apis/lab/veritas"
HEAD = re.compile(r"^(#+)\s+(.*(?:correct|errat|repair|retract).*)$", re.I)
BOLD = re.compile(r"^(?:>\s*)?\*\*(?:correct|errat|retract)", re.I)
out = []
for dp, dn, fn in os.walk(root):
    for f in sorted(fn):
        if not f.endswith(".md"):
            continue
        p = os.path.join(dp, f); lines = open(p, encoding="utf-8").read().split("\n")
        i = 0
        while i < len(lines):
            m = HEAD.match(lines[i]); b = BOLD.match(lines[i])
            if m:
                lvl = len(m.group(1)); j = i + 1
                while j < len(lines):
                    m2 = re.match(r"^(#+)\s+", lines[j])
                    if m2 and len(m2.group(1)) <= lvl:
                        break
                    j += 1
            elif b:
                j = i + 1
                while j < len(lines) and not re.match(r"^#+\s+", lines[j]) and not BOLD.match(lines[j]):
                    j += 1
            else:
                i += 1; continue
            out.append({"file": os.path.relpath(p, "/home/user/public-apis"), "line": i + 1,
                        "heading": lines[i].strip()[:160], "text": "\n".join(lines[i:j]).strip()})
            i = j
out.sort(key=lambda b: (b["file"], b["line"]))
for k, b in enumerate(out):
    b["id"] = "B%02d" % (k + 1)
json.dump(out, open(sys.argv[1], "w"), indent=1)
with open(sys.argv[2], "w") as f:
    for b in out:
        f.write("\n\n=================== %s | %s | line %d ===================\n%s\n" % (b["id"], b["file"], b["line"], b["text"]))
print(len(out), "blocks", sum(len(b["text"]) for b in out), "chars")
big = sorted(out, key=lambda b: -len(b["text"]))[:6]
print([(b["id"], len(b["text"])) for b in big])

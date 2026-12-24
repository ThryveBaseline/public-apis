"""scratch: turn each fetched documentation page (untrusted data) into plain text, keyed by the dataset's order number.
  python3 -I doctext.py <docs dir> <doclist.txt> <windows/index.json> <out dir>"""
import html, json, os, re, sys
docs, lst, idx, out = sys.argv[1:5]
key = {d["dataset"]: d for d in json.load(open(idx))}
n = []
for line in open(lst):
    pkg, item, sid, x, y = line.split()[:5]; d = key[pkg + "/" + item]
    t = open(os.path.join(docs, f"{pkg}__{item}.html"), errors="replace").read()
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S); t = re.sub(r"<(br|/p|/h\d|/tr|/li|/dt|/dd)[^>]*>", "\n", t); t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    t = "\n".join(re.sub(r"[ \t]+", " ", l).strip() for l in t.splitlines()); t = re.sub(r"\n{2,}", "\n", t).strip()[:6000]
    head = f"[columns used in the study: the subject is identified by '{sid}', the input is '{x}', the outcome is '{y}'; {d['subjects']} subjects]\n"
    open(os.path.join(out, d["key"] + ".txt"), "w").write(head + t + "\n"); n.append(len(t))
print(len(n), "texts; characters min", min(n), "median", sorted(n)[len(n) // 2], "max", max(n))

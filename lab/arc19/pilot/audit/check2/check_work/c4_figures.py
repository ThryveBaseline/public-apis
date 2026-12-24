"""Second check, c4: every signed or decimal figure of pilot/PILOT_RESULT.md that is not in the first draft, looked up
as printed in the output files under pilot/. Reads text files only."""
import re, sys, os
P = sys.argv[1]
res = open(os.path.join(P, "PILOT_RESULT.md")).read().splitlines(); draft = open(os.path.join(P, "audit", "RESULT_DRAFT_AS_AUDITED.md")).read()
src = ["score19_out.txt", "posthoc1/read19_out.txt", "posthoc2/read19b_out.txt", "posthoc2/lead19_out.txt", "audit/verify19_out.txt", "PILOT.md", "ceiling/report.txt", "posthoc1/EXPECT.md", "posthoc2/EXPECT.md", "audit/AUDIT_REPORT.md"]
txt = {s: open(os.path.join(P, s)).read().splitlines() for s in src}
pat = re.compile(r"(?<![\w.])[+-]?\d+\.\d+(?![\w])")
def find(fig):
    out = []
    for s in src:
        for i, l in enumerate(txt[s]):
            if re.search(r"(?<![\d.])" + re.escape(fig) + r"(?![\d])", l):
                out.append(f"{s}:{i+1}"); break
    return out
draft_figs = set(pat.findall(draft)); seen = set()
for n, line in enumerate(res, 1):
    for fig in pat.findall(line):
        if fig in draft_figs or fig in seen: continue
        seen.add(fig); where = find(fig)
        first = [w for w in where if not w.startswith("audit/AUDIT_REPORT")]
        flag = "" if first else ("  <-- only in the audit report" if where else "  <-- NOWHERE")
        print(f"line {n:3d}  {fig:>8}  {', '.join(where[:4])}{flag}")

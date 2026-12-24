"""Check 4: every decimal figure in RESULT_DRAFT.md looked up, as printed, in the pilot's text outputs; and where each is found."""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = {"score19_out.txt": "pilot/score19_out.txt", "posthoc1/read19_out.txt": "pilot/posthoc1/read19_out.txt", "posthoc2/read19b_out.txt": "pilot/posthoc2/read19b_out.txt",
       "posthoc2/lead19_out.txt": "pilot/posthoc2/lead19_out.txt", "PILOT.md": "pilot/PILOT.md", "posthoc1/EXPECT.md": "pilot/posthoc1/EXPECT.md", "posthoc2/EXPECT.md": "pilot/posthoc2/EXPECT.md", "ceiling/report.txt": "pilot/ceiling/report.txt"}
txt = {k: open(os.path.join(ROOT, v)).read() for k, v in src.items()}
three = ("score19_out.txt", "posthoc1/read19_out.txt", "posthoc2/read19b_out.txt")
draft = open(os.path.join(ROOT, "RESULT_DRAFT.md")).read().splitlines()
seen = {}
for i, line in enumerate(draft, 1):
    for m in re.finditer(r"(?<![\w.])[+-]?\d+\.\d+(?![\w])", line):
        t = m.group(0); seen.setdefault(t, []).append(i)
missing3 = []
for t, lines in sorted(seen.items(), key=lambda x: x[1][0]):
    where = [k for k in txt if re.search(r"(?<![\w.+-])" + re.escape(t) + r"(?![\d])", txt[k])] if t[0] in "+-" else [k for k in txt if re.search(r"(?<![\d.])" + re.escape(t) + r"(?![\d])", txt[k])]
    in3 = [k for k in where if k in three]
    if not in3:
        missing3.append((t, lines, where))
print("decimal figures in the draft:", len(seen)); print("not printed in any of the three files the draft's header names (figure, draft lines, where else found):")
for t, lines, where in missing3:
    print(f"   {t:<8} lines {lines}  found in: {where or 'NO pilot text file'}")

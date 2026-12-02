#!/usr/bin/env python3
"""GEN-01 judge runner: extract every fenced witness from both blinded arm
files, execute each verbatim in a fresh `python3 -I` process, and write the
raw execution ledger. Mechanical by protocol; no snippet is edited."""
import pathlib
import re
import subprocess
import sys

here = pathlib.Path(__file__).parent
CLAIMS = [f"C{i}" for i in range(1, 8)]

ledger = ["# GEN-01 judge ledger — raw witness executions",
          "", "Each witness below was extracted verbatim from the blinded arm",
          "file and executed in a fresh `python3 -I` process by the judge.", ""]

for arm in ("X", "Y"):
    text = (here / f"GEN-01-arm-{arm}.md").read_text()
    blocks = re.findall(r"```python\n(.*?)```", text, re.S)
    assert len(blocks) == 7, (arm, len(blocks))
    verdicts = re.findall(r"VERDICT: (\S+)", text)
    assert len(verdicts) == 7, (arm, verdicts)
    for cid, verdict, code in zip(CLAIMS, verdicts, blocks):
        wf = here / f"_gen01_wit_{arm}_{cid}.py"
        wf.write_text(code)
        r = subprocess.run([sys.executable, "-I", str(wf)],
                           capture_output=True, text=True, timeout=420)
        wf.unlink()
        ledger += [f"## ARM-{arm} {cid} — arm verdict {verdict}",
                   f"exit code: {r.returncode}", "```",
                   r.stdout.rstrip() or "(no stdout)", "```"]
        if r.stderr.strip():
            ledger += ["stderr:", "```", r.stderr.strip()[:1500], "```"]
        ledger += [""]
        print(f"ARM-{arm} {cid} [{verdict}] exit={r.returncode}")
        print(r.stdout.rstrip())
        if r.returncode != 0:
            print("STDERR:", r.stderr.strip()[:500])
        print("-" * 60)

(here / "GEN-01-judge-ledger.md").write_text("\n".join(ledger))
print("ledger written")

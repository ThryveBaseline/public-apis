#!/usr/bin/env python3
"""F-03 isolation audit: flag reader tool calls that touch anything outside the reader's directory.

    python3 -I audit_isolation.py <tasks_dir> <readers_dir> <map.json>

map.json: {"<reader name>": "<transcript file stem>"}. Prints only counts and flagged calls.
"""
import json
import pathlib
import re
import sys

NET = {"WebFetch", "WebSearch"}
PATHISH = re.compile(r"(/[\w.\-~]+)+")


def tool_calls(path):
    for line in open(path, encoding="utf-8", errors="replace"):
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        msg = ev.get("message") or {}
        if msg.get("role") != "assistant":
            continue
        for c in msg.get("content") or []:
            if isinstance(c, dict) and c.get("type") == "tool_use":
                yield c.get("name"), c.get("input") or {}


def main():
    tasks, rroot, mp = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), json.loads(open(sys.argv[3]).read())
    report = {}
    for reader, stem in sorted(mp.items()):
        own = str(rroot / reader)
        calls, flags = 0, []
        for name, inp in tool_calls(tasks / (stem + ".output")):
            calls += 1
            blob = json.dumps(inp)
            bad = name in NET or name == "Agent"
            for m in PATHISH.finditer(blob.replace("\\/", "/")):
                p = m.group(0)
                if p.startswith(("/tmp", "/home", "/root", "/etc", "/opt", "/usr/lib/python3")) and not p.startswith(own) \
                        and not p.startswith(("/usr/bin", "/tmp/claude-0/-home-user-public-apis/82ca7fe1-4503-5444-b33a-44ddb0abcbb6/scratchpad/f03/readers/" + reader)):
                    bad = True
            if re.search(r"\b(curl|wget|pip install|git clone)\b", blob):
                bad = True
            if bad:
                flags.append({"tool": name, "input_head": blob[:300]})
        report[reader] = {"tool_calls": calls, "flagged": flags}
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()

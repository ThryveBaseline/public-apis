#!/usr/bin/env python3
"""PKG-01 cost measure (PROTOCOL.md), frozen before launch. Applied the same
way to the GEN-03 arm transcripts (the table in PROTOCOL.md) and to PKG-01's.

    python3 cost.py TRANSCRIPT.jsonl [TRANSCRIPT.jsonl ...]

Per transcript: assistant messages (deduplicated by message id), output
tokens summed over those messages, tool calls, and wall time from the first
to the last timestamped event.
"""
import datetime
import json
import sys


def cost(path):
    seen, out_tok, tools, ts = set(), 0, 0, []
    for line in open(path, encoding="utf-8"):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("timestamp"):
            ts.append(datetime.datetime.fromisoformat(e["timestamp"].replace("Z", "+00:00")))
        m = e.get("message")
        if e.get("type") != "assistant" or not isinstance(m, dict):
            continue
        mid = m.get("id")
        if mid not in seen:
            seen.add(mid)
            out_tok += (m.get("usage") or {}).get("output_tokens", 0)
        if isinstance(m.get("content"), list):
            tools += sum(1 for c in m["content"] if c.get("type") == "tool_use")
    wall = int((max(ts) - min(ts)).total_seconds()) if ts else None
    return {"assistant_messages": len(seen), "output_tokens": out_tok, "tool_calls": tools, "wall_s": wall}


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(p.rsplit("/", 1)[-1], json.dumps(cost(p)))

#!/usr/bin/env python3
"""F-03 round 1, POST-HOC EXPLORATORY probe. Written after results were inspected.

The readers' declarations named points the sealed key did not plant. This
asks one question: does any of them hide a behavioural split among the 12
readers? One input per point, built from the contract's own example (5).
No prediction was registered; nothing here enters the frozen scoring.

    python3 -I lab/frontier/f03/probe_unplanted.py <readers_dir> <scratch_dir>
"""
import base64
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "standards"))
from integrity import Budget  # noqa: E402

BASE = {
    "station": "KX7", "unit": "C", "calibrated": True, "label": "roof north",
    "readings": [
        {"t": "2031-05-01T06:00:00Z", "sensor": "S01", "value": 12.5},
        {"t": "2031-05-01T06:10:00Z", "sensor": "S02", "value": 12.75, "q": 1},
        {"t": "2031-05-01T06:20:00Z", "sensor": "S03", "value": -3},
    ],
}
B = json.dumps(BASE).encode()


def rep(old, new, raw=B):
    assert raw.count(old) == 1, old
    return raw.replace(old, new)


POINTS = [
    ("control: contract example", B),
    ("U1 4.4 referent: calibrated false, every q 0, values non-zero",
     json.dumps({**BASE, "calibrated": False,
                 "readings": [{**r, "q": 0} for r in BASE["readings"]]}).encode()),
    ("U2 q is the literal -0", rep(b'"q": 1', b'"q": -0')),
    ("U3 value is the literal -0", rep(b'"value": -3', b'"value": -0')),
    ("U4 duplicate name only after escape decoding (label / \\u006cabel)",
     rep(b'"label": "roof north"', b'"label": "roof north", "\\u006cabel": "x"')),
    ("U5 label is three spaces", rep(b'"roof north"', b'"   "')),
    ("U6 lowercase z in t", rep(b'06:00:00Z', b'06:00:00z')),
    ("U7 lowercase t separator in t", rep(b'2031-05-01T06:00:00Z', b'2031-05-01t06:00:00Z')),
    ("U8 form feed before the value (not RFC 8259 whitespace)", b"\x0c" + B),
    ("U9 no-break space after the value", B + " ".encode()),
    ("U10 note is the empty string", rep(b'"label": "roof north"', b'"label": "roof north", "note": ""')),
    ("U11 label 17 code points, 9 grapheme clusters", rep(b'"roof north"', json.dumps("é" * 8 + "a").encode())),
]


def main():
    rdir, scratch = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    scratch.mkdir(parents=True, exist_ok=True)
    inp = scratch / "unplanted.jsonl"
    inp.write_text("".join(json.dumps({"b64": base64.b64encode(raw).decode()}) + "\n" for _, raw in POINTS))
    readers = sorted(p.name for p in rdir.iterdir() if p.is_dir())
    readers = [r for t in ("haiku", "sonnet", "opus") for r in readers if r.startswith(t)]
    budget = Budget("verifier_executions", 1000)
    res = budget.reserve(len(readers) * len(POINTS))
    assert res is not None
    verd = {}
    for r in readers:
        out = scratch / f"{r}.txt"
        subprocess.run([sys.executable, "-I", str(HERE / "f03_worker.py"), str(rdir / r), str(inp), str(out)],
                       timeout=600, check=False, capture_output=True)
        res.consume(len(POINTS))
        verd[r] = out.read_text().strip() if out.exists() else None
    res.close()
    rows = []
    for k, (name, _) in enumerate(POINTS):
        pattern = "".join(verd[r][k] if verd[r] else "?" for r in readers)
        rows.append({"point": name, "pattern": pattern, "split": len(set(pattern)) > 1})
    print(json.dumps({"status": "F-03 round 1 POST-HOC EXPLORATORY (no registered prediction)",
                      "budget": budget.receipt(), "reader_order": readers, "rows": rows}, indent=1))


if __name__ == "__main__":
    main()

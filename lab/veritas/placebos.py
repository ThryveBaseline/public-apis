#!/usr/bin/env python3
"""VER-01 placebo arms (ARMS.md). Interface: placebos.py <PU|PC> <case_dir>  -> one JSON verdict on stdout."""
import hashlib
import json
import pathlib
import sys


def main():
    mode, d = sys.argv[1], pathlib.Path(sys.argv[2])
    cid = d.name
    if mode == "PU":
        v = {"case_id": cid, "verdict": "UNRESOLVED", "adequacy": "placebo: nothing checked"}
    elif mode == "PC":
        h = {f: hashlib.sha256((d / f).read_bytes()).hexdigest() for f in ("source.csv", "output.csv", "report.json")}
        me = hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()
        v = {"case_id": cid, "verdict": "CERTIFIED", "contract": "AGG-1/1",
             "files": {"source_sha256": h["source.csv"], "output_sha256": h["output.csv"], "report_sha256": h["report.json"]},
             "checker": {"name": "placebo-certify", "sha256": me}}
    else:
        raise SystemExit("mode must be PU or PC")
    print(json.dumps(v))


if __name__ == "__main__":
    main()

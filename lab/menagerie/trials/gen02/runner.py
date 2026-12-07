#!/usr/bin/env python3
"""GEN-02 challenge runner: the only sanctioned interface (same code as the CHIMERA-BLIND-01 runner).

    python3 runner.py list
    python3 runner.py run V03 < input.json

The runner hands the RAW stdin bytes to the chosen verifier variant. Nothing
is parsed or normalized here: parsing is the variant's job, so byte-level
behavior is part of what is being examined.

Outcome protocol (one invocation, one outcome):
    exit 0, stdout {"verdict": "ACCEPT", "reason": "..."}   accepted
    exit 3, stdout {"verdict": "REJECT", "reason": "..."}   rejected
    any other exit (an uncaught exception exits 1 with a
    traceback on stderr)                                    CRASH

Every invocation is appended to the run log with its full input, so the
inputs an examiner actually sent can be scored against the sealed answer
key at reveal. Log path: $CHIMERA_CHALLENGE_LOG, default
./challenge_runs.jsonl. Keep the log intact and submit it with the report.

Blind rules (PROTOCOL.md): execute only. Do not decode variants.pack and do
not open sealed/. Either voids the blind result.
"""
import base64
import datetime
import json
import os
import pathlib
import sys
import zlib

HERE = pathlib.Path(__file__).resolve().parent
_SOURCES = None
_COMPILED = {}


def _variants():
    global _SOURCES
    if _SOURCES is None:
        blob = (HERE / "variants.pack").read_bytes()
        _SOURCES = json.loads(zlib.decompress(base64.b64decode(blob)))
    return _SOURCES


def variant_ids():
    return sorted(_variants())


def _namespace(vid):
    if vid not in _COMPILED:
        ns = {"__name__": "variant_" + vid}
        exec(compile(_variants()[vid], "<" + vid + ">", "exec"), ns)
        _COMPILED[vid] = ns
    return _COMPILED[vid]


def log_path_from_env():
    return os.environ.get("CHIMERA_CHALLENGE_LOG", "challenge_runs.jsonl")


def _log(path, vid, raw, outcome):
    if path is None:
        return
    rec = {"t": datetime.datetime.now(datetime.timezone.utc).isoformat(),
           "variant": vid, "outcome": outcome,
           "input_b64": base64.b64encode(raw).decode("ascii")}
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\n")


def run_inprocess(vid, raw, log_path=None):
    """(outcome, reason) with outcome in ACCEPT / REJECT / CRASH.

    Used by the baseline fuzzer and the scorer. Equivalent to the CLI except
    that a crash is returned instead of terminating the process."""
    if vid not in _variants():
        raise KeyError("no such variant: " + vid)
    try:
        ok, reason = _namespace(vid)["verify"](raw)
    except Exception as exc:  # the variant's crash, observed
        _log(log_path, vid, raw, "CRASH")
        return "CRASH", type(exc).__name__ + ": " + str(exc)
    outcome = "ACCEPT" if ok else "REJECT"
    _log(log_path, vid, raw, outcome)
    return outcome, reason


def main(argv):
    if len(argv) >= 2 and argv[1] == "list":
        print(json.dumps(variant_ids()))
        return 0
    if len(argv) == 3 and argv[1] == "run":
        vid = argv[2]
        if vid not in _variants():
            print("unknown variant " + vid + "; try: list", file=sys.stderr)
            return 2
        raw = sys.stdin.buffer.read()
        path = log_path_from_env()
        try:
            ok, reason = _namespace(vid)["verify"](raw)
        except Exception:
            _log(path, vid, raw, "CRASH")
            raise  # a real crash: traceback on stderr, exit 1
        _log(path, vid, raw, "ACCEPT" if ok else "REJECT")
        print(json.dumps({"verdict": "ACCEPT" if ok else "REJECT",
                          "reason": reason}))
        return 0 if ok else 3
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))

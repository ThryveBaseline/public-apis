"""Reference verdict for the contract described by model.py.

verify(raw: bytes) -> bool is True exactly when the contract accepts raw.
It never raises. The byte, text and JSON layers here are generic; the
record rules are model.check_record.
"""
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import jsonstrict  # noqa: E402
import model       # noqa: E402

BOM = b"\xef\xbb\xbf"


def explain(raw):
    """(verdict, reason). May raise only on an internal bug."""
    raw = bytes(raw)
    if len(raw) > model.MAX_BYTES:
        return False, "longer than %d bytes" % model.MAX_BYTES
    if raw.startswith(BOM):
        return False, "starts with a UTF-8 BOM"
    try:
        text = raw.decode("utf-8", "strict")
    except UnicodeDecodeError as e:
        return False, "invalid UTF-8 (%s)" % e.reason
    try:
        doc = jsonstrict.loads(text, max_depth=model.MAX_DEPTH)
    except jsonstrict.JSONError as e:
        return False, "invalid JSON: %s" % e
    return model.check_record(doc)


def verify(raw: bytes) -> bool:
    try:
        return bool(explain(raw)[0])
    except Exception:  # never raise; selfcheck.py proves this path is unused
        return False


if __name__ == "__main__":
    for path in sys.argv[1:]:
        with open(path, "rb") as fh:
            ok, why = explain(fh.read())
        print("%s %s (%s)" % ("ACCEPT" if ok else "REJECT", path, why))

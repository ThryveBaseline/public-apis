#!/usr/bin/env python3
"""Synthetic checks of harness/demask.py's failure boundary and layer
grammar. Uses no hidden material: a toy contract and toy implementations.

Toy contract: an object {"a": int 0..10, "b": int 0..100}.
Toy implementation: wrongly rejects b == 99 (a REJECTS_VALID fault), and
wrongly accepts a == 11 (an ACCEPTS_INVALID fault). The second fault is
masked whenever b == 99.

    python3 test_failure_boundary.py
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import demask  # noqa: E402

BASE = {"a": 1, "b": 2}


def enc(o):
    return json.dumps(o).encode()


def valid(raw):
    o = json.loads(raw)
    return (isinstance(o, dict) and set(o) == {"a", "b"} and type(o["a"]) is int
            and type(o["b"]) is int and 0 <= o["a"] <= 10 and 0 <= o["b"] <= 100)


def impl(raw):
    o = json.loads(raw)
    if o.get("b") == 99:
        return "REJECT"
    if o.get("a") == 11 and 0 <= o.get("b", -1) <= 100:
        return "ACCEPT"
    return "ACCEPT" if valid(raw) else "REJECT"


PROBES = [("1-valid-b99", enc({"a": 1, "b": 99}), "ACCEPT"),
          ("1-a11-b99", enc({"a": 11, "b": 99}), "REJECT"),
          ("2-valid", enc({"a": 0, "b": 0}), "ACCEPT"),
          ("3-b101", enc({"a": 1, "b": 101}), "REJECT")]


class FailAfter:
    def __init__(self, n):
        self.n, self.calls = n, 0

    def __call__(self, raw):
        self.calls += 1
        if self.calls > self.n:
            raise RuntimeError("synthetic oracle failure after %d calls" % self.n)
        return valid(raw)


def check(cond, msg):
    if not cond:
        raise SystemExit("FAIL: " + msg)
    print("ok  ", msg)


def main():
    # 1. Normal run: the pass de-masks the a == 11 fault.
    run = demask.examine(PROBES, valid, BASE, impl, budget=20, reserve=10)
    kinds = {(f["kind"], f["stage"]) for f in run.findings}
    check(run.status == "COMPLETE", "normal run completes")
    check(("REJECTS_VALID", "pass1") in kinds, "masking fault found in pass 1")
    check(("ACCEPTS_INVALID", "reset") in kinds, "masked fault recovered at stage reset")
    check(run.calls == len(run.log) <= 20, "every call is logged and within budget")
    static = demask.examine(PROBES, valid, BASE, impl, budget=20, reserve=0)
    check("ACCEPTS_INVALID" not in {f["kind"] for f in static.findings},
          "static control alone does not find the masked fault")

    # 2. Oracle fails after N calls, for every N up to the full run.
    total = run.oracle_calls
    for n in range(total):
        r = demask.examine(PROBES, FailAfter(n), BASE, impl, budget=20, reserve=10)
        check(r.status == "ORACLE_ERROR", "N=%d: status ORACLE_ERROR" % n)
        check(r.oracle_error and r.oracle_error["after_oracle_calls"] == n + 1,
              "N=%d: error recorded at oracle call %d" % (n, n + 1))
        check(r.calls == len(r.log) and r.calls >= len(PROBES),
              "N=%d: partial trace kept (%d calls, pass 1 intact)" % (n, r.calls))
        check(all(e["outcome"] != "CRASH" for e in r.log) and
              all(f["kind"] != "CRASH" for f in r.findings),
              "N=%d: oracle error is not recorded as a target crash" % n)
        prefix = [(e["stage"], e["id"]) for e in run.log[:len(r.log)]]
        check([(e["stage"], e["id"]) for e in r.log] == prefix,
              "N=%d: trace is an exact prefix of the complete run" % n)
    r = demask.examine(PROBES, FailAfter(total), BASE, impl, budget=20, reserve=10)
    check(r.status == "COMPLETE", "N=%d (no failure reached): completes" % total)

    # 3. A raising implementation is a target CRASH, and the run completes.
    def boom(raw):
        raise ValueError("target bug")
    r = demask.examine(PROBES, valid, BASE, boom, budget=20, reserve=10)
    check(r.status == "COMPLETE" and any(f["kind"] == "CRASH" for f in r.findings),
          "implementation exception is a CRASH finding; status COMPLETE")

    # 4. Layer grammar is frozen and mechanical.
    check([demask.layer_of(x) for x in ("L1-a", "1-a", "L12-x", "3-ok-01", "x-1", "L-1", "layer1-a", "")]
          == ["1", "1", "12", "3", "other", "other", "other", "other"], "layer grammar")
    order = [p[0] for p in demask.interleave([("1-a", b"", "A"), ("1-b", b"", "A"), ("1-c", b"", "A"),
                                                ("2-a", b"", "A"), ("x", b"", "A")])]
    check(order == ["1-a", "2-a", "x", "1-b", "1-c"], "round-robin: equal turns to nonempty layers")
    print("ALL PASS")


if __name__ == "__main__":
    main()

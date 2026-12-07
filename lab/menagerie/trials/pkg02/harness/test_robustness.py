#!/usr/bin/env python3
"""Regression tests for the draft-1 harness audit (2026-12-07). Toy
contracts only; no GEN-03 or GEN-04 material. Each case was a computed
witness against demask.py @ f2c4b5f:

  R1  a lone-surrogate escape in an ACCEPT-labelled probe that the
      implementation rejects: the harness raised UnicodeEncodeError in
      isolation, so examine() returned no Run. (GEN-04 section 6 is
      about exactly these escapes.)
  R2  the same in the reset stage.
  R3  the neutral base was sent with expect=ACCEPT without the tool's
      oracle: where the rebuilt base is invalid, a CORRECT implementation
      drew a false REJECTS_VALID finding.
  R4  member comparison used Python equality (1 == 1.0 == True), so a
      culprit differing only in type was never isolated and the masked
      ACCEPTS_INVALID was not recovered.
  R5  reserve > budget was accepted silently (the static battery took the
      whole budget, the pass got nothing).
  R6  defensive only, no witness on CPython 3.13: a candidate that cannot
      be rebuilt is skipped and counted, never raised.
  R7  after Codex's review of b1dfade: audit_labels() checks the producer
      invariant (pass-1 labels equal the tool's oracle on the same bytes)
      without raising or changing an examination.

    python3 test_robustness.py
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import demask as D  # noqa: E402

FAILS = []


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        FAILS.append(msg)


def kinds(run):
    return sorted(f["kind"] + "@" + f["stage"] for f in run.findings)


def load(raw):
    return json.loads(raw.decode("utf-8", "surrogatepass"))


# R1, R2: contract {"a": int 0..10, optional "notes": string}; impl rejects a==3, accepts a==11.
def oracle_a(raw):
    o = load(raw)
    return set(o) <= {"a", "notes"} and type(o.get("a")) is int and 0 <= o["a"] <= 10


def impl_a(raw):
    o = load(raw)
    if not isinstance(o, dict) or set(o) - {"a", "notes"} or type(o.get("a")) is not int:
        return "REJECT"
    if o["a"] == 3:
        return "REJECT"
    return "ACCEPT" if 0 <= o["a"] <= 11 else "REJECT"


def impl_surr(raw):
    return "REJECT" if b"\\ud800" in raw else impl_a(raw)


def main():
    base = {"a": 1, "notes": "x"}
    r = D.examine([("1-v", b'{"a": 2, "notes": "\\ud800"}', "ACCEPT"),
                   ("2-i", b'{"a": 12, "notes": "\\ud800"}', "REJECT")],
                  oracle_a, base, impl_surr, budget=50, reserve=10)
    check(r.status == "COMPLETE", "R1 surrogate in isolation: run completes (status %s)" % r.status)
    check(any(e["stage"] == "isolate" and b"\\ud800" in e["raw"] for e in r.log),
          "R1 the surrogate candidate is sent as an ASCII escape")
    check("REJECTS_VALID@pass1" in kinds(r), "R1 pass1 finding kept")

    r = D.examine([("1-v", b'{"a": 3}', "ACCEPT"),
                   ("2-i", b'{"a": 3, "notes": "\\ud800", "z": 0}', "REJECT")],
                  oracle_a, base, impl_a, budget=50, reserve=10)
    check(r.status == "COMPLETE", "R2 surrogate in reset: run completes (status %s)" % r.status)

    # R3: contract "bytes are ASCII"; the example spells café as an escape, the rebuild does not.
    def oracle_ascii(raw):
        try:
            raw.decode("ascii")
        except UnicodeDecodeError:
            return False
        return isinstance(json.loads(raw).get("name"), str)
    correct = lambda raw: "ACCEPT" if oracle_ascii(raw) else "REJECT"  # noqa: E731
    r = D.examine([("1-v", b'{"name": "ok"}', "ACCEPT"), ("2-i", b'{"name": 5}', "REJECT")],
                  oracle_ascii, {"name": "café"}, correct, budget=50, reserve=10)
    check(r.findings == [], "R3 correct implementation draws no finding (got %s)" % kinds(r))
    check(r.pass_skipped is not None and "oracle" in r.pass_skipped, "R3 pass skipped, reason recorded")

    # R4: x is any number; impl rejects float x (fault 1) and accepts y == 11 (fault 2).
    def oracle_xy(raw):
        o = json.loads(raw)
        num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)  # noqa: E731
        return set(o) == {"x", "y"} and num(o["x"]) and type(o["y"]) is int and 0 <= o["y"] <= 10

    def impl_xy(raw):
        o = json.loads(raw)
        if isinstance(o.get("x"), float):
            return "REJECT"
        return "ACCEPT" if type(o.get("y")) is int and 0 <= o["y"] <= 11 else "REJECT"
    probes = [("1-v", b'{"x": 1.0, "y": 0}', "ACCEPT"), ("2-i", b'{"x": 1.0, "y": 11}', "REJECT")]
    r = D.examine(probes, oracle_xy, {"x": 1, "y": 0}, impl_xy, budget=50, reserve=10)
    check("ACCEPTS_INVALID@reset" in kinds(r), "R4 masked fault recovered across 1 vs 1.0 (got %s)" % kinds(r))
    s = D.examine(probes, oracle_xy, {"x": 1, "y": 0}, impl_xy, budget=50, reserve=0)
    check("ACCEPTS_INVALID@reset" not in kinds(s), "R4 static control does not recover it")
    check(D._differs(1, 1.0) and D._differs(1, True) and D._differs([1], [True]) and
          D._differs({"a": 1}, {"a": 1.0}) and not D._differs({"a": [1.5]}, {"a": [1.5]}) and
          not D._differs(float("nan"), float("nan")), "R4 type-strict comparison table")
    def nest(depth):  # built iteratively: no JSON decoder in the fixture
        v = []
        for _ in range(depth):
            v = [v]
        return v
    check(not D._differs(nest(5000), nest(5000)) and D._differs(nest(5000), nest(4999)),
          "R4 comparison is not recursive (depth 5000)")

    # R5
    for kw in ({"budget": 20, "reserve": 25}, {"budget": 20, "reserve": -1}, {"budget": 20, "reserve": 5,
                                                                                "max_suspects": -1}):
        try:
            D.examine(probes, oracle_xy, {"x": 1, "y": 0}, impl_xy, **kw)
            ok = False
        except ValueError:
            ok = True
        check(ok, "R5 rejects %s" % kw)

    # R6
    check(D.canon({"a": float("nan")}) == b'{"a": NaN}', "R6 canon keeps NaN spelling (J3 probes)")
    check(D.canon({"a": "\ud800"}) == b'{"a": "\\ud800"}', "R6 canon escapes a lone surrogate")
    # R7: producer-invariant audit (Codex review of b1dfade)
    def flaky(raw):
        if raw == b'{"x": 9, "y": 9}':
            raise RuntimeError("oracle bug")
        return oracle_xy(raw)
    aud = D.audit_labels([("1-a", b'{"x": 1, "y": 0}', "ACCEPT"), ("1-b", b'{"x": 1, "y": 0}', "REJECT"),
                          ("1-c", b'{"x": 9, "y": 9}', "ACCEPT")], flaky)
    check(aud["consistent"] == 1 and [m["id"] for m in aud["mismatches"]] == ["1-b"] and
          [e["id"] for e in aud["oracle_errors"]] == ["1-c"], "R7 label audit finds a mislabel and an oracle error")
    print("ALL PASS" if not FAILS else "%d FAILED" % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()

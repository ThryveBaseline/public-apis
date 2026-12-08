"""F-03: labelled probes for MTR-1. Every label is checked mechanically:
a definite probe keeps its verdict under all 64 combinations of readings;
a witness flips under exactly one planted ambiguity."""
import base64
import copy
import itertools
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mtr_ref  # noqa: E402

AMB = ["A1", "A2", "A3", "A4", "A5", "A6"]
COMBOS = [dict(zip(AMB, c)) for c in itertools.product("AB", repeat=6)]

BASE = {"station": "KX7", "unit": "C", "calibrated": True, "label": "roof north",
        "readings": [{"t": "2031-05-01T06:00:00Z", "sensor": "S01", "value": 12.5},
                     {"t": "2031-05-01T06:10:00Z", "sensor": "S02", "value": 12.75, "q": 1},
                     {"t": "2031-05-01T06:20:00Z", "sensor": "S03", "value": -3}]}
ONE = {"station": "KX7", "unit": "C", "calibrated": True, "label": "roof north",
       "readings": [{"t": "2031-05-01T06:00:00Z", "sensor": "S01", "value": 12.5}]}


def enc(d):
    return json.dumps(d, ensure_ascii=False).encode("utf-8")


def mod(base, f):
    d = copy.deepcopy(base)
    f(d)
    return enc(d)


def r0(d, k, v):
    d["readings"][0][k] = v


def readings_n(n, minutes=1):
    return [{"t": "2031-05-01T%02d:%02d:00Z" % ((i * minutes) // 60, (i * minutes) % 60),
             "sensor": "S%02d" % (i % 100), "value": 1} for i in range(n)]


P = []


def add(rule, raw, amb=None):
    P.append((rule, raw, amb))


b = enc(BASE)
# ---------------------------------------------------------------- definite: bytes and JSON
add("ok-base", b)
add("ok-one", enc(ONE))
add("1.1-at-limit", b + b" " * (16384 - len(b)))
add("1.1-over-limit", b + b" " * (16385 - len(b)))
add("1.2-bom", b"\xef\xbb\xbf" + b)
add("1.2-bad-utf8", b.replace(b"roof north", b"roof \xff north"))
add("1.2-overlong-utf8", b.replace(b"roof north", b"roof \xc0\xaf north"))
add("1.3-trailing-garbage", b + b" x")
add("1.3-trailing-whitespace", b + b"\n\t \r\n")
add("1.3-two-values", b + b" {}")
add("1.4-nan", b.replace(b"12.5", b"NaN"))
add("1.4-infinity", b.replace(b"12.5", b"Infinity"))
add("1.4-neg-infinity", b.replace(b"12.5", b"-Infinity"))
add("1.4-dup-top", b.replace(b'"unit": "C"', b'"unit": "C", "unit": "C"'))
add("1.4-dup-nested", b.replace(b'"sensor": "S01"', b'"sensor": "S01", "sensor": "S01"'))
add("1.4-lone-high", b.replace(b"roof north", b"roof \\ud800 north"))
add("1.4-lone-low", b.replace(b"roof north", b"roof \\udc00 north"))
add("1.4-reversed-pair", b.replace(b"roof north", b"roof \\udc00\\ud800 north"))
add("1.4-valid-pair", b.replace(b"roof north", b"roof \\ud83d\\ude00 north"))
add("1.4-lone-in-key", b.replace(b'"label"', b'"lab\\ud800el"'))
add("1.3-single-quotes", b.replace(b'"KX7"', b"'KX7'"))
add("1.3-trailing-comma", b.replace(b'"value": -3}', b'"value": -3,}'))
add("1.3-comment", b.replace(b"{", b"{/*c*/", 1))
add("1.3-leading-plus", b.replace(b"12.5", b"+12.5"))
add("1.3-leading-zero", b.replace(b"12.5", b"012.5"))
add("1.3-control-char-in-string", b.replace(b"roof north", b"roof\x01north"))
add("1.3-top-array", b"[" + b + b"]")
# ---------------------------------------------------------------- definite: record members
add("2-missing-station", mod(BASE, lambda d: d.pop("station")))
add("2-missing-label", mod(BASE, lambda d: d.pop("label")))
add("2-missing-readings", mod(BASE, lambda d: d.pop("readings")))
add("2-missing-calibrated", mod(BASE, lambda d: d.pop("calibrated")))
add("2-extra-member", mod(BASE, lambda d: d.update(extra=1)))
for s, ok in [("AB1234", 1), ("KX", 0), ("K7", 0), ("kx7", 0), ("KX12345", 0), ("KX7 ", 0),
              ("KX7\n", 0), ("KX７", 0), ("ÄX7", 0), ("KX0", 1)]:
    add("2-station-%r" % s, mod(BASE, lambda d, s=s: d.update(station=s)))
add("2-station-number", mod(BASE, lambda d: d.update(station=7)))
for u in ["F", "K", "c", "Celsius", ""]:
    add("2-unit-%r" % u, mod(BASE, lambda d, u=u: d.update(unit=u, readings=[
        {"t": "2031-05-01T06:00:00Z", "sensor": "S01", "value": {"F": 50, "K": 300}.get(u, 10)}])))
add("2-calibrated-string", mod(BASE, lambda d: d.update(calibrated="true")))
add("2-calibrated-int", mod(BASE, lambda d: d.update(calibrated=1)))
add("2-calibrated-null", mod(BASE, lambda d: d.update(calibrated=None)))
add("2-label-empty", mod(BASE, lambda d: d.update(label="")))
add("2-label-16-ascii", mod(BASE, lambda d: d.update(label="a" * 16)))
add("2-label-17-ascii", mod(BASE, lambda d: d.update(label="a" * 17)))
add("2-label-16-bmp", mod(BASE, lambda d: d.update(label="é" * 16)))
add("2-label-17-bmp", mod(BASE, lambda d: d.update(label="é" * 17)))
add("2-label-17-nonbmp", mod(BASE, lambda d: d.update(label="\U0001d538" * 17)))
add("2-label-number", mod(BASE, lambda d: d.update(label=5)))
add("2-label-null", mod(BASE, lambda d: d.update(label=None)))
add("2-note-string", mod(BASE, lambda d: d.update(note="check fan")))
add("2-note-empty", mod(BASE, lambda d: d.update(note="")))
add("2-note-number", mod(BASE, lambda d: d.update(note=5)))
add("2-note-array", mod(BASE, lambda d: d.update(note=["x"])))
add("2-readings-empty", mod(BASE, lambda d: d.update(readings=[])))
add("2-readings-50", mod(BASE, lambda d: d.update(readings=readings_n(50))))
add("2-readings-51", mod(BASE, lambda d: d.update(readings=readings_n(51))))
add("2-readings-object", mod(BASE, lambda d: d.update(readings=d["readings"][0])))
# ---------------------------------------------------------------- definite: readings
add("3-reading-extra", mod(ONE, lambda d: r0(d, "x", 1)))
add("3-reading-missing-t", mod(ONE, lambda d: d["readings"][0].pop("t")))
add("3-reading-missing-sensor", mod(ONE, lambda d: d["readings"][0].pop("sensor")))
add("3-reading-missing-value", mod(ONE, lambda d: d["readings"][0].pop("value")))
add("3-reading-not-object", mod(ONE, lambda d: d.update(readings=[1])))
for t, ok in [("2000-01-01T00:00:00Z", 1), ("2099-12-31T23:59:59Z", 1), ("1999-12-31T23:59:59Z", 0),
              ("2100-01-01T00:00:00Z", 0), ("2031-02-29T00:00:00Z", 0), ("2032-02-29T00:00:00Z", 1),
              ("2031-04-31T00:00:00Z", 0), ("2031-05-01T24:00:00Z", 0), ("2031-05-01T06:60:00Z", 0),
              ("2031-05-01T06:00:60Z", 0), ("2031-05-01 06:00:00Z", 0), ("2031-05-01T06:00:00", 0),
              ("2031-05-01T06:00:00z", 0), ("2031-05-01T06:00:00.0Z", 0), ("2031-5-01T06:00:00Z", 0),
              ("2031-05-01T06:00:00+00:00", 0), ("2031-00-01T06:00:00Z", 0), ("2031-05-00T06:00:00Z", 0),
              ("2031-05-01T06:00:00Z\n", 0), ("２031-05-01T06:00:00Z", 0)]:
    add("3-t-%r" % t, mod(ONE, lambda d, t=t: r0(d, "t", t)))
add("3-t-number", mod(ONE, lambda d: r0(d, "t", 20310501)))
for s in ["S7", "S007", "s07", "S0٧", "T07", "S07 ", "S99", "S00"]:
    add("3-sensor-%r" % s, mod(ONE, lambda d, s=s: r0(d, "sensor", s)))
add("3-value-true", mod(ONE, lambda d: r0(d, "value", True)))
add("3-value-string", mod(ONE, lambda d: r0(d, "value", "12")))
add("3-value-null", mod(ONE, lambda d: r0(d, "value", None)))
for lit in [b"12.25", b"12", b"-0", b"0.5", b"59.99", b"-49.99", b"61", b"-51", b"60.01", b"-50.01", b"1.5", b"0.10"]:
    add("3-value-%s" % lit.decode(), enc(ONE).replace(b"12.5", lit))
add("3.1-F-in", mod(ONE, lambda d: (d.update(unit="F"), r0(d, "value", 139.5))))
add("3.1-F-over", mod(ONE, lambda d: (d.update(unit="F"), r0(d, "value", 140.5))))
add("3.1-K-in", mod(ONE, lambda d: (d.update(unit="K"), r0(d, "value", 223.5))))
add("3.1-K-under", mod(ONE, lambda d: (d.update(unit="K"), r0(d, "value", 222.5))))
add("3.1-K-celsius-value", mod(ONE, lambda d: (d.update(unit="K"), r0(d, "value", 20))))
for q in [0, 3]:
    add("3-q-%d" % q, mod(ONE, lambda d, q=q: r0(d, "q", q)))
for lit in [b"4", b"-1", b"1.0", b"1e0", b"true", b'"1"', b"null"]:
    add("3-q-%s" % lit.decode(), enc(ONE).replace(b'"value": 12.5}', b'"value": 12.5, "q": ' + lit + b"}"))
# ---------------------------------------------------------------- definite: across readings


def times(ts):
    return [{"t": t, "sensor": "S%02d" % (i + 1), "value": 1} for i, t in enumerate(ts)]


add("4.1-out-of-order", mod(BASE, lambda d: d.update(readings=times(
    ["2031-05-01T06:10:00Z", "2031-05-01T06:00:00Z"]))))
add("4.3-span-86400", mod(BASE, lambda d: d.update(readings=times(
    ["2031-05-01T06:00:00Z", "2031-05-02T06:00:00Z"]))))
add("4.3-span-86401", mod(BASE, lambda d: d.update(readings=times(
    ["2031-05-01T06:00:00Z", "2031-05-02T06:00:01Z"]))))
add("4.3-span-across-midnight-ok", mod(BASE, lambda d: d.update(readings=times(
    ["2031-12-31T23:00:00Z", "2032-01-01T01:00:00Z"]))))
add("4.4-uncal-all-q0", mod(BASE, lambda d: (d.update(calibrated=False),
                                               [x.update(q=0) for x in d["readings"]])))
add("4.4-uncal-missing-q", mod(BASE, lambda d: (d.update(calibrated=False),
                                                  [x.update(q=0) for x in d["readings"][1:]])))
add("4.4-uncal-q1", mod(BASE, lambda d: (d.update(calibrated=False),
                                           [x.update(q=0) for x in d["readings"]],
                                           d["readings"][2].update(q=1))))
add("4.4-cal-no-q", mod(BASE, lambda d: [x.pop("q", None) for x in d["readings"]]))
add("4.2-distinct-sensors-same-minute", mod(BASE, lambda d: d.update(readings=[
    {"t": "2031-05-01T06:00:00Z", "sensor": "S01", "value": 1},
    {"t": "2031-05-01T06:00:30Z", "sensor": "S02", "value": 1}])))
add("4.2-same-sensor-same-minute", mod(BASE, lambda d: d.update(readings=[
    {"t": "2031-05-01T06:00:00Z", "sensor": "S01", "value": 1},
    {"t": "2031-05-01T06:00:30Z", "sensor": "S01", "value": 1}])))
# ---------------------------------------------------------------- planted ambiguity witnesses
for u, v in [("C", 60), ("C", -50), ("F", 140), ("K", 223)]:
    add("W-A1-%s-%s" % (u, v), mod(ONE, lambda d, u=u, v=v: (d.update(unit=u), r0(d, "value", v))), "A1")
add("W-A2-same-sensor-two-sweeps", mod(BASE, lambda d: d.update(readings=[
    {"t": "2031-05-01T06:00:00Z", "sensor": "S01", "value": 1},
    {"t": "2031-05-01T06:10:00Z", "sensor": "S01", "value": 1}])), "A2")
add("W-A2-repeated-each-sweep", mod(BASE, lambda d: d.update(readings=[
    {"t": "2031-05-01T06:00:00Z", "sensor": "S01", "value": 1},
    {"t": "2031-05-01T06:00:00Z", "sensor": "S02", "value": 1},
    {"t": "2031-05-01T06:10:00Z", "sensor": "S01", "value": 1},
    {"t": "2031-05-01T06:10:00Z", "sensor": "S02", "value": 1}])), "MULTI")
add("W-A2-repeated-each-sweep-distinct-seconds", mod(BASE, lambda d: d.update(readings=[
    {"t": "2031-05-01T06:00:00Z", "sensor": "S01", "value": 1},
    {"t": "2031-05-01T06:00:05Z", "sensor": "S02", "value": 1},
    {"t": "2031-05-01T06:10:00Z", "sensor": "S01", "value": 1},
    {"t": "2031-05-01T06:10:05Z", "sensor": "S02", "value": 1}])), "A2")
add("W-A3-9-nonbmp", mod(BASE, lambda d: d.update(label="\U0001d538" * 9)), "A3")
add("W-A3-16-emoji", mod(BASE, lambda d: d.update(label="\U0001f321" * 16)), "A3")
add("W-A4-note-null", mod(BASE, lambda d: d.update(note=None)), "A4")
add("W-A5-tie-same-second", mod(BASE, lambda d: d.update(readings=[
    {"t": "2031-05-01T06:00:00Z", "sensor": "S01", "value": 1},
    {"t": "2031-05-01T06:00:00Z", "sensor": "S02", "value": 1}])), "A5")
add("W-A5-tie-in-middle", mod(BASE, lambda d: d.update(readings=[
    {"t": "2031-05-01T06:00:00Z", "sensor": "S01", "value": 1},
    {"t": "2031-05-01T06:10:00Z", "sensor": "S02", "value": 1},
    {"t": "2031-05-01T06:10:00Z", "sensor": "S03", "value": 1},
    {"t": "2031-05-01T06:20:00Z", "sensor": "S04", "value": 1}])), "A5")
for lit in [b"12.500", b"12.50", b"1.25e1", b"1E1", b"12.0000"]:
    add("W-A6-%s" % lit.decode(), enc(ONE).replace(b"12.5", lit), "A6?")


def main():
    out, bad = [], []
    for i, (rule, raw, amb) in enumerate(P):
        verdicts = {tuple(c.values()): mtr_ref.accepts(raw, c) for c in COMBOS}
        base = mtr_ref.accepts(raw)
        active = [a for a in AMB if mtr_ref.accepts(raw, {a: "B"}) != base]
        constant = len(set(verdicts.values())) == 1
        if amb is None:
            kind = "definite"
            if not constant:
                bad.append((rule, "definite probe is not invariant", active))
        elif amb == "MULTI":
            kind = "multi"
        elif amb == "A6?":
            kind = "witness" if active == ["A6"] else "definite"
            amb = "A6" if kind == "witness" else None
        else:
            kind = "witness"
            if active != [amb]:
                bad.append((rule, "witness does not isolate", active))
        rec = {"id": "p%03d" % i, "rule": rule, "kind": kind, "ambiguity": amb if kind == "witness" else None,
               "expected_A": base, "b64": base64.b64encode(raw).decode()}
        if kind == "witness":
            rec["expected_B"] = mtr_ref.accepts(raw, {amb: "B"})
        out.append(rec)
    if bad:
        for x in bad:
            print("BAD", x, file=sys.stderr)
        sys.exit(1)
    (HERE / "probes.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in out))
    from collections import Counter
    print(Counter(r["kind"] for r in out), Counter(r["ambiguity"] for r in out if r["kind"] == "witness"))
    print("definite accept/reject:", Counter(r["expected_A"] for r in out if r["kind"] == "definite"))


if __name__ == "__main__":
    main()

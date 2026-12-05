#!/usr/bin/env python3
"""Independent Caliper checker. Shares no scoring code with caliper.py.

Verifies: the register's hash chain link by link (any edited, reordered or
backdated forecast breaks it); outcome bindings (each resolution names an
existing forecast by id AND its exact entry hash, no duplicates, legal
results); probability legality; and the scorecard — every Brier, Murphy
component, roster of ambiguous/pending ids and per-forecast row is
re-derived from raw register+outcomes in exact arithmetic and must match
to the digit. Exit 0 only when valid.
"""
import hashlib
import json
import sys
from fractions import Fraction

GENESIS = "0" * 64


class Invalid(ValueError):
    pass


def require(ok, msg):
    if not ok:
        raise Invalid(msg)


def canonical(v):
    return json.dumps(v, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def verify(reg, outcomes, card):
    try:
        require(reg.get("schema") == "caliper.register.v1", "bad register schema")
        head, ids = GENESIS, set()
        for e in reg["forecasts"]:
            require(set(e) == {"forecast", "prev", "hash"}, "bad entry shape")
            require(e["prev"] == head, "chain break: prev mismatch")
            h = hashlib.sha256(canonical(
                {"forecast": e["forecast"], "prev": e["prev"]})).hexdigest()
            require(h == e["hash"], "chain break: entry hash mismatch")
            f = e["forecast"]
            require(set(f) == {"id", "by", "statement", "p", "resolve_by",
                               "criteria", "provenance"}, "bad forecast shape")
            require(f["id"] not in ids, "duplicate forecast id")
            ids.add(f["id"])
            # TYPEPIN-02: the producer only ever emits decimal strings; a
            # chain-consistent float p would otherwise be scored with its
            # binary approximation. Type gate before any comparison.
            require(type(f["p"]) is str, "p must be a decimal string")
            p = Fraction(f["p"])
            require(0 < p < 1, "illegal probability")
            head = e["hash"]
        require(reg["head"] == head, "head mismatch")
        require(outcomes.get("schema") == "caliper.outcomes.v1"
                and outcomes.get("register_id") == reg["id"], "bad outcomes")
        by_id = {e["forecast"]["id"]: e for e in reg["forecasts"]}
        seen = set()
        for o in outcomes["outcomes"]:
            require(set(o) == {"forecast_id", "result", "evidence",
                               "resolved_on", "forecast_hash"}, "bad outcome")
            require(o["forecast_id"] in by_id, "outcome for unknown forecast")
            require(o["forecast_id"] not in seen, "duplicate outcome")
            seen.add(o["forecast_id"])
            require(o["forecast_hash"] == by_id[o["forecast_id"]]["hash"],
                    "outcome bound to a different forecast version")
            require(o["result"] in ("TRUE", "FALSE", "AMBIGUOUS"),
                    "illegal result")
        # recompute the scorecard
        require(card.get("schema") == "caliper.scorecard.v1"
                and card.get("register_id") == reg["id"]
                and card.get("register_head") == reg["head"],
                "scorecard not bound to this register")
        authors = {}
        ambiguous = []
        for o in outcomes["outcomes"]:
            f = by_id[o["forecast_id"]]["forecast"]
            if o["result"] == "AMBIGUOUS":
                ambiguous.append(f["id"])
                continue
            p = Fraction(f["p"])
            y = 1 if o["result"] == "TRUE" else 0
            authors.setdefault(f["by"], []).append((f["id"], f["p"], p, y,
                                                    o["result"]))
        pending = [e["forecast"]["id"] for e in reg["forecasts"]
                   if e["forecast"]["id"] not in seen]
        require(card["ambiguous"] == ambiguous, "ambiguous roster mismatch")
        require(card["pending"] == pending, "pending roster mismatch")
        require(set(card["authors"]) == set(authors), "author roster mismatch")
        for name, rows in authors.items():
            a = card["authors"][name]
            n = len(rows)
            # TYPEPIN-02 (2026-12-05), replacing TYPEPIN-01's bool-only
            # guard: excluding bool did not make n an integer field (2.0
            # passed). type(...) is int subsumes the bool guard, since
            # type(True) is bool. Rule: == against a value that passed no
            # type gate is never a type check.
            require(type(a["n"]) is int,
                    "n must be a JSON integer, not a boolean, float or string")
            require(a["n"] == n, "n mismatch")
            for fld in ("brier_exact", "reliability", "resolution",
                        "uncertainty"):
                require(type(a[fld]) is str,
                        f"{fld} must be an exact rational string")
            for r in a["forecasts"]:
                require(type(r["brier"]) is str,
                        "per-forecast brier must be an exact rational string")
            mean_b = sum((p - y) ** 2 for _, _, p, y, _ in rows) / n
            require(Fraction(a["brier_exact"]) == mean_b, "Brier mismatch")
            ybar = Fraction(sum(y for *_, y, _ in [
                (i, s, p, y, r) for i, s, p, y, r in rows]), n)
            bins = {}
            for _, _, p, y, _ in rows:
                bins.setdefault(p, []).append(y)
            rel = sum(Fraction(len(g), n) * (p - Fraction(sum(g), len(g))) ** 2
                      for p, g in bins.items())
            res = sum(Fraction(len(g), n) * (Fraction(sum(g), len(g)) - ybar) ** 2
                      for p, g in bins.items())
            unc = ybar * (1 - ybar)
            require(Fraction(a["reliability"]) == rel
                    and Fraction(a["resolution"]) == res
                    and Fraction(a["uncertainty"]) == unc,
                    "Murphy decomposition mismatch")
            require(mean_b == rel - res + unc, "Murphy identity violated")
            got = [(r["id"], r["p"], r["result"], Fraction(r["brier"]))
                   for r in a["forecasts"]]
            want = [(i, s, r, (p - y) ** 2) for i, s, p, y, r in rows]
            require(got == want, "per-forecast rows mismatch")
        return {"valid": True, "errors": [],
                "metrics": {"forecasts": len(reg["forecasts"]),
                            "resolved": len(seen) - len(ambiguous),
                            "ambiguous": len(ambiguous),
                            "pending": len(pending)}}
    except (Invalid, KeyError, TypeError, ValueError) as e:
        return {"valid": False, "errors": [str(e)[:300]], "metrics": {}}


def _read(path):
    with open(path, "rb") as fh:
        data = fh.read(2_000_001)
    require(len(data) <= 2_000_000, "input exceeds 2 MB")
    def unique(pairs):
        d = {}
        for k, v in pairs:
            require(k not in d, "duplicate JSON key")
            d[k] = v
        return d
    return json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique,
                      parse_constant=lambda _: (_ for _ in ()).throw(
                          Invalid("non-finite JSON")))


def main():
    try:
        out = verify(_read(sys.argv[1]), _read(sys.argv[2]), _read(sys.argv[3]))
    except (Invalid, OSError, ValueError, IndexError) as e:
        out = {"valid": False, "errors": [str(e)[:300]], "metrics": {}}
    print(json.dumps(out, ensure_ascii=False))
    return 0 if out["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Caliper: a standalone verifiable-forecasting bench (Frankenstein Lab).

One stdlib file. Registers probabilistic forecasts in a tamper-evident
hash chain, records resolutions separately (outcomes never touch the
forecasts), and scores with EXACT rational arithmetic (probabilities are
decimal strings, Brier scores are fractions — nothing to round, nothing
to launder). An independent checker (check_caliper.py) re-derives
everything and rejects forgeries.

Honesty constraints built in, learned the hard way this week:
 - The chain binds CONTENT, not time: snapshot binding is not temporal
   provenance (Codex's distinction). Entries carry a `provenance` field;
   reconstructed historical forecasts must say so.
 - AMBIGUOUS is a first-class resolution: a forecast whose criteria could
   not split the observed outcome is excluded from scoring and listed,
   never silently dropped or force-resolved.
 - Scores are per-author and carry n: a Brier on n=1 is a number, not a
   verdict. The instrument prints the caveat with the score.

CLI: caliper.py new REG_ID > reg.json
     caliper.py add reg.json forecast.json > reg2.json
     caliper.py resolve reg.json outcomes.json resolution.json > out2.json
     caliper.py score reg.json outcomes.json > scorecard.json
"""
import hashlib
import json
import sys
from fractions import Fraction

GENESIS = "0" * 64


def canonical(v):
    return json.dumps(v, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def sha(v):
    return hashlib.sha256(canonical(v)).hexdigest()


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def parse_p(s):
    require(isinstance(s, str), "probability must be a decimal string")
    f = Fraction(s)
    require(0 < f < 1, "probability must be strictly between 0 and 1")
    return f


def validate_forecast(f):
    require(type(f) is dict and set(f) == {
        "id", "by", "statement", "p", "resolve_by", "criteria", "provenance"},
        "forecast needs exactly id/by/statement/p/resolve_by/criteria/provenance")
    for k in ("id", "by", "statement", "resolve_by", "criteria", "provenance"):
        require(isinstance(f[k], str) and 0 < len(f[k]) <= 2000, f"bad {k}")
    parse_p(f["p"])


def new_register(reg_id):
    return {"schema": "caliper.register.v1", "id": reg_id,
            "forecasts": [], "head": GENESIS}


def add_forecast(reg, forecast):
    validate_forecast(forecast)
    require(all(e["forecast"]["id"] != forecast["id"] for e in reg["forecasts"]),
            "duplicate forecast id")
    entry = {"forecast": forecast, "prev": reg["head"]}
    h = sha(entry)
    reg["forecasts"].append({**entry, "hash": h})
    reg["head"] = h
    return reg


def new_outcomes(reg):
    return {"schema": "caliper.outcomes.v1", "register_id": reg["id"],
            "outcomes": []}


def resolve(reg, outcomes, resolution):
    require(type(resolution) is dict and set(resolution) == {
        "forecast_id", "result", "evidence", "resolved_on"}, "bad resolution")
    require(resolution["result"] in ("TRUE", "FALSE", "AMBIGUOUS"),
            "result must be TRUE/FALSE/AMBIGUOUS")
    entry = next((e for e in reg["forecasts"]
                  if e["forecast"]["id"] == resolution["forecast_id"]), None)
    require(entry is not None, "resolution references unknown forecast")
    require(all(o["forecast_id"] != resolution["forecast_id"]
                for o in outcomes["outcomes"]), "duplicate resolution")
    outcomes["outcomes"].append({**resolution, "forecast_hash": entry["hash"]})
    return outcomes


def score(reg, outcomes):
    by_id = {e["forecast"]["id"]: e for e in reg["forecasts"]}
    authors = {}
    ambiguous, pending = [], []
    resolved_ids = {o["forecast_id"] for o in outcomes["outcomes"]}
    for o in outcomes["outcomes"]:
        f = by_id[o["forecast_id"]]["forecast"]
        if o["result"] == "AMBIGUOUS":
            ambiguous.append(f["id"])
            continue
        p = parse_p(f["p"])
        y = 1 if o["result"] == "TRUE" else 0
        a = authors.setdefault(f["by"], {"n": 0, "sq": Fraction(0), "rows": []})
        a["n"] += 1
        a["sq"] += (p - y) ** 2
        a["rows"].append({"id": f["id"], "p": f["p"], "result": o["result"],
                          "brier": str((p - y) ** 2)})
    for e in reg["forecasts"]:
        if e["forecast"]["id"] not in resolved_ids:
            pending.append(e["forecast"]["id"])
    card = {"schema": "caliper.scorecard.v1", "register_id": reg["id"],
            "register_head": reg["head"], "authors": {}, "ambiguous": ambiguous,
            "pending": pending,
            "caveat": "Brier on small n is a number, not a verdict; "
                      "the register exists so n can grow."}
    # Murphy decomposition over exact-p bins, per author, with identity check
    for name, a in authors.items():
        n = a["n"]
        mean_b = a["sq"] / n
        ys = [(parse_p(by_id[r["id"]]["forecast"]["p"]),
               1 if r["result"] == "TRUE" else 0) for r in a["rows"]]
        ybar = Fraction(sum(y for _, y in ys), n)
        bins = {}
        for p, y in ys:
            bins.setdefault(p, []).append(y)
        rel = sum(Fraction(len(g), n) * (p - Fraction(sum(g), len(g))) ** 2
                  for p, g in bins.items())
        res = sum(Fraction(len(g), n) * (Fraction(sum(g), len(g)) - ybar) ** 2
                  for p, g in bins.items())
        unc = ybar * (1 - ybar)
        assert mean_b == rel - res + unc, "Murphy identity violated"
        card["authors"][name] = {
            "n": n, "brier_exact": str(mean_b), "brier": float(mean_b),
            "reliability": str(rel), "resolution": str(res),
            "uncertainty": str(unc), "forecasts": a["rows"]}
    return card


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
                          ValueError("non-finite JSON")))


def main():
    try:
        cmd = sys.argv[1]
        if cmd == "new":
            out = new_register(sys.argv[2])
        elif cmd == "add":
            out = add_forecast(_read(sys.argv[2]), _read(sys.argv[3]))
        elif cmd == "resolve":
            out = resolve(_read(sys.argv[2]), _read(sys.argv[3]),
                          _read(sys.argv[4]))
        elif cmd == "score":
            out = score(_read(sys.argv[2]), _read(sys.argv[3]))
        else:
            raise ValueError("command must be new/add/resolve/score")
        print(json.dumps(out, ensure_ascii=False, allow_nan=False))
        return 0
    except (ValueError, OSError, IndexError, KeyError) as e:
        print(json.dumps({"status": "INVALID_INPUT", "error": str(e)}))
        return 2


if __name__ == "__main__":
    sys.exit(main())

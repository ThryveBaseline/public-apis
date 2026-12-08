import json, re, datetime
from decimal import Decimal


class _I(Decimal):
    pass


class _F(Decimal):
    pass


def _bad(_):
    raise ValueError


def _pairs(p):
    d = {}
    for k, v in p:
        if k in d:
            raise ValueError
        d[k] = v
    return d


def _nosurr(x):
    if isinstance(x, str):
        return not any('\ud800' <= c <= '\udfff' for c in x)
    if isinstance(x, dict):
        return all(_nosurr(k) and _nosurr(v) for k, v in x.items())
    if isinstance(x, list):
        return all(_nosurr(v) for v in x)
    return True


_ST = re.compile(r'[A-Z]{2}[0-9]{1,4}')
_T = re.compile(r'([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})Z')
_SE = re.compile(r'S[0-9]{2}')
_RANGE = {"C": (-50, 60), "F": (-58, 140), "K": (223, 333)}


def _check(d):
    if not isinstance(d, dict):
        return False
    req = {"station", "unit", "calibrated", "label", "readings"}
    if not req <= d.keys() or not d.keys() <= req | {"note"}:
        return False
    s = d["station"]
    if not isinstance(s, str) or not _ST.fullmatch(s):
        return False
    u = d["unit"]
    if not isinstance(u, str) or u not in _RANGE:
        return False
    if not isinstance(d["calibrated"], bool):
        return False
    l = d["label"]
    if not isinstance(l, str) or not 1 <= len(l) <= 16:
        return False
    if "note" in d and not isinstance(d["note"], str):
        return False
    rs = d["readings"]
    if not isinstance(rs, list) or not 1 <= len(rs) <= 50:
        return False
    lo, hi = _RANGE[u]
    times = []
    for r in rs:
        if not isinstance(r, dict):
            return False
        if not {"t", "sensor", "value"} <= r.keys() or not r.keys() <= {"t", "sensor", "value", "q"}:
            return False
        t = r["t"]
        if not isinstance(t, str):
            return False
        m = _T.fullmatch(t)
        if not m:
            return False
        Y, Mo, D, H, Mi, S = map(int, m.groups())
        if not 2000 <= Y <= 2099 or H > 23 or Mi > 59 or S > 59:
            return False
        try:
            dt = datetime.datetime(Y, Mo, D, H, Mi, S)
        except ValueError:
            return False
        se = r["sensor"]
        if not isinstance(se, str) or not _SE.fullmatch(se):
            return False
        v = r["value"]
        if not isinstance(v, (_I, _F)):
            return False
        if not v.is_finite():
            return False
        if v.as_tuple().exponent < 0:
            # strip trailing zeros
            if v != v.quantize(Decimal("0.01")):
                return False
        if not (lo <= v <= hi):
            return False
        if "q" in r:
            q = r["q"]
            if not isinstance(q, _I) or not 0 <= q <= 3:
                return False
        elif not d["calibrated"]:
            return False
        if not d["calibrated"] and r["q"] != 0:
            return False
        times.append(dt)
    for a, b in zip(times, times[1:]):
        if b < a:
            return False
    if (times[-1] - times[0]).total_seconds() > 86400:
        return False
    seen = {}
    for r, dt in zip(rs, times):
        key = dt.replace(second=0)
        ss = seen.setdefault(key, set())
        if r["sensor"] in ss:
            return False
        ss.add(r["sensor"])
    return True


def accepts(raw: bytes) -> bool:
    try:
        if not isinstance(raw, (bytes, bytearray)) or len(raw) > 16384:
            return False
        raw = bytes(raw)
        if raw.startswith(b"\xef\xbb\xbf"):
            return False
        text = raw.decode("utf-8")
        d = json.loads(text, parse_constant=_bad, object_pairs_hook=_pairs,
                       parse_int=lambda s: _I(s), parse_float=lambda s: _F(s))
        if not _nosurr(d):
            return False
        return bool(_check(d))
    except Exception:
        return False

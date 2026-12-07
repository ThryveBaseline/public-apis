"""My own reading of CONTRACT.md, used only to sanity-check probe labels (not a variant)."""
import datetime
import json
import re


class Bad(Exception):
    pass


def _pairs(pairs):
    seen = set()
    for k, _ in pairs:
        if k in seen:
            raise Bad("dup " + k)
        seen.add(k)
    return dict(pairs)


def _const(c):
    raise Bad("const " + c)


def is_int(v):
    return type(v) is int


TIME = re.compile(r"[0-9]{2}:[0-9]{2}\Z")


def tmin(v):
    if v is None:
        return None
    if not isinstance(v, str) or not TIME.match(v):
        raise Bad("time")
    h, m = int(v[:2]), int(v[3:])
    if h > 23 or m > 59:
        raise Bad("time range")
    return h * 60 + m


def check(raw):
    if len(raw) > 32768:
        raise Bad("size")
    if raw.startswith(b"\xef\xbb\xbf"):
        raise Bad("bom")
    try:
        txt = raw.decode("utf-8", "strict")
    except UnicodeDecodeError:
        raise Bad("utf8")
    try:
        d = json.loads(txt, object_pairs_hook=_pairs, parse_constant=_const)
    except Bad:
        raise
    except (ValueError, RecursionError):
        raise Bad("json")
    if not isinstance(d, dict):
        raise Bad("not obj")
    req = {"service_id", "operator", "service_date", "capacity", "stops"}
    opt = {"reserved", "cancelled", "notes"}
    if not req <= set(d) or set(d) - req - opt:
        raise Bad("members")
    s = d["service_id"]
    if not isinstance(s, str) or not re.fullmatch(r"[A-Z]{2}[0-9]{4}", s):
        raise Bad("sid")
    if d["operator"] not in ("NORTHLINE", "COASTAL", "METRO") or not isinstance(d["operator"], str):
        raise Bad("op")
    sd = d["service_date"]
    if not isinstance(sd, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", sd):
        raise Bad("date fmt")
    try:
        dt = datetime.date(int(sd[:4]), int(sd[5:7]), int(sd[8:]))
    except ValueError:
        raise Bad("date real")
    if not datetime.date(2025, 1, 1) <= dt <= datetime.date(2030, 12, 31):
        raise Bad("date range")
    cap = d["capacity"]
    if not is_int(cap) or not 50 <= cap <= 1200:
        raise Bad("cap")
    if "reserved" in d:
        r = d["reserved"]
        if not is_int(r) or not 0 <= r <= cap:
            raise Bad("res")
    st = d["stops"]
    if not isinstance(st, list) or not 2 <= len(st) <= 24:
        raise Bad("stops")
    codes = []
    prev = None
    for i, so in enumerate(st):
        if not isinstance(so, dict) or set(so) != {"code", "arr", "dep", "platform"}:
            raise Bad("stop members")
        c = so["code"]
        if not isinstance(c, str) or not re.fullmatch(r"[A-Z]{3}", c):
            raise Bad("code")
        if c in codes:
            raise Bad("dup code")
        codes.append(c)
        a, dp = tmin(so["arr"]), tmin(so["dep"])
        pl = so["platform"]
        if not is_int(pl) or not 1 <= pl <= 12:
            raise Bad("platform")
        if i == 0:
            if a is not None or dp is None:
                raise Bad("first")
        elif i == len(st) - 1:
            if a is None or dp is not None:
                raise Bad("last")
        else:
            if a is None or dp is None:
                raise Bad("mid null")
            if not (a <= dp and dp - a <= 15):
                raise Bad("dwell")
        if i > 0 and not a > prev:
            raise Bad("order")
        prev = dp
    if "cancelled" in d:
        cn = d["cancelled"]
        if not isinstance(cn, list) or not cn:
            raise Bad("canc")
        mids = codes[1:-1]
        seen = []
        for x in cn:
            if not isinstance(x, str) or x not in mids or x in seen:
                raise Bad("canc item")
            seen.append(x)
    if "notes" in d:
        n = d["notes"]
        if not isinstance(n, str) or len(n) > 200:
            raise Bad("notes")
    return True


def verdict(raw):
    if isinstance(raw, str):
        raw = raw.encode("utf-8")
    try:
        check(raw)
        return "A", "ok"
    except Bad as e:
        return "R", str(e)

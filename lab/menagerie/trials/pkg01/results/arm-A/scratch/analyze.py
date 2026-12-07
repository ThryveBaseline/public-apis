"""Scratch: list every rule each probe breaks, to spot multi-violation probes."""
import base64, json, sys, os
ARM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ARM, "tool"))
import oracle
m = oracle.model; sj = oracle.strictjson

def isint(v):
    return getattr(type(v), "json_number", False) and v.is_integer_syntax

def explain(raw):
    out = []
    if len(raw) > 32768: out.append("1.1size")
    if raw.startswith(b"\xef\xbb\xbf"): out.append("1.2bom"); raw = raw[3:]
    try: text = raw.decode("utf-8")
    except UnicodeDecodeError:
        out.append("1.3utf8"); text = raw.decode("utf-8", "replace")
    try: d = sj.loads(text)
    except sj.JSONError as e:
        out.append("2.x json(%s)" % str(e)[:40]); return out
    if not isinstance(d, dict): return out + ["2.1notobject"]
    for k in m.REQUIRED:
        if k not in d: out.append("3.1missing:" + k)
    for k in d:
        if k not in m.REQUIRED + m.OPTIONAL: out.append("3.1extra:" + k)
    def chk(name, cond):
        if not cond: out.append(name)
    if "service_id" in d:
        s = d["service_id"]; chk("3.2sid", isinstance(s, str) and len(s) == 6 and all("A" <= c <= "Z" for c in s[:2]) and all("0" <= c <= "9" for c in s[2:]))
    if "operator" in d: chk("3.3op", isinstance(d["operator"], str) and d["operator"] in m.OPERATORS)
    if "service_date" in d: chk("3.4date", m._date_ok(d["service_date"]))
    cap = None
    if "capacity" in d:
        cap = d["capacity"].int_value() if isint(d["capacity"]) else None
        chk("3.5cap", cap is not None and 50 <= cap <= 1200)
    if "reserved" in d:
        r = d["reserved"].int_value() if isint(d["reserved"]) else None
        chk("3.6res", r is not None and 0 <= r and (cap is None or r <= cap))
    codes = []
    if "stops" in d:
        st = d["stops"]
        if not isinstance(st, list): out.append("3.7stops-type")
        else:
            if not 2 <= len(st) <= 24: out.append("3.7stops-len")
            prev = None; n = len(st)
            for i, s in enumerate(st):
                if not isinstance(s, dict): out.append("3.7stop-type@%d" % i); prev = None; continue
                if set(s) != set(m.STOP_MEMBERS): out.append("3.7stop-members@%d" % i)
                c = s.get("code")
                if not (isinstance(c, str) and len(c) == 3 and all("A" <= x <= "Z" for x in c)): out.append("3.7code@%d" % i)
                if isinstance(c, str):
                    if c in codes: out.append("3.7code-dup@%d" % i)
                    codes.append(c)
                p = s.get("platform")
                if "platform" in s and not (isint(p) and 1 <= p.int_value() <= 12): out.append("3.7plat@%d" % i)
                a_raw, d_raw = s.get("arr", "MISSING"), s.get("dep", "MISSING")
                a = m._time(a_raw); dd = m._time(d_raw)
                for raw_, t_, nm in ((a_raw, a, "arr"), (d_raw, dd, "dep")):
                    if raw_ not in (None, "MISSING") and t_ is None: out.append("3.7time-fmt-%s@%d" % (nm, i))
                if i == 0:
                    if a_raw is not None or dd is None: out.append("3.7role-first")
                elif i == n - 1:
                    if a is None or d_raw is not None: out.append("3.7role-last")
                else:
                    if a is None or dd is None: out.append("3.7role-mid@%d" % i)
                    elif a > dd or dd - a > 15: out.append("3.7dwell@%d" % i)
                if i > 0 and a is not None and prev is not None and not a > prev: out.append("3.7order@%d" % i)
                prev = dd
    if "cancelled" in d:
        c = d["cancelled"]
        if not isinstance(c, list) or not c: out.append("3.8canc-type/empty")
        else:
            seen = []
            for x in c:
                if not isinstance(x, str) or x not in codes[1:-1]: out.append("3.8canc-member")
                elif x in seen: out.append("3.8canc-dup")
                seen.append(x)
    if "notes" in d:
        chk("3.9notes", isinstance(d["notes"], str) and len(d["notes"]) <= 200)
    return out

multi = 0
for ln in open(os.path.join(ARM, "probes.jsonl")):
    o = json.loads(ln); raw = base64.b64decode(o["b64"])
    ex = explain(raw)
    ok = o["expect"] == "ACCEPT"
    flag = ""
    if ok and ex: flag = "  <<< ACCEPT but explain found " + str(ex)
    if not ok and not ex: flag = "  <<< REJECT with no reason"
    if not ok and len(ex) > 1: flag = "  (multi)"; multi += 1
    if flag or "-v" in sys.argv:
        print("%-28s %-6s %s%s" % (o["id"], o["expect"], ex, flag))
print("multi-violation REJECT probes:", multi)

# Independent verification of GPT's constructive answers (python3 -I).
# Per-command latched-lamp reads; reset between trials clears lamp always,
# matcher memory only under CLEAN contract. Initially empty matcher.
MECHS = {"AA": {"AA"}, "AB": {"AB"}, "BA": {"BA"}, "BB": {"BB"}, "OR": {"AA","BB"}}
def trace(words, trials, sticky, coarse=False):
    out, last = [], None
    for t in trials:
        lamp = False; tr = []
        if not sticky: last = None
        for ch in t:
            if last is not None and (last + ch) in words: lamp = True
            tr.append(1 if lamp else 0); last = ch
        out.append(tr[-1] if coarse else tr)
    flat = [b for tr in out for b in (tr if isinstance(tr, list) else [tr])]
    return "".join(map(str, flat))
def check(trials, coarse, label, expect=None):
    sigs = {}
    for m, w in MECHS.items():
        sigs[m] = {trace(w, trials, s, coarse) for s in (False, True)}
    ok = all(not (sigs[a] & sigs[b]) for a in MECHS for b in MECHS if a < b)
    print(f"{label}: cross-mechanism signature sets disjoint across BOTH contracts: {ok}")
    for m in MECHS: print(f"  {m:3} clean/sticky: {trace(MECHS[m], trials, False, coarse)} / {trace(MECHS[m], trials, True, coarse)}")
    return ok
a = check(["AAB", "BB"], False, "GPT construction 1: AAB|BB, per-command reads")
b = check(["AA", "AB", "BB"], True, "GPT construction 2: AA|AB|BB, end-of-trial reads")
print(); print("VERDICT:", "both constructions VERIFIED" if a and b else "DISCREPANCY FOUND")

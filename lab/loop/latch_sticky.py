# The Sticky Matcher — counterexample to the latch fixture's preparation
# contract (Frankenstein Lab; python3 -I). Mechanisms: substring latches over
# {A,B}, words of length 2: AA, AB, BA, BB, and OR={AA,BB}. Lamp latches at
# first completion. Protocol (Codex's frozen optimum): T1=AA, reset, T2=ABB.
# Contracts: CLEAN reset clears lamp+matcher memory; STICKY clears lamp only.
MECHS = {"AA": {"AA"}, "AB": {"AB"}, "BA": {"BA"}, "BB": {"BB"}, "OR": {"AA","BB"}}
def run(words, sticky):
    sig, last = [], None
    for trial in ("AA", "ABB"):
        lamp_pos = None
        if not sticky: last = None          # clean reset clears memory
        for i, ch in enumerate(trial, 1):
            if last is not None and (last + ch) in words and lamp_pos is None:
                lamp_pos = i
            last = ch
        sig.append(lamp_pos)
    return tuple(sig)                        # fine signature: first-fire positions
coarse = lambda s: tuple(p is not None for p in s)
rows = {}
for name, w in MECHS.items():
    for contract in ("clean", "sticky"):
        rows[(name, contract)] = run(w, contract == "sticky")
print(f"{'mech':4} {'contract':7} {'fine (T1,T2 first-fire pos)':28} coarse")
for (n, c), s in rows.items(): print(f"{n:4} {c:7} {str(s):28} {coarse(s)}")
print()
# Collision findings
assert coarse(rows[("AA","sticky")]) == coarse(rows[("OR","clean")]) == (True, True)
print("FINDING 1 (coarse reads): sticky-AA == clean-OR == (on,on).")
print("  A plain AA latch with lamp-only reset IMPERSONATES the OR latch;")
print("  the frozen 5-command protocol certifies the wrong identity with")
print("  full confidence. Separation proof was correct — within its contract.")
assert rows[("AA","sticky")] == rows[("OR","sticky")]
print("FINDING 2 (fine reads): sticky-AA == sticky-OR == (2, 1).")
print("  Finer granularity exposes the contract violation (T2 fires at pos 1,")
print("  impossible for any clean length-2 word) but STILL cannot identify")
print("  the mechanism: AA and OR collide inside the sticky world.")
# Probe analysis: post-reset single-A probe
print()
print("FINDING 3 (the entangled check): probe = after reset, send single 'A', read.")
for name, w in MECHS.items():
    fires = ("AA" in w)                      # residue 'A' + 'A' completes AA only
    print(f"  mech {name:3}: sticky world -> probe {'FIRES (fault detected)' if fires else 'silent (fault INVISIBLE)'}")
print("  Detection coverage depends on the HIDDEN mechanism itself: the")
print("  preparation-contract check and the identification target are entangled.")
print("  LOOP-1.1's corruption-distance budget assumed check/claim independence;")
print("  this fixture breaks that assumption — a genuinely new failure class.")

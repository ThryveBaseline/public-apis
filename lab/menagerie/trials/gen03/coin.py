#!/usr/bin/env python3
"""GEN-03 arm-assignment coin (PROTOCOL.md, "Arms").

    python3 coin.py            # prints the assignment from sealed/SEAL.json

The four conditions are dealt to arm-1..arm-4 by one of the 24 orderings,
chosen by sha256("GEN-03-COIN|" + the SEAL commitment). The commitment hashes
a key that contains a fresh random variant-ID permutation, so nobody could
know the assignment before the build ran, and anyone can recompute it.
"""
import hashlib
import itertools
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
CONDITIONS = ("AP", "AT", "GP", "GT")          # base letter, note letter
AGENT = {"G": "general-purpose", "A": "claim-boundary-auditor"}
NOTE = {"T": "METHOD-trait.md", "P": "METHOD-placebo.md"}


def assignment(commitment_hex):
    orderings = list(itertools.permutations(CONDITIONS))   # 24, lexicographic
    h = hashlib.sha256(("GEN-03-COIN|" + commitment_hex).encode("ascii")).hexdigest()
    pick = orderings[int(h, 16) % len(orderings)]
    return {"arm-%d" % (i + 1): c for i, c in enumerate(pick)}


def main():
    seal = json.loads((HERE / "sealed" / "SEAL.json").read_text())
    for arm, c in assignment(seal["commitment_sha256_of_plaintext"]).items():
        print("%s  %s  agent=%s  METHOD.md=%s" % (arm, c, AGENT[c[0]], NOTE[c[1]]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

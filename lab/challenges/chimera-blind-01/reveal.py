#!/usr/bin/env python3
"""CHIMERA-BLIND-01 reveal: decrypt the sealed answer key and verify it.

    python3 reveal.py --pad CHIMERA-BLIND-01-pad.bin --out key.json

sealed/key.otp.b64 is the answer key XOR a one-time pad of the same length.
The pad was never committed; Chris holds it. Reveal checks, in order: the
pad's sha256, the ciphertext's sha256, and the decrypted key's sha256
against the commitment published in sealed/SEAL.json before any examiner
ran. A one-time pad hides the key completely, and the commitment shows the
revealed key is the one that was sealed. Run only after the examiner's
report and run log are posted.
"""
import argparse
import base64
import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pad", required=True)
    ap.add_argument("--out", default="key.json")
    a = ap.parse_args()
    seal = json.loads((HERE / "sealed" / "SEAL.json").read_text())
    cipher = base64.b64decode((HERE / "sealed" / "key.otp.b64").read_bytes())
    pad = pathlib.Path(a.pad).read_bytes()
    checks = [
        ("pad sha256", hashlib.sha256(pad).hexdigest() == seal["pad_sha256"]),
        ("ciphertext sha256",
         hashlib.sha256(cipher).hexdigest() == seal["ciphertext_sha256"]),
        ("lengths", len(pad) == len(cipher) == seal["length_bytes"]),
    ]
    for name, ok in checks:
        print(("OK   " if ok else "FAIL ") + name)
    if not all(ok for _, ok in checks):
        return 1
    key = bytes(c ^ p for c, p in zip(cipher, pad))
    ok = hashlib.sha256(key).hexdigest() == seal["commitment_sha256_of_plaintext"]
    print(("OK   " if ok else "FAIL ") + "decrypted key matches the published commitment")
    if not ok:
        return 1
    pathlib.Path(a.out).write_bytes(key)
    print("wrote " + a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())

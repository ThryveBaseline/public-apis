#!/usr/bin/env python3
"""CHIMERA-BLIND-01 reveal: decrypt the sealed answer key and verify it.

    python3 reveal.py --key-hex <64 hex characters> --out key.json

sealed/key.shake256.b64 is the answer key XOR a SHAKE-256 keystream derived
from a 256-bit reveal key. The reveal key was never committed; Chris holds
it. Reveal checks, in order: the reveal key's sha256, the ciphertext's
sha256, and the decrypted key's sha256 against the commitment published in
sealed/SEAL.json before any examiner ran. The commitment is what shows the
revealed answer key is the one that was sealed. Run only after the
examiner's report and run log are posted.

The superseded one-time-pad ciphertext (commit 4719418) still decrypts to
the same plaintext with the original pad file; either route must match the
same commitment.
"""
import argparse
import base64
import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
DOMAIN = b"CHIMERA-BLIND-01/v2|"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--key-hex", required=True)
    ap.add_argument("--out", default="key.json")
    a = ap.parse_args()
    seal = json.loads((HERE / "sealed" / "SEAL.json").read_text())
    try:
        rkey = bytes.fromhex(a.key_hex.strip())
    except ValueError:
        print("FAIL reveal key is not hex")
        return 1
    cipher = base64.b64decode((HERE / "sealed" / seal["ciphertext_file"]).read_bytes())
    checks = [
        ("reveal key sha256", hashlib.sha256(rkey).hexdigest() == seal["reveal_key_sha256"]),
        ("ciphertext sha256",
         hashlib.sha256(cipher).hexdigest() == seal["ciphertext_sha256"]),
        ("length", len(cipher) == seal["length_bytes"]),
    ]
    for name, ok in checks:
        print(("OK   " if ok else "FAIL ") + name)
    if not all(ok for _, ok in checks):
        return 1
    stream = hashlib.shake_256(DOMAIN + rkey).digest(len(cipher))
    key = bytes(c ^ s for c, s in zip(cipher, stream))
    ok = hashlib.sha256(key).hexdigest() == seal["commitment_sha256_of_plaintext"]
    print(("OK   " if ok else "FAIL ") + "decrypted key matches the published commitment")
    if not ok:
        return 1
    pathlib.Path(a.out).write_bytes(key)
    print("wrote " + a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())

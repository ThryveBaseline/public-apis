#!/usr/bin/env python3
"""GEN-03 reveal: decrypt the sealed answer key and verify it.

    python3 reveal.py --key-hex <64 hex characters> --out key.json

sealed/key.shake256.b64 is the answer key XOR shake_256(b"GEN-03/v1|" +
reveal key). Checks, in order: the reveal key's sha256, the ciphertext's
sha256, the length, and the decrypted key's sha256 against the commitment
in sealed/SEAL.json, which was committed before either arm ran. Same code as
CHIMERA-BLIND-01 reveal.py except this text and the domain string.
"""
import argparse
import base64
import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
DOMAIN = b"GEN-03/v1|"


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

"""Seal a file to one holder's public key, and open it again (ASM-01 packet route, ASM-01.md section 44).

The custodian seals a file to a key whose private half is made, and stays, with one holder (the gate
owner). Anyone who can read the channel can read the sealed text. Only whoever holds the private key
can open it. No passphrase travels.

Scheme, version 1:
  key        RSA-3072, e = 65537; fingerprint = sha256 of the public key's SubjectPublicKeyInfo DER
  per seal   a fresh 32-byte AES-256-GCM key, wrapped with RSA-OAEP (SHA-256, MGF1 SHA-256);
             a fresh 12-byte nonce
  header     compact JSON with sorted keys: format, key fingerprint, plaintext length and sha256;
             it is the GCM associated data, so changing any of it makes opening fail
  armour     base64 of header + newline + wrapped key + nonce + ciphertext, 76 characters a line,
             between BEGIN and END lines

Usage:
  python3 seal.py keygen PRIVATE.pem PUBLIC.pem      the holder; prints the fingerprint
  python3 seal.py fingerprint PUBLIC.pem
  python3 seal.py seal PUBLIC.pem INPUT SEALED.txt    the custodian
  python3 seal.py open PRIVATE.pem SEALED.txt OUTPUT  the holder
  python3 seal.py split SEALED.txt N                  parts of at most N base64 characters, each hashed
  python3 seal.py join SEALED.txt PART_FILE...        rebuild SEALED.txt from parts copied out of the channel
  python3 seal.py selftest [OUT.json]

Needs only the Python package cryptography.
"""
import base64, hashlib, json, os, sys, tempfile

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

FORMAT = "ASM01-SEALED-1"
BEGIN, END = "-----BEGIN ASM01 SEALED 1-----", "-----END ASM01 SEALED 1-----"
OAEP = padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
B64 = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def fingerprint(pub):
    return sha(pub.public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo))


def keygen(priv_path, pub_path):
    k = rsa.generate_private_key(public_exponent=65537, key_size=3072)
    fd = os.open(priv_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                serialization.NoEncryption()))
    with open(pub_path, "wb") as f:
        f.write(k.public_key().public_bytes(serialization.Encoding.PEM,
                                            serialization.PublicFormat.SubjectPublicKeyInfo))
    return fingerprint(k.public_key())


def load_pub(path):
    pub = serialization.load_pem_public_key(open(path, "rb").read())
    if not isinstance(pub, rsa.RSAPublicKey) or pub.key_size != 3072:
        raise ValueError("expected an RSA-3072 public key")
    return pub


def load_priv(path):
    return serialization.load_pem_private_key(open(path, "rb").read(), password=None)


def seal_bytes(pub, plain):
    head = json.dumps({"format": FORMAT, "key_sha256": fingerprint(pub), "plain_bytes": len(plain),
                       "plain_sha256": sha(plain)}, sort_keys=True, separators=(",", ":")).encode()
    k, nonce = AESGCM.generate_key(bit_length=256), os.urandom(12)
    body = head + b"\n" + pub.encrypt(k, OAEP) + nonce + AESGCM(k).encrypt(nonce, plain, head)
    b = base64.b64encode(body).decode()
    return "\n".join([BEGIN] + [b[i:i + 76] for i in range(0, len(b), 76)] + [END]) + "\n"


def armour_chars(text):
    lines = text.strip().splitlines()
    if not lines or lines[0].strip() != BEGIN or lines[-1].strip() != END:
        raise ValueError("not a sealed text (BEGIN/END lines missing)")
    s = "".join("".join(lines[1:-1]).split())
    if set(s) - B64:
        raise ValueError("unexpected characters inside the armour")
    return s


def open_bytes(priv, text):
    body = base64.b64decode(armour_chars(text), validate=True)
    nl = body.index(b"\n")
    head, rest = body[:nl], body[nl + 1:]
    h = json.loads(head)
    if h.get("format") != FORMAT:
        raise ValueError("unknown format")
    if h["key_sha256"] != fingerprint(priv.public_key()):
        raise ValueError("sealed to a different key")
    n = priv.key_size // 8
    k = priv.decrypt(rest[:n], OAEP)
    plain = AESGCM(k).decrypt(rest[n:n + 12], rest[n + 12:], head)
    if len(plain) != h["plain_bytes"] or sha(plain) != h["plain_sha256"]:
        raise ValueError("length or sha256 differs from the header")
    return plain, h


def split(text, n):
    s = armour_chars(text)
    parts = [s[i:i + n] for i in range(0, len(s), n)]
    return sha(s.encode()), [(i + 1, len(parts), sha(p.encode()), p) for i, p in enumerate(parts)]


def join(part_texts):
    s = "".join("".join(t.split()) for t in part_texts)
    if set(s) - B64:
        raise ValueError("unexpected characters in the parts")
    return sha(s.encode()), "\n".join([BEGIN] + [s[i:i + 76] for i in range(0, len(s), 76)] + [END]) + "\n"


def selftest():
    out = {}
    with tempfile.TemporaryDirectory() as d:
        p = lambda x: os.path.join(d, x)
        fp = keygen(p("a.pem"), p("a.pub"))
        keygen(p("b.pem"), p("b.pub"))
        pa, qa, qb = load_pub(p("a.pub")), load_priv(p("a.pem")), load_priv(p("b.pem"))
        out["private_key_mode_600"] = (os.stat(p("a.pem")).st_mode & 0o777) == 0o600
        out["fingerprint_matches_private_half"] = fp == fingerprint(qa.public_key())
        plain = os.urandom(100_003)
        text = seal_bytes(pa, plain)
        out["round_trip"] = open_bytes(qa, text)[0] == plain
        out["two_seals_differ"] = seal_bytes(pa, plain) != text

        def fails(f):
            try:
                f()
            except (InvalidTag, ValueError):
                return True
            return False

        body = bytearray(base64.b64decode(armour_chars(text)))
        rearm = lambda b: "\n".join([BEGIN, base64.b64encode(bytes(b)).decode(), END])
        tampered = bytearray(body); tampered[-1] ^= 1
        out["flipped_ciphertext_bit_refused"] = fails(lambda: open_bytes(qa, rearm(tampered)))
        nl = body.index(b"\n")
        h = json.loads(bytes(body[:nl])); h["plain_sha256"] = "0" * 64
        forged = json.dumps(h, sort_keys=True, separators=(",", ":")).encode() + bytes(body[nl:])
        out["altered_header_refused"] = fails(lambda: open_bytes(qa, rearm(forged)))
        out["other_key_refused"] = fails(lambda: open_bytes(qb, text))
        h2 = json.loads(bytes(body[:nl])); h2["key_sha256"] = fingerprint(qb.public_key())
        relabel = json.dumps(h2, sort_keys=True, separators=(",", ":")).encode() + bytes(body[nl:])
        out["other_key_with_relabelled_header_refused"] = fails(lambda: open_bytes(qb, rearm(relabel)))
        whole, parts = split(text, 3900)
        w2, rebuilt = join([x[3] for x in parts])
        out["split_join_round_trip"] = w2 == whole and open_bytes(qa, rebuilt)[0] == plain
        out["part_hashes_check"] = all(sha(x[3].encode()) == x[2] for x in parts)
        out["stray_character_refused"] = fails(lambda: join([parts[0][3] + "*"]))
        out["wrong_size_key_refused"] = fails(lambda: load_pub_bytes_2048())
    out["all_held"] = all(out.values())
    return out


def load_pub_bytes_2048():
    k = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    with tempfile.NamedTemporaryFile(suffix=".pub", delete=False) as f:
        f.write(k.public_key().public_bytes(serialization.Encoding.PEM,
                                            serialization.PublicFormat.SubjectPublicKeyInfo))
    try:
        return load_pub(f.name)
    finally:
        os.unlink(f.name)


def main(a):
    if a[:1] == ["keygen"]:
        print(keygen(a[1], a[2]))
    elif a[:1] == ["fingerprint"]:
        print(fingerprint(load_pub(a[1])))
    elif a[:1] == ["seal"]:
        plain = open(a[2], "rb").read()
        open(a[3], "w").write(seal_bytes(load_pub(a[1]), plain))
        print(json.dumps({"plain_sha256": sha(plain), "plain_bytes": len(plain),
                          "sealed_sha256": sha(open(a[3], "rb").read())}))
    elif a[:1] == ["open"]:
        plain, h = open_bytes(load_priv(a[1]), open(a[2]).read())
        open(a[3], "wb").write(plain)
        print(json.dumps(h, sort_keys=True))
    elif a[:1] == ["split"]:
        whole, parts = split(open(a[1]).read(), int(a[2]))
        print("whole sha256 of the base64 characters:", whole)
        for i, k, h, p in parts:
            print(f"part {i}/{k} sha256 {h}\n{p}")
    elif a[:1] == ["join"]:
        whole, text = join([open(x).read() for x in a[2:]])
        open(a[1], "w").write(text)
        print("whole sha256 of the base64 characters:", whole)
    elif a[:1] == ["selftest"]:
        r = selftest()
        s = json.dumps(r, indent=1, sort_keys=True)
        print(s)
        if len(a) > 1:
            open(a[1], "w").write(s + "\n")
        sys.exit(0 if r["all_held"] else 1)
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main(sys.argv[1:])

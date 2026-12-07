"""Reference verdict: verify(raw) is True exactly when the contract accepts raw.

Generic layering: byte rules (size, BOM, strict UTF-8) -> strict JSON parse
(strictjson.py) -> contract-specific semantic rules (model.validate).
Sibling modules are loaded by file path under private names, so importing
this file from anywhere cannot pick up an unrelated module called "model".
"""
import importlib.util
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    modname = "_probetool_" + name
    mod = sys.modules.get(modname)
    if mod is None:
        spec = importlib.util.spec_from_file_location(
            modname, os.path.join(_HERE, name + ".py"))
        mod = importlib.util.module_from_spec(spec)
        sys.modules[modname] = mod
        spec.loader.exec_module(mod)
    return mod


strictjson = _load("strictjson")
model = _load("model")


def verify(raw: bytes) -> bool:
    try:
        raw = bytes(raw)
        if len(raw) > model.MAX_BYTES:
            return False
        if model.FORBID_BOM and raw.startswith(b"\xef\xbb\xbf"):
            return False
        text = raw.decode("utf-8", "strict")
        doc = strictjson.loads(text)
        return model.validate(doc) is True
    except Exception:
        return False

#!/usr/bin/env python3
"""CHIMERA-BLIND-01 safety check: inspect the hidden variants before running them.

    python3 safety_check.py

Answers a protocol question from Codex (2026-12-06): Chris requires code to
be inspected before it executes, but reading the hidden variants would
reveal the planted faults. This script is the fault-blind way to satisfy
both. It decodes variants.pack IN MEMORY, statically parses every variant,
and prints AGGREGATE results only: whether every variant parses, whether
every import is on the allowlist, and how many forbidden constructs occur.
It never prints source, per-variant imports or anything else that
distinguishes one variant from another. Running it is the one sanctioned
exception to the "don't decode the pack" rule.

What "safe" means here: the variants can only compute. No file, network,
process or environment access, no dynamic code execution, no import outside
the allowlist, no reflective escape hatches. They receive bytes and return
a verdict. A static allowlist is evidence, not a proof of runtime behavior;
run the variants in your usual contained worker as well.
"""
import ast
import base64
import json
import pathlib
import sys
import zlib

HERE = pathlib.Path(__file__).resolve().parent
# A generic pure-computation allowlist. Deliberately broader than what the
# variants use, so the list itself says nothing about any one variant.
ALLOWED_IMPORTS = {"json", "re", "datetime", "decimal", "fractions", "math", "calendar",
                   "itertools", "functools", "collections", "string", "unicodedata",
                   "operator", "statistics", "numbers", "enum", "typing", "dataclasses",
                   "bisect", "heapq", "copy"}
FORBIDDEN_NAMES = {"open", "exec", "eval", "compile", "__import__", "input", "breakpoint",
                   "globals", "locals", "vars", "getattr", "setattr", "delattr",
                   "exit", "quit", "help", "memoryview"}


def main():
    pack = json.loads(zlib.decompress(base64.b64decode((HERE / "variants.pack").read_bytes())))
    n = len(pack)
    parsed = 0
    bad_imports = forbidden = dunder = 0
    has_verify = 0
    for src in pack.values():
        try:
            tree = ast.parse(src)
        except SyntaxError:
            continue
        parsed += 1
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                bad_imports += sum(a.name.split(".")[0] not in ALLOWED_IMPORTS for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                bad_imports += (node.module or "").split(".")[0] not in ALLOWED_IMPORTS
            elif isinstance(node, ast.Name) and node.id in FORBIDDEN_NAMES:
                forbidden += 1
            elif isinstance(node, ast.Attribute) and node.attr.startswith("__"):
                dunder += 1
        has_verify += any(isinstance(d, ast.FunctionDef) and d.name == "verify"
                          for d in tree.body)
    verdict = (parsed == n and has_verify == n and bad_imports == 0
               and forbidden == 0 and dunder == 0)
    report = {
        "variants": n,
        "parsed": parsed,
        "define_verify": has_verify,
        "allowed_imports": sorted(ALLOWED_IMPORTS),
        "imports_outside_allowlist": bad_imports,
        "forbidden_names_used": forbidden,
        "dunder_attribute_accesses": dunder,
        "verdict": "SAFE-BY-ALLOWLIST" if verdict else "REVIEW-REQUIRED",
    }
    print(json.dumps(report, indent=2))
    return 0 if verdict else 1


if __name__ == "__main__":
    sys.exit(main())

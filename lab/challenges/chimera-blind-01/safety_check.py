#!/usr/bin/env python3
"""CHIMERA-BLIND-01 safety check (amendment A2): inspect the hidden variants before running them.

    python3 safety_check.py                      # the challenge pack, expects 10 variants
    python3 safety_check.py OTHER.pack --expect N

Purpose (Codex, 2026-12-06): Chris requires code to be inspected before it
executes, but reading the hidden variants would reveal the planted faults.
This script decodes the pack IN MEMORY, statically parses every variant and
prints AGGREGATE results only. It never prints source, per-variant results
or anything else that tells one variant from another. Running it is the one
sanctioned exception to the "don't decode the pack" rule.

What it checks, per variant (A2 replaced A1's blacklist with an allowlist):
  - it parses and defines a top-level verify();
  - every import is on a generic pure-computation module allowlist;
  - every name READ is either bound in the variant itself (an import,
    def, class, argument, assignment, loop or comprehension target, or
    except-handler name) or on a short allowlist of pure builtins. So
    __builtins__, eval, exec, open, getattr, globals and the like are
    rejected because they are not on the list, not because they are on a
    list of bad names;
  - no dunder name (__builtins__, __import__, ...), no attribute starting
    with "_", and no attribute reaching a module-level escape route (sys,
    os, builtins, subprocess, importlib, environ, ...);
  - the pack holds exactly the expected number of variants (an empty pack
    is not "safe"; that was Codex's second counterexample to A1).

What it does NOT prove: a static check is evidence that the obvious
routes to file, network, process or dynamic-code access are absent. It is
not a proof that the code is pure. A1's docstring overclaimed ("the
variants can only compute"); Codex's counterexample
__builtins__["eval"]("True") got past A1's blacklist. Run the variants
under OS containment as well, and use the independent source-review route
in PROTOCOL.md rule 2 if a stronger guarantee is needed.
"""
import ast
import base64
import json
import pathlib
import sys
import zlib

HERE = pathlib.Path(__file__).resolve().parent
EXPECTED_VARIANTS = 10
# A generic pure-computation allowlist. Deliberately broader than what the
# variants use, so the list itself says nothing about any one variant.
ALLOWED_IMPORTS = {"json", "re", "datetime", "decimal", "fractions", "math", "calendar",
                   "itertools", "functools", "collections", "string", "unicodedata",
                   "operator", "statistics", "numbers", "enum", "typing", "dataclasses",
                   "bisect", "heapq", "copy"}
SAFE_BUILTINS = {"abs", "all", "any", "bool", "bytes", "chr", "dict", "divmod", "enumerate",
                 "filter", "float", "frozenset", "hash", "int", "isinstance", "issubclass",
                 "iter", "len", "list", "map", "max", "min", "next", "ord", "pow", "range",
                 "repr", "reversed", "round", "set", "slice", "sorted", "str", "sum", "tuple",
                 "type", "zip", "Exception", "ValueError", "TypeError", "KeyError",
                 "IndexError", "LookupError", "ArithmeticError", "OverflowError",
                 "ZeroDivisionError", "UnicodeDecodeError", "UnicodeError",
                 "RecursionError", "StopIteration", "NotImplemented", "Ellipsis"}
# (re.compile compiles a regex, not code, so "compile" is not listed here; the
# builtin compile() is blocked by the name allowlist instead)
ESCAPE_ATTRIBUTES = {"sys", "os", "builtins", "subprocess", "importlib", "modules",
                     "environ", "system", "popen", "spawn", "fork", "exec", "eval",
                     "open", "socket", "shutil", "pathlib", "ctypes",
                     "loader", "spec", "f_globals", "f_locals", "f_back", "gi_frame",
                     "cr_frame", "tb_frame", "getattr", "setattr"}


def _bound_names(tree):
    bound = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for a in node.names:
                bound.add((a.asname or a.name).split(".")[0])
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            bound.add(node.name)
        elif isinstance(node, ast.arg):
            bound.add(node.arg)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
            bound.add(node.id)
        elif isinstance(node, ast.ExceptHandler) and node.name:
            bound.add(node.name)
    return bound


def audit(src):
    """(problems by category) for one variant's source."""
    p = {"syntax": 0, "no_verify": 0, "import": 0, "unbound_name": 0,
         "underscore": 0, "escape_attribute": 0}
    try:
        tree = ast.parse(src)
    except SyntaxError:
        p["syntax"] = 1
        return p
    if not any(isinstance(d, ast.FunctionDef) and d.name == "verify" for d in tree.body):
        p["no_verify"] = 1
    bound = _bound_names(tree)
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            p["import"] += sum(a.name.split(".")[0] not in ALLOWED_IMPORTS for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            p["import"] += (node.level != 0
                            or (node.module or "").split(".")[0] not in ALLOWED_IMPORTS)
        elif isinstance(node, ast.Name):
            # dunder names (__builtins__, __import__, ...) are never allowed;
            # single-underscore private helpers must still be bound locally
            if node.id.startswith("__"):
                p["underscore"] += 1
            elif isinstance(node.ctx, ast.Load) and node.id not in bound \
                    and node.id not in SAFE_BUILTINS:
                p["unbound_name"] += 1
        elif isinstance(node, ast.Attribute):
            if node.attr.startswith("_"):
                p["underscore"] += 1
            elif node.attr in ESCAPE_ATTRIBUTES:
                p["escape_attribute"] += 1
    return p


def main(argv):
    path, expect = HERE / "variants.pack", EXPECTED_VARIANTS
    args = list(argv[1:])
    if "--expect" in args:
        i = args.index("--expect")
        expect = int(args[i + 1])
        del args[i:i + 2]
    if args:
        path = pathlib.Path(args[0])
    pack = json.loads(zlib.decompress(base64.b64decode(pathlib.Path(path).read_bytes())))
    totals = {"syntax": 0, "no_verify": 0, "import": 0, "unbound_name": 0,
              "underscore": 0, "escape_attribute": 0}
    for src in pack.values():
        for k, v in audit(src).items():
            totals[k] += v
    count_ok = len(pack) == expect and len(pack) > 0
    verdict = count_ok and all(v == 0 for v in totals.values())
    report = {
        "variants": len(pack), "expected": expect, "count_ok": count_ok,
        "syntax_errors": totals["syntax"], "missing_verify": totals["no_verify"],
        "imports_outside_allowlist": totals["import"],
        "names_neither_bound_nor_safe_builtin": totals["unbound_name"],
        "underscore_names_or_attributes": totals["underscore"],
        "escape_route_attributes": totals["escape_attribute"],
        "verdict": "SAFE-BY-STATIC-ALLOWLIST" if verdict else "REVIEW-REQUIRED",
        "note": "static evidence, not a proof of purity; run under OS containment too",
    }
    print(json.dumps(report, indent=2))
    return 0 if verdict else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

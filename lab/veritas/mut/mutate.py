#!/usr/bin/env python3
"""MUT-01 mutation analysis of the VER-01 scorer. Standard library only (no installs).

    python3 -I lab/veritas/mut/mutate.py list  <target.py>             # count mutants, TCE-deduplicated
    python3 -I lab/veritas/mut/mutate.py run   <target.py> <out.jsonl> --workers 4 --budget 3000 --hours 3

Operators (classic selective set, after Offutt et al. 1996). Each is applied at one site per mutant:
  AOR  arithmetic operator replacement   + - * // % **
  ROR  relational operator replacement   < <= > >= == != in / not in, is / is not
  LCR  logical connector replacement     and <-> or
  NEG  condition negation                if / while / ternary test -> not (test)
  UOD  removal of `not`                  not x -> x
  CRP  constant replacement              int n -> n+1 (0 -> 1, 1 -> 0); True <-> False; str -> "" or "x"
  RVR  return value replacement          return e -> return None
Docstrings, f-string parts and the `if __name__ == "__main__"` block are not mutated.

Trivial Compiler Equivalence (Papadakis et al., ICSE 2015): a mutant whose bytecode equals the original's
is recorded as TCE-equivalent and not run; mutants with identical bytecode are run once.

A mutant is KILLED when the test suite exits non-zero, TIMEOUT (also killed, reported apart) when it
exceeds the per-mutant limit, SURVIVED when the suite passes. The suite is lab/veritas/test_ver01.py,
run with -I -B in a private copy of lab/ per worker; caches are removed between mutants.
"""
import ast
import hashlib
import json
import marshal
import os
import pathlib
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time

HERE = pathlib.Path(__file__).resolve().parent
LAB = HERE.parent.parent
sys.path.insert(0, str(LAB / "standards"))
from integrity import Budget  # noqa: E402

AOR = {ast.Add: [ast.Sub], ast.Sub: [ast.Add], ast.Mult: [ast.Add], ast.FloorDiv: [ast.Mult],
       ast.Mod: [ast.FloorDiv], ast.Pow: [ast.Mult], ast.Div: [ast.Mult]}
ROR = {ast.Lt: [ast.LtE, ast.Gt], ast.LtE: [ast.Lt, ast.GtE], ast.Gt: [ast.GtE, ast.Lt], ast.GtE: [ast.Gt, ast.LtE],
       ast.Eq: [ast.NotEq], ast.NotEq: [ast.Eq], ast.In: [ast.NotIn], ast.NotIn: [ast.In],
       ast.Is: [ast.IsNot], ast.IsNot: [ast.Is]}
TIMEOUT_S = 120


def _excluded(tree):
    """ids of nodes never mutated: docstrings, f-string internals, the __main__ block."""
    ex = set()
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) and body:
            first = body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                ex.update(id(n) for n in ast.walk(first))
        if isinstance(node, ast.JoinedStr):
            ex.update(id(n) for n in ast.walk(node))
        if (isinstance(node, ast.If) and isinstance(node.test, ast.Compare) and isinstance(node.test.left, ast.Name)
                and node.test.left.id == "__name__"):
            ex.update(id(n) for n in ast.walk(node))
    return ex


def sites(tree):
    """[(node_index, variant)] in ast.walk order; variant is (operator, detail)."""
    ex, out = _excluded(tree), []
    for i, node in enumerate(ast.walk(tree)):
        if id(node) in ex:
            continue
        if isinstance(node, ast.BinOp):
            out += [(i, ("AOR", r.__name__)) for r in AOR.get(type(node.op), [])]
        elif isinstance(node, ast.Compare):
            for j, op in enumerate(node.ops):
                out += [(i, ("ROR", "%d:%s" % (j, r.__name__))) for r in ROR.get(type(op), [])]
        elif isinstance(node, ast.BoolOp):
            out.append((i, ("LCR", "Or" if isinstance(node.op, ast.And) else "And")))
        elif isinstance(node, (ast.If, ast.While, ast.IfExp)):
            out.append((i, ("NEG", "test")))
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            out.append((i, ("UOD", "not")))
        elif isinstance(node, ast.Constant):
            v = node.value
            if isinstance(v, bool):
                out.append((i, ("CRP", "bool")))
            elif isinstance(v, int):
                out.append((i, ("CRP", "int")))
            elif isinstance(v, str):
                out.append((i, ("CRP", "str")))
        elif isinstance(node, ast.Return) and node.value is not None and not (
                isinstance(node.value, ast.Constant) and node.value.value is None):
            out.append((i, ("RVR", "None")))
    return out


def _parents(tree):
    par = {}
    for p in ast.walk(tree):
        for c in ast.iter_child_nodes(p):
            par[id(c)] = p
    return par


def _replace(parent, old, new):
    for field, value in ast.iter_fields(parent):
        if value is old:
            setattr(parent, field, new)
            return
        if isinstance(value, list):
            for k, item in enumerate(value):
                if item is old:
                    value[k] = new
                    return
    raise RuntimeError("child not found")


def apply(tree, node_index, variant):
    """Mutate a fresh tree in place; returns (before, after) snippets of the site."""
    nodes = list(ast.walk(tree))
    node = nodes[node_index]
    before = ast.unparse(node)
    op, detail = variant
    if op == "AOR":
        node.op = getattr(ast, detail)()
    elif op == "ROR":
        j, name = detail.split(":")
        node.ops[int(j)] = getattr(ast, name)()
    elif op == "LCR":
        node.op = getattr(ast, detail)()
    elif op == "NEG":
        node.test = ast.UnaryOp(op=ast.Not(), operand=node.test)
    elif op == "UOD":
        _replace(_parents(tree)[id(node)], node, node.operand)
        node = node.operand
    elif op == "CRP":
        v = node.value
        if detail == "bool":
            node.value = not v
        elif detail == "int":
            node.value = {0: 1, 1: 0}.get(v, v + 1)
        else:
            node.value = "" if v else "x"
    elif op == "RVR":
        node.value = ast.Constant(value=None)
    ast.fix_missing_locations(tree)
    return before, ast.unparse(node)


def _bytecode(src, name):
    return hashlib.sha256(marshal.dumps(compile(src, name, "exec"))).hexdigest()


def mutants(target):
    """All mutants of target, with TCE status. Yields dicts (id, op, line, before, after, src, tce)."""
    text = pathlib.Path(target).read_text()
    base_tree = ast.parse(text)
    name = pathlib.Path(target).name
    original = _bytecode(ast.unparse(base_tree), name)
    seen = {}
    for k, (idx, variant) in enumerate(sites(base_tree)):
        tree = ast.parse(text)
        before, after = apply(tree, idx, variant)
        node = list(ast.walk(ast.parse(text)))[idx]
        src = ast.unparse(tree)
        try:
            bc = _bytecode(src, name)
        except SyntaxError:
            bc = None
        tce = ("equivalent" if bc == original else "duplicate_of:%s" % seen[bc] if bc in seen else None)
        mid = "%s-%04d" % (pathlib.Path(target).stem, k)
        if bc is not None and bc not in seen and tce is None:
            seen[bc] = mid
        yield {"id": mid, "target": name, "op": variant[0], "detail": variant[1],
               "line": getattr(node, "lineno", None), "before": before[:160], "after": after[:160],
               "src": src, "tce": tce, "compiles": bc is not None}


def _prepare_worker(root):
    dst = root / "lab"
    for sub in ("veritas", "standards"):
        shutil.copytree(LAB / sub, dst / sub, ignore=shutil.ignore_patterns("__pycache__", "mut"))
    return dst


def _purge_caches(lab):
    for p in lab.rglob("__pycache__"):
        shutil.rmtree(p, ignore_errors=True)


def run_suite(lab, timeout=TIMEOUT_S):
    t0 = time.monotonic()
    p = subprocess.Popen([sys.executable, "-I", "-B", str(lab / "veritas" / "test_ver01.py")], cwd=str(lab.parent),
                         stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, start_new_session=True)
    try:
        _, err = p.communicate(timeout=timeout)
        rc = p.returncode
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        p.communicate()
        return "TIMEOUT", time.monotonic() - t0, ""
    tail = err.decode(errors="replace").strip().splitlines()[-1:] if err else []
    return ("SURVIVED" if rc == 0 else "KILLED"), time.monotonic() - t0, (tail[0][:200] if tail else "")


def run(target, out_path, workers, budget_n, hours):
    target = pathlib.Path(target).resolve()
    rel = target.relative_to(LAB)
    allm = list(mutants(target))
    budget = Budget("mutant suite executions", budget_n)
    deadline = time.monotonic() + hours * 3600
    out = open(out_path, "w")
    lock = threading.Lock()
    queue = [m for m in allm if m["tce"] is None and m["compiles"]]
    queued = {m["id"] for m in queue}
    for m in allm:                                          # recorded, never run
        if m["id"] not in queued:
            state = "TCE_EQUIVALENT" if m["tce"] == "equivalent" else "TCE_DUPLICATE" if m["tce"] else "NOT_COMPILABLE"
            out.write(json.dumps({k: v for k, v in m.items() if k != "src"} | {"status": state}) + "\n")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="mut-", dir=os.environ.get("MUT_TMP")))
    labs = [_prepare_worker(tmp / ("w%d" % w)) for w in range(workers)]
    for lab in labs:                                        # the unmutated suite must pass in every copy
        st, _, tail = run_suite(lab)
        if st != "SURVIVED":
            raise SystemExit("baseline suite fails in a worker copy: %s %s" % (st, tail))
    pristine = (LAB / rel).read_text()
    counter = {"n": 0, "incomplete": 0}

    def worker(lab):
        while True:
            with lock:
                if not queue:
                    return
                m = queue.pop(0)
                counter["n"] += 1
                n = counter["n"]
            if time.monotonic() > deadline:
                state, secs, tail = "INCOMPLETE", 0.0, "wall ceiling reached"
            else:
                res = budget.reserve(1)
                if res is None:
                    state, secs, tail = "INCOMPLETE", 0.0, "execution ceiling reached"
                else:
                    f = lab / rel
                    f.write_text(m["src"])
                    os.utime(f, (1_700_000_000 + n, 1_700_000_000 + n))   # a unique mtime per mutant
                    _purge_caches(lab)
                    res.consume(1)
                    state, secs, tail = run_suite(lab)
                    res.close()
                    f.write_text(pristine)
                    _purge_caches(lab)
            rec = {k: v for k, v in m.items() if k != "src"} | {"status": state, "seconds": round(secs, 2),
                                                                  "stderr_tail": tail}
            with lock:
                out.write(json.dumps(rec) + "\n")
                out.flush()

    threads = [threading.Thread(target=worker, args=(lab,)) for lab in labs]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    out.close()
    shutil.rmtree(tmp, ignore_errors=True)
    print(json.dumps({"target": str(rel), "mutants": len(allm), "run": budget.consumed,
                      "budget": budget.receipt()}, indent=1))


def main(argv):
    if argv[:1] == ["list"] and len(argv) == 2:
        ms = list(mutants(argv[1]))
        by = {}
        for m in ms:
            by[m["op"]] = by.get(m["op"], 0) + 1
        print(json.dumps({"mutants": len(ms), "tce_equivalent": sum(m["tce"] == "equivalent" for m in ms),
                          "tce_duplicate": sum(bool(m["tce"]) and m["tce"] != "equivalent" for m in ms),
                          "not_compilable": sum(not m["compiles"] for m in ms), "by_operator": by}, indent=1))
    elif argv[:1] == ["run"] and len(argv) >= 3:
        opts = {"--workers": "4", "--budget": "3000", "--hours": "3"}
        for k in opts:
            if k in argv:
                opts[k] = argv[argv.index(k) + 1]
        run(argv[1], argv[2], int(opts["--workers"]), int(opts["--budget"]), float(opts["--hours"]))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])

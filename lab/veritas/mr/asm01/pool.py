"""Pool tools for ASM-01 (design sections 4.4, 4.5 and 27). Tooling. DRAFT, not frozen.

    pool.py make  <spec.py> <out_dir> [pairs=all|<number>] [seed=20261213]
    pool.py check <out_dir> <spec.py>

A spec is a Python file that gives NAME, SOURCE (path of the reference program), FUNC (the name of
its function), domain() -> list of argument tuples, and truth() -> the required output for each,
in the same order.

What it does, in order:
  1. puts the reference in a normal form (the parser's own unparsing, tidied), so that a unit
     differs from the reference by its change alone and layout carries no tell. Comments are
     lost. A change is written the way a person would have written the mistake: a removed
     condition leaves no "if True", a removed statement no "pass", a shifted index no "0 + 1";
  2. K1: applies a fixed catalogue of single changes to the syntax tree (section 4.4);
  3. traces the reference once to learn which inputs reach which line. A change can alter the
     output only of an input whose reference run reaches the changed line, so a unit is run on
     those inputs and takes the table's output for the rest;
  4. K2: every pair of single changes at different places in one function (or a sample of them
     drawn by seed). A pair is first run on a sample of inputs drawn by seed; if it differs on
     many of them it is wide and is dropped there;
  5. keeps a pair only if it is harmless or hard, and only if its witnesses are not exactly the
     witnesses of its two changes taken singly ("interacting"; section 27);
  6. de-duplicates: harmful units with the same output on every input are one behaviour, and the
     one kept is the one with the fewest changes, then the shortest text, then by seed. Harmless units all have the
     reference's behaviour, so they are kept if their texts differ;
  7. runs each kept unit again from its text on every input, with no shortcut, in reverse order
     and under another hash seed, and leaves out any unit whose outputs changed. A sample of the
     units not kept is also run whole, and any disagreement with the shortcut stops the build;
  8. assigns strata by radius alone: E harmless; W at least 1 in 100; M from 1 in 10,000 up to
     1 in 100; N under 1 in 10,000.

A unit runs in a worker with a time limit and a memory limit. An exception or a value that is not
a string is an output like any other, and differs from the table. A unit that cannot be loaded, runs
out of time or kills its worker is counted and left out; the parent knows which unit each worker
holds, and stops a worker that outlives the limit.

Nothing here knows about any reader or instrument. The catalogue is a choice and shapes the pool.
"""
import ast
import copy
import hashlib
import importlib.util
import json
import math
import multiprocessing
import multiprocessing.connection
import os
import resource
import signal
import sys
import time
from collections import deque

CMP = [ast.Lt, ast.LtE, ast.Gt, ast.GtE, ast.Eq, ast.NotEq]
STRICT = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt}
ARI = [ast.Add, ast.Sub, ast.Mult, ast.FloorDiv, ast.Mod]
SYM = {ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">=", ast.Eq: "==", ast.NotEq: "!=", ast.Add: "+", ast.Sub: "-",
       ast.Mult: "*", ast.FloorDiv: "//", ast.Mod: "%", ast.In: "in", ast.NotIn: "not in", ast.Is: "is", ast.IsNot: "is not",
       ast.And: "and", ast.Or: "or"}
MEMORY = 1 << 30
SCREEN_INPUTS, SCREEN_AT = 1000, 40
WORKERS = 4


def stratum(differing, n):
    """From whole numbers, so that no boundary depends on rounding."""
    if differing == 0:
        return "E"
    if differing * 100 >= n:
        return "W"
    return "M" if differing * 10000 >= n else "N"


class OutOfTime(BaseException):
    """Not an Exception, so that an ordinary handler inside a unit does not swallow it."""


# ------------------------------------------------------------------ the catalogue
def nodes_of(tree):
    """Every node in a fixed order, with the top-level function it lies in (None outside one) and its parent."""
    out = []

    def go(node, func, parent, field):
        out.append((node, func, parent, field))
        inner = node.name if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and func is None else func
        for name, value in ast.iter_fields(node):
            if isinstance(value, list):
                for item in value:
                    if isinstance(item, ast.AST):
                        go(item, inner, node, name)
            elif isinstance(value, ast.AST):
                go(value, inner, node, name)

    go(tree, None, None, None)
    return out


def is_docstring(node, parent, field):
    return (isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str)
            and field == "body" and parent is not None and getattr(parent, "body", [None])[0] is node)


def local_names(tree, func):
    """Parameters and assigned names of one top-level function, in a fixed order."""
    names = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == func:
            for a in node.args.posonlyargs + node.args.args + node.args.kwonlyargs:
                names.append(a.arg)
            for sub in ast.walk(node):
                if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Store):
                    names.append(sub.id)
    seen = []
    for n in names:
        if n not in seen:
            seen.append(n)
    return seen


def catalogue(tree):
    """Every single change: (operator, index of the node, variant, a short description)."""
    out = []
    listed = nodes_of(tree)
    for i, (node, func, parent, field) in enumerate(listed):
        if isinstance(node, ast.Compare):
            for k, op in enumerate(node.ops):
                if type(op) in CMP:
                    for new in CMP:
                        if new is not type(op):
                            kind = "boundary" if STRICT.get(type(op)) is new else "comparison"
                            out.append((kind, i, (k, new.__name__), f"{SYM[type(op)]} to {SYM[new]}"))
                elif type(op) in (ast.In, ast.NotIn, ast.Is, ast.IsNot):
                    new = {ast.In: ast.NotIn, ast.NotIn: ast.In, ast.Is: ast.IsNot, ast.IsNot: ast.Is}[type(op)]
                    out.append(("comparison", i, (k, new.__name__), f"{SYM[type(op)]} to {SYM[new]}"))
        if isinstance(node, (ast.BinOp, ast.AugAssign)) and type(node.op) in ARI:
            for new in ARI:
                if new is not type(node.op):
                    out.append(("arithmetic", i, new.__name__, f"{SYM[type(node.op)]} to {SYM[new]}"))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            out.append(("arithmetic", i, "drop", "minus sign removed"))
        if isinstance(node, ast.Constant) and type(node.value) is int:
            for d in (1, -1):
                out.append(("constant", i, d, f"{node.value} to {node.value + d}"))
        if isinstance(node, (ast.If, ast.While, ast.IfExp)):
            out.append(("condition", i, "negate", "condition negated"))
            if not isinstance(node, ast.While):
                out.append(("condition", i, "kept", "condition removed, its branch always taken"))
            out.append(("condition", i, "gone", "condition removed, its branch never taken"))
        if isinstance(node, ast.BoolOp):
            out.append(("condition", i, "swap", f"{SYM[type(node.op)]} to {'or' if isinstance(node.op, ast.And) else 'and'}"))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            out.append(("condition", i, "drop", "not removed"))
        if (isinstance(node, (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.Expr, ast.Return, ast.Break, ast.Continue, ast.Raise))
                and func is not None and not is_docstring(node, parent, field)):
            out.append(("statement", i, "delete", f"{type(node).__name__.lower()} deleted"))
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and func is not None:
            names = local_names(tree, func)
            if node.id in names:
                for other in names:
                    if other != node.id:
                        out.append(("names", i, other, f"{node.id} to {other}"))
        if isinstance(node, ast.Call) and len(node.args) >= 2 and not node.keywords:
            for k in range(len(node.args) - 1):
                out.append(("names", i, ("args", k), f"arguments {k + 1} and {k + 2} exchanged"))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ("min", "max"):
            out.append(("minmax", i, "swap", f"{node.func.id} to {'max' if node.func.id == 'min' else 'min'}"))
        if isinstance(node, ast.Subscript) and isinstance(node.ctx, ast.Load):
            if isinstance(node.slice, ast.Slice):
                for part in ("lower", "upper"):
                    if getattr(node.slice, part) is not None:
                        for d in (1, -1):
                            out.append(("index", i, (part, d), f"slice {part} by {d:+d}"))
            else:
                for d in (1, -1):
                    out.append(("index", i, ("index", d), f"index by {d:+d}"))
    return out, listed


def plus(expr, c):
    if c == 0:
        return expr
    return ast.BinOp(left=expr, op=ast.Add() if c > 0 else ast.Sub(), right=ast.Constant(value=abs(c)))


def shifted(expr, d):
    """expr + d, folded into a constant that is already there, so that no "0 + 1" is left as a tell."""
    is_int = lambda e: isinstance(e, ast.Constant) and type(e.value) is int
    if is_int(expr):
        return ast.Constant(value=expr.value + d)
    if isinstance(expr, ast.UnaryOp) and isinstance(expr.op, ast.USub) and is_int(expr.operand):
        return ast.Constant(value=d - expr.operand.value)
    if isinstance(expr, ast.BinOp) and isinstance(expr.op, (ast.Add, ast.Sub)) and is_int(expr.right):
        return plus(expr.left, (expr.right.value if isinstance(expr.op, ast.Add) else -expr.right.value) + d)
    return plus(expr, d)


def splice(parent, field, old, new):
    """Replaces one statement by a list of statements, in place, so that the list stays the one other nodes know."""
    body = getattr(parent, field)
    k = [j for j, x in enumerate(body) if x is old][0]
    body[k:k + 1] = new


class Tidy(ast.NodeTransformer):
    """Removes what only a mechanical change leaves behind: x + 0, x * 1, not not x in a test, x = x, a pass beside
    other statements, an if with nothing in it. The unit is whatever text results, and its truth is measured on that text."""

    def visit_BinOp(self, node):
        self.generic_visit(node)
        zero = lambda e: isinstance(e, ast.Constant) and type(e.value) is int and e.value == 0
        one = lambda e: isinstance(e, ast.Constant) and type(e.value) is int and e.value == 1
        if isinstance(node.op, (ast.Add, ast.Sub)) and zero(node.right):
            return node.left
        if isinstance(node.op, ast.Add) and zero(node.left):
            return node.right
        if isinstance(node.op, ast.Mult) and one(node.right):
            return node.left
        if isinstance(node.op, ast.Mult) and one(node.left):
            return node.right
        return node

    def generic_visit(self, node):
        super().generic_visit(node)
        if isinstance(node, (ast.If, ast.While, ast.IfExp)):
            t = node.test
            if isinstance(t, ast.UnaryOp) and isinstance(t.op, ast.Not) and isinstance(t.operand, ast.UnaryOp) and isinstance(t.operand.op, ast.Not):
                node.test = t.operand.operand
        for field in ("body", "orelse", "finalbody"):
            block = getattr(node, field, None)
            if isinstance(block, list) and block and isinstance(block[0], ast.stmt):
                same = lambda x: (isinstance(x, ast.Assign) and len(x.targets) == 1 and isinstance(x.targets[0], ast.Name)
                                  and isinstance(x.value, ast.Name) and x.targets[0].id == x.value.id)
                block[:] = [ast.Pass() if same(x) else x for x in block]
                block[:] = [x for x in block if not (isinstance(x, ast.If) and not x.orelse and all(isinstance(y, ast.Pass) for y in x.body))]
                if any(not isinstance(x, ast.Pass) for x in block):
                    block[:] = [x for x in block if not isinstance(x, ast.Pass)]
                elif field == "body":
                    block[:] = [ast.Pass()]
                else:
                    block[:] = []
        return node


def text_of(tree):
    return ast.unparse(ast.fix_missing_locations(Tidy().visit(tree))) + "\n"


def replace_in_parent(parent, field, old, new):
    value = getattr(parent, field)
    if isinstance(value, list):
        value[[k for k, x in enumerate(value) if x is old][0]] = new
    else:
        setattr(parent, field, new)


def apply(tree, changes):
    """The text of a copy of the tree with the given changes made. Nodes are found before anything is altered, and
    the change at the later node is made first, so that a change inside a branch is carried along when the branch moves."""
    t = copy.deepcopy(tree)
    listed = nodes_of(t)
    for op, i, variant, _ in sorted(changes, key=lambda c: -c[1]):
        node, func, parent, field = listed[i]
        if op in ("boundary", "comparison"):
            node.ops[variant[0]] = getattr(ast, variant[1])()
        elif op == "arithmetic":
            if variant == "drop":
                replace_in_parent(parent, field, node, node.operand)
            else:
                node.op = getattr(ast, variant)()
        elif op == "constant":
            node.value = node.value + variant
        elif op == "condition":
            if variant == "negate":
                node.test = ast.UnaryOp(op=ast.Not(), operand=node.test)
            elif variant in ("kept", "gone"):
                if isinstance(node, ast.IfExp):
                    replace_in_parent(parent, field, node, node.body if variant == "kept" else node.orelse)
                else:
                    splice(parent, field, node, list(node.body if variant == "kept" else node.orelse) or [ast.Pass()])
            elif variant == "swap":
                node.op = ast.Or() if isinstance(node.op, ast.And) else ast.And()
            else:
                replace_in_parent(parent, field, node, node.operand)
        elif op == "statement":
            splice(parent, field, node, [ast.Pass()])
        elif op == "names":
            if isinstance(variant, tuple):
                k = variant[1]
                node.args[k], node.args[k + 1] = node.args[k + 1], node.args[k]
            else:
                node.id = variant
        elif op == "minmax":
            node.func.id = "max" if node.func.id == "min" else "min"
        elif op == "index":
            part, d = variant
            if part == "index":
                node.slice = shifted(node.slice, d)
            else:
                setattr(node.slice, part, shifted(getattr(node.slice, part), d))
    return text_of(t)


def pick(seed, key):
    return hashlib.sha256(f"{seed}|{key}".encode()).hexdigest()


def normal_form(source):
    normal = text_of(ast.parse(source))
    assert text_of(ast.parse(normal)) == normal, "the normal form is not stable"
    return normal


def build(text):
    try:
        compile(text, "<unit>", "exec")
        return True
    except Exception:
        return False


# ------------------------------------------------------------------ which inputs reach a line
def reach_of(normal, func, domain):
    """For every line of the reference, the inputs whose run executes it; None for a line executed when the module
    is loaded, which counts as reached by every input. A change on a line can alter the output only of an input
    whose reference run reaches that line: until then the two runs are the same run."""
    code = compile(normal, "<reference>", "exec")
    box = [set()]

    def tracer(frame, event, arg):
        if frame.f_code.co_filename != "<reference>":
            return None
        if event in ("line", "call"):
            box[0].add(frame.f_lineno)
        return tracer

    space = {"__name__": "reference"}
    sys.settrace(tracer)
    try:
        exec(code, space)
    finally:
        sys.settrace(None)
    at_load, f, lines = box[0], space[func], {}
    for j, x in enumerate(domain):
        box[0] = set()
        sys.settrace(tracer)
        try:
            f(*x)
        finally:
            sys.settrace(None)
        for ln in box[0]:
            lines.setdefault(ln, []).append(j)
    nbytes = (len(domain) + 7) // 8
    out = {}
    for ln in range(1, normal.count("\n") + 2):
        if ln in at_load:                          # run when the module loads, perhaps to build something every input uses
            out[ln] = None
        else:
            m = bytearray(nbytes)
            for j in lines.get(ln, ()):
                m[j >> 3] |= 1 << (j & 7)
            out[ln] = bytes(m)
    return out


def indices(mask, n):
    return list(range(n)) if mask is None else [j for j in range(n) if mask[j >> 3] >> (j & 7) & 1]


def union(masks):
    if any(m is None for m in masks):
        return None
    out = bytearray(masks[0])
    for m in masks[1:]:
        for k, b in enumerate(m):
            out[k] |= b
    return bytes(out)


# ------------------------------------------------------------------ running a unit
def _alarm(signum, frame):
    raise OutOfTime()


def load_spec(path):
    s = importlib.util.spec_from_file_location("spec_" + hashlib.sha1(path.encode()).hexdigest()[:8], path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def behaviour_hash(out):
    h = hashlib.sha256()
    for o in out:
        b = o.encode("utf-8", "surrogatepass")
        h.update(str(len(b)).encode() + b":" + b)
    return h.hexdigest()


def call_all(f, domain, out, order):
    for j in order:
        try:
            y = f(*domain[j])
            out[j] = y if type(y) is str else "!value:" + type(y).__name__
        except OutOfTime:
            raise
        except BaseException as e:
            out[j] = "!" + type(e).__name__


def run_unit(W, job):
    """One unit. job = (id, what, mode). "what" is the unit's text, or a list of catalogue indices from which the
    worker writes the text. Modes: "reached" runs the inputs that reach a changed line and takes the table's
    output for the rest; "screen" does the same after a look at a sample of inputs, and stops if the unit is wide
    there; "whole" runs every input in order and "back" every input in reverse, with no shortcut."""
    uid, what, mode = job
    domain, truth = W["domain"], W["truth"]
    n = len(domain)
    try:
        try:
            signal.setitimer(signal.ITIMER_REAL, W["limit"])
            if isinstance(what, str):
                text, lines = what, None
            else:
                changes = [W["cat"][i] for i in what]
                text = apply(W["tree"], changes)
                lines = sorted({W["listed"][c[1]][0].lineno for c in changes})
                if not build(text):
                    return dict(id=uid, status="cannot be built")
            sha = hashlib.sha256(text.encode()).hexdigest()[:16]
            space = {"__name__": "unit"}
            try:
                exec(compile(text, "<unit>", "exec"), space)
                f = space[W["func"]]
            except OutOfTime:
                raise
            except BaseException:
                return dict(id=uid, status="stillborn", text=sha)
            if mode in ("whole", "back"):
                out = [None] * n
                call_all(f, domain, out, range(n - 1, -1, -1) if mode == "back" else range(n))
            else:
                assert lines is not None, "a shortcut needs to know which lines changed"
                out = list(truth)
                masks = [W["reach"][ln] for ln in lines]
                if mode == "screen":
                    if any(m is None for m in masks):
                        idx = W["sample"]
                    else:
                        idx = sorted(set().union(*(W["sample_on"][ln] for ln in lines)))
                    call_all(f, domain, out, idx)
                    if sum(1 for j in idx if out[j] != truth[j]) >= SCREEN_AT:
                        return dict(id=uid, status="wide on the sample", text=sha)
                call_all(f, domain, out, indices(union(masks), n))
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
    except OutOfTime:
        return dict(id=uid, status="out of time")
    diff = [j for j in range(n) if out[j] != truth[j]]
    r = dict(id=uid, status="ran", text=sha, differing=len(diff), first=diff[:3], behaviour=behaviour_hash(out),
             errors=sum(1 for j in diff if out[j].startswith("!")))
    if len(diff) * 100 < n:
        r["witnesses"] = diff
    return r


def worker(conn, spec_path, limit, shared):
    resource.setrlimit(resource.RLIMIT_AS, (MEMORY, MEMORY))
    spec = load_spec(spec_path)
    W = dict(func=spec.FUNC, domain=spec.domain(), truth=spec.truth(), limit=limit)
    if shared:
        import pickle
        d = pickle.load(open(shared, "rb"))
        W["tree"] = ast.parse(d["normal"])
        W["cat"], W["listed"] = catalogue(W["tree"])
        assert len(W["cat"]) == d["changes"], "the worker's catalogue is not the parent's"
        W["reach"], W["sample"] = d["reach"], d["sample"]
        W["sample_on"] = {ln: ([j for j in d["sample"] if m[j >> 3] >> (j & 7) & 1] if m is not None else None) for ln, m in d["reach"].items()}
    signal.signal(signal.SIGALRM, _alarm)
    conn.send("ready")
    while True:
        job = conn.recv()
        if job is None:
            return
        conn.send(run_unit(W, job))


def evaluate(spec_path, jobs, limit, hashseed, shared=None, grace=10.0, workers=WORKERS, note=""):
    """Runs the jobs on fresh worker processes started under the given hash seed. The parent hands out one
    unit at a time, so it knows which unit a dead or overdue worker held."""
    ctx = multiprocessing.get_context("spawn")
    before = os.environ.get("PYTHONHASHSEED")
    os.environ["PYTHONHASHSEED"] = str(hashseed)

    def start():
        a, b = ctx.Pipe()
        p = ctx.Process(target=worker, args=(b, spec_path, limit, shared), daemon=True)
        p.start()
        b.close()
        try:
            ok = a.poll(300) and a.recv() == "ready"
        except (EOFError, OSError):
            ok = False
        if not ok:                                 # a worker that cannot start must stop the run, not mark units as crashed
            p.kill()
            raise RuntimeError("a worker could not start; no unit was judged by it")
        return dict(proc=p, conn=a, job=None, since=None)

    res, todo, total, told = {}, deque(jobs), len(jobs), time.monotonic()
    slots = [start() for _ in range(min(workers, max(1, total)))]
    try:
        while todo or any(s["job"] is not None for s in slots):
            for s in slots:
                if s["job"] is None and todo:
                    s["job"], s["since"] = todo.popleft(), time.monotonic()
                    s["conn"].send(s["job"])
            ready = multiprocessing.connection.wait([s["conn"] for s in slots if s["job"] is not None], timeout=0.5)
            now = time.monotonic()
            for i, s in enumerate(slots):
                if s["job"] is None:
                    continue
                r = None
                if s["conn"] in ready:
                    try:
                        r = s["conn"].recv()
                        s["job"] = None
                    except (EOFError, OSError):
                        r = dict(id=s["job"][0], status="crashed")
                elif now - s["since"] > limit + grace:
                    r = dict(id=s["job"][0], status="out of time", stopped_by_parent=True)
                if r is not None:
                    res[r["id"]] = r
                    if r["status"] == "crashed" or r.get("stopped_by_parent"):
                        s["proc"].kill()
                        s["proc"].join()
                        s["conn"].close()
                        slots[i] = start()
            if note and now - told > 60:
                told = now
                print(f"  {note}: {len(res)} of {total}", file=sys.stderr, flush=True)
    finally:
        for s in slots:
            try:
                s["conn"].send(None)
            except Exception:
                pass
        for s in slots:
            s["proc"].join(5)
            if s["proc"].is_alive():
                s["proc"].kill()
        if before is None:
            os.environ.pop("PYTHONHASHSEED", None)
        else:
            os.environ["PYTHONHASHSEED"] = before
    return res


def kind_of_pair(r, ra, rb):
    """"separable" if the pair's witnesses are exactly those of its two changes taken singly, else "interacting".
    Decided from tables alone. Called only for a pair that ran and is not wide."""
    if ra is None or rb is None or ra["status"] != "ran" or rb["status"] != "ran":
        return "interacting"                       # a change that does not run alone, in a pair that does
    if "witnesses" not in ra or "witnesses" not in rb:
        return "interacting"                       # a wide change inside a pair that is not wide: something was masked
    return "separable" if set(r["witnesses"]) == set(ra["witnesses"]) | set(rb["witnesses"]) else "interacting"


def chance_a_hard_pair_is_dropped(n, sample):
    """The largest chance that a pair differing on fewer than 1 input in 100 shows SCREEN_AT or more on the sample."""
    k = max((n - 1) // 100, 0)                               # the most witnesses a unit can have and not be wide
    whole = math.comb(n, sample)
    return float(sum(math.comb(k, x) * math.comb(n - k, sample - x) for x in range(SCREEN_AT, min(k, sample) + 1)) / whole) if whole else 0.0


def count(items, key):
    out = {}
    for x in items:
        k = key(x)
        out[k] = out.get(k, 0) + 1
    return dict(sorted(out.items()))


def prepare(spec_path, seed, shared_path):
    """The reference in normal form, checked against the table; its catalogue; which inputs reach which line."""
    import pickle
    spec = load_spec(spec_path)
    normal = normal_form(open(spec.SOURCE, encoding="utf-8").read())
    tree = ast.parse(normal)
    cat, listed = catalogue(tree)
    domain, truth = spec.domain(), spec.truth()
    n = len(domain)
    assert len(truth) == n and all(type(t) is str for t in truth), "the table and the domain do not match"
    t0 = time.perf_counter()
    space = {"__name__": "reference"}
    exec(compile(normal, "<reference>", "exec"), space)
    assert [space[spec.FUNC](*x) for x in domain] == truth, "the reference in normal form does not give the table"
    t_ref = time.perf_counter() - t0
    t0 = time.perf_counter()
    reach = reach_of(normal, spec.FUNC, domain)
    t_reach = time.perf_counter() - t0
    sample = sorted(sorted(range(n), key=lambda j: pick(seed, f"input {j}"))[:min(n, SCREEN_INPUTS)])
    pickle.dump(dict(normal=normal, changes=len(cat), reach=reach, sample=sample), open(shared_path, "wb"))
    return spec, normal, tree, cat, listed, n, truth, reach, sample, t_ref, t_reach


def make(spec_path, out_dir, pairs, seed):
    os.makedirs(out_dir, exist_ok=True)
    shared = os.path.join(out_dir, "shared.tmp")
    spec, normal, tree, cat, listed, n, truth, reach, sample, t_ref, t_reach = prepare(spec_path, seed, shared)
    line = lambda i: listed[cat[i][1]][0].lineno
    limit = max(5.0, 30 * t_ref)

    # K1: every single change
    k1 = {f"K1-{i:05d}": [i] for i in range(len(cat))}
    t0 = time.perf_counter()
    res = evaluate(spec_path, [(u, idx, "reached") for u, idx in k1.items()], limit, 0, shared, note="single changes")
    t_k1 = time.perf_counter() - t0

    # K2: pairs at different places in one function
    func_of = lambda i: listed[cat[i][1]][1]
    cand = [(x, y) for x in range(len(cat)) for y in range(x + 1, len(cat))
            if cat[x][1] != cat[y][1] and func_of(x) is not None and func_of(x) == func_of(y)]
    possible = len(cand)
    if pairs != "all" and int(pairs) < possible:
        cand = sorted(sorted(cand, key=lambda p: pick(seed, f"pair {p[0]} {p[1]}"))[:int(pairs)])
    k2 = {f"K2-{x:05d}-{y:05d}": [x, y] for x, y in cand}
    t0 = time.perf_counter()
    res.update(evaluate(spec_path, [(u, idx, "screen") for u, idx in k2.items()], limit, 0, shared, note="pairs"))
    t_k2 = time.perf_counter() - t0
    idx_of = dict(k1, **k2)
    cls = lambda u: u[:2]

    # texts: the reference's own text is no unit, and of two units with one text the first is the unit
    first_with, fate = {hashlib.sha256(normal.encode()).hexdigest()[:16]: None}, {}
    for u in idx_of:                                   # K1 in catalogue order, then pairs in order
        r = res[u]
        if r["status"] == "ran" or r["status"] == "stillborn" or r["status"] == "wide on the sample":
            if r["text"] in first_with:
                fate[u] = "same text as the reference or an earlier unit"
                continue
            first_with[r["text"]] = u
        fate[u] = r["status"]
    single = {}                                        # the unit that stands for each single change, for judging pairs
    for u, (i,) in k1.items():
        r = res[u]
        single[i] = None if r["status"] != "ran" else r
    ran = [u for u in idx_of if fate[u] == "ran"]

    kinds = {}
    for u in ran:
        if cls(u) == "K2":
            r = res[u]
            if "witnesses" not in r:
                fate[u] = "wide"
            else:
                x, y = k2[u]
                kinds[u] = kind_of_pair(r, single[x], single[y])
                fate[u] = ("harmless" if r["differing"] == 0 else "hard") + ", " + kinds[u]
    admitted = [u for u in ran if cls(u) == "K1" or kinds.get(u) == "interacting"]
    k1_behaviours = {res[u]["behaviour"] for u in ran if cls(u) == "K1"}
    sep_hard = {res[u]["behaviour"] for u in kinds if kinds[u] == "separable" and res[u]["differing"] > 0}

    # the text of every admitted unit, written here as the worker wrote it
    text = {u: apply(tree, [cat[i] for i in idx_of[u]]) for u in admitted}
    assert all(hashlib.sha256(text[u].encode()).hexdigest()[:16] == res[u]["text"] for u in admitted), "parent and worker wrote different texts"

    # one unit per behaviour
    groups = {}
    for u in admitted:
        key = ("text", u) if res[u]["differing"] == 0 else ("behaviour", res[u]["behaviour"])
        groups.setdefault(key, []).append(u)
    kept = sorted(min(g, key=lambda u: (len(idx_of[u]), len(text[u]), pick(seed, "keep " + u))) for g in groups.values())

    # second pass: every kept unit from its text, every input, reverse order, another hash seed, no shortcut
    t0 = time.perf_counter()
    again = evaluate(spec_path, [(u, text[u], "back") for u in kept], limit, 1, note="second pass")
    t_back = time.perf_counter() - t0
    steady = [u for u in kept if again[u]["status"] == "ran" and again[u]["behaviour"] == res[u]["behaviour"]]

    # audit of the shortcuts on units that were not kept: a sample by seed, run whole
    others = sorted((u for u in idx_of if u not in set(kept) and res[u]["status"] in ("ran", "wide on the sample")), key=lambda u: pick(seed, "audit " + u))[:200]
    t0 = time.perf_counter()
    whole = evaluate(spec_path, [(u, idx_of[u], "whole") for u in others], limit, 0, shared, note="audit")
    t_audit = time.perf_counter() - t0
    wrong = [u for u in others if whole[u]["status"] != "ran"
             or (res[u]["status"] == "ran" and whole[u]["behaviour"] != res[u]["behaviour"])
             or (res[u]["status"] == "wide on the sample" and whole[u]["differing"] * 100 < n)]

    pool = []
    for u in steady:
        r = res[u]
        key = ("text", u) if r["differing"] == 0 else ("behaviour", r["behaviour"])
        changes = [cat[i] for i in idx_of[u]]
        d = dict(id=u, cls=cls(u), changes=len(changes), operators=[c[0] for c in changes], what=[c[3] for c in changes],
                 lines=sorted({line(i) for i in idx_of[u]}), source=text[u], differing=r["differing"], stratum=stratum(r["differing"], n),
                 first=r["first"], behaviour=r["behaviour"][:16], errors=r["errors"], units_with_this_behaviour=len(groups[key]))
        if u in kinds:
            d["pair"] = kinds[u]
            d["alone"] = [None if single[i] is None else single[i]["differing"] for i in idx_of[u]]
        pool.append(d)

    hard = [d for d in pool if d["stratum"] in "MN"]
    on_line = {}
    for d in hard:
        for ln in d["lines"]:
            on_line[ln] = on_line.get(ln, 0) + 1
    apart, used = 0, set()
    for d in sorted(hard, key=lambda d: (d["changes"], pick(seed, "apart " + d["id"]))):
        if not used & set(d["lines"]):
            apart += 1
            used |= set(d["lines"])
    p_drop = chance_a_hard_pair_is_dropped(n, len(sample))
    summary = dict(
        program=spec.NAME, inputs=n, seed=seed, pairs_asked=pairs,
        smallest_radius_possible=f"1 in {n}", stratum_N_possible=n > 10000,
        single_changes=len(cat), single_changes_by_operator=count(cat, lambda c: c[0]),
        pairs_possible_in_one_function=possible, pairs_tried=len(cand),
        K1_fate=count(k1, lambda u: fate[u]),
        K1_strata=count([u for u in ran if cls(u) == "K1"], lambda u: stratum(res[u]["differing"], n)),
        K2_fate=count(k2, lambda u: fate[u]),
        hard_separable_pairs_dropped=dict(behaviours=len(sep_hard), of_which_already_the_behaviour_of_a_single_change=len(sep_hard & k1_behaviours),
                                          of_which_only_two_single_defects_side_by_side=len(sep_hard - k1_behaviours)),
        screen=dict(inputs=len(sample), wide_at=SCREEN_AT, largest_chance_one_hard_pair_is_dropped=p_drop,
                    times_pairs_tried=p_drop * len(k2)),
        admitted=len(admitted), behaviours_among_admitted_harmful=sum(1 for k in groups if k[0] == "behaviour"),
        kept_one_per_behaviour=len(kept), left_out_as_unsteady=len(kept) - len(steady),
        audit_of_units_not_kept=dict(run_whole=len(others), disagreeing_with_the_shortcut=len(wrong)),
        pool=len(pool), pool_by_class_and_stratum=count(pool, lambda d: d["cls"] + " " + d["stratum"]),
        hard=dict(units=len(hard), by_class=count(hard, lambda d: d["cls"]), lines_touched=len(on_line),
                  most_units_on_one_line=max(on_line.values(), default=0), units_no_two_on_one_line=apart,
                  every_differing_output_an_error=sum(1 for d in hard if d["errors"] == d["differing"])),
        harmless=dict(units=sum(1 for d in pool if d["stratum"] == "E"), by_class=count([d for d in pool if d["stratum"] == "E"], lambda d: d["cls"])),
        sha256=dict(reference_normal_form=hashlib.sha256(normal.encode()).hexdigest()[:16],
                    table=hashlib.sha256(("\n".join(truth) + "\n").encode()).hexdigest()[:16]))
    os.remove(shared)
    open(os.path.join(out_dir, "reference_normal.py"), "w", encoding="utf-8").write(normal)
    json.dump(pool, open(os.path.join(out_dir, "pool.json"), "w", encoding="utf-8"), indent=1, sort_keys=True)
    summary["sha256"]["pool"] = hashlib.sha256(open(os.path.join(out_dir, "pool.json"), "rb").read()).hexdigest()[:16]
    json.dump(summary, open(os.path.join(out_dir, "summary.json"), "w", encoding="utf-8"), indent=1)
    json.dump(dict(reference_once=round(t_ref, 4), tracing=round(t_reach, 1), limit_per_unit=round(limit, 1), single_changes=round(t_k1, 1),
                   pairs=round(t_k2, 1), second_pass=round(t_back, 1), audit=round(t_audit, 1), workers=WORKERS),
              open(os.path.join(out_dir, "timing.json"), "w"), indent=1)
    print(json.dumps(summary, indent=1))
    assert not wrong, f"the shortcut disagreed with a whole run on {wrong[:5]}"


def check(out_dir, spec_path):
    """Checks a made pool by another path: every unit is run again in this process, with no worker, limit or shortcut."""
    spec = load_spec(spec_path)
    pool = json.load(open(os.path.join(out_dir, "pool.json"), encoding="utf-8"))
    normal = open(os.path.join(out_dir, "reference_normal.py"), encoding="utf-8").read()
    domain, truth = spec.domain(), spec.truth()
    n = len(domain)
    harmful = [u for u in pool if u["differing"] > 0]
    assert len({u["behaviour"] for u in harmful}) == len(harmful), "two harmful units share a behaviour"
    assert len({u["source"] for u in pool}) == len(pool) and all(u["source"] != normal for u in pool), "texts repeat"
    assert all(u["cls"] == "K1" or (u["pair"] == "interacting" and u["stratum"] != "W") for u in pool)
    for u in pool:
        space, out = {"__name__": "unit"}, [None] * n
        exec(compile(u["source"], "<unit>", "exec"), space)
        call_all(space[spec.FUNC], domain, out, range(n))
        diff = [j for j in range(n) if out[j] != truth[j]]
        assert len(diff) == u["differing"] and behaviour_hash(out)[:16] == u["behaviour"] and diff[:3] == u["first"], u["id"]
        assert u["stratum"] == stratum(len(diff), n)
    print("pool of", len(pool), "run again in one process:", len(harmful), "harmful, each a different behaviour;",
          len(pool) - len(harmful), "harmless, each a different text; every count, stratum and behaviour as recorded")


if __name__ == "__main__":
    if sys.argv[1] == "make":
        make(os.path.abspath(sys.argv[2]), sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "all",
             int(sys.argv[5]) if len(sys.argv) > 5 else 20261213)
    else:
        check(sys.argv[2], os.path.abspath(sys.argv[3]))

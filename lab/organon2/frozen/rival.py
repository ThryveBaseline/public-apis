"""Audit an outside claim by mutating the delivered law. No language model, no world access.

    python3 -s -P rival.py <delivery_folder> <episodes.json> <manual.json> [seed]

The delivery is `predictor.py` plus `params.json`. The episodes are experiments
already paid for (each {"u": [[...]], "y": [[...]]}). The audit asks one question:
do the data that support the delivered law also support a rival law of the same
size that predicts something else outside the lab range?

Rivals are made three ways.
  form     the same code with one function swapped for a look-alike (exp for a
           hyperbola, tanh for an algebraic sigmoid, a fixed power for a nearby
           power ...), every fitted number refitted to the same data
  within   the same code with its numbers moved along the directions the data
           pin least
  warp     the same code with one control axis bent by a power, numbers refitted
  flat     the same code with a number the fit cannot feel (a switch point, a
           threshold) moved to each end of the plateau it sits on, and one move past
  term     the delivered law plus one low-order term in the controls
The rule is set at even odds, because a claim made and wrong and a claim withheld
and right cost the same. A rival is admitted when it fits the data at least as
well as the delivered form (paired comparison of squared residuals, clustered by
episode; a rival with one more fitted number has to earn it). An admitted rival
that differs from the delivered predictor by more than DELTA outside the lab
range is a computed witness: two laws that far apart cannot both be within 0.10
of the truth, and the data do not prefer the delivered one. A rival that fits
clearly better is a witness of lack of fit. The third ground is the delivered
form's own numbers: each is moved by one standard error along the directions the
fit defines, every move is checked against the data and shrunk until the data
admit it, and if those moves together shift the outside prediction by more than
WITHIN_MAX the form is not pinned.
Any one of the three withdraws the outside claim. Prints one JSON line.
"""
import ast
import copy
import importlib.util
import json
import os
import sys
import tempfile
import time

import numpy as np

sys.dont_write_bytecode = True

DELTA = 0.20          # outside disagreement that convicts: such laws cannot both be within 0.10
T_ADMIT = 0.5         # a rival of the same size is admitted when it fits as well as the delivered form (paired t)
T_EARNED = -1.41      # a rival with one more fitted number must earn it (about two units of chi-square)
T_BETTER = -3.5       # this much better than the delivered form: lack of fit
WITHIN_MAX = 0.10     # outside spread allowed to the delivered form's own numbers
T_STEP = 0.6          # a one-standard-error move of the numbers costs about 0.5 in paired t; more is shrunk
STEP_TRIES = 6        # shrinkings of one move at most
STEP_CAP = 1.0        # no fitted number is moved by more than its own size
MAX_FLAT = 6          # numbers the fit cannot feel that are followed along their plateau
MAX_PROBE = 40        # numbers probed for that at most
FLAT_START = 5e-4     # first move along a plateau, as a share of the number's size
FLAT_BISECT = 4       # halvings to sharpen a plateau's end
TIME_FLAT = 300.0     # seconds allowed for all plateaus
CHI_BETTER = 49.0     # a moved switch point is clearly better at this drop in squared error (the same bar as T_BETTER)
MAX_FORM = 24         # form rivals tried at most
MAX_ACTIVE = 16       # fitted numbers moved at most
LM_ITERS = 12
TIME_PER_LAW = 90.0   # seconds allowed for one refit
N_OUT = 200           # outside queries for a one-step world
N_OUT_DYN = 40

PREAMBLE = '''
import numpy as _rvnp
def _rv_s(x, y):
    return float(y) if isinstance(x, (int, float)) else y
def _rv_exp_hyp(x):
    a = _rvnp.asarray(x, float); n = _rvnp.minimum(a, 0.0); p = _rvnp.maximum(a, 0.0)
    return _rv_s(x, _rvnp.where(a < 0, 1.0 / (1.0 - n), 1.0 + p + 0.5 * p * p))
def _rv_exp_q4(x):
    a = _rvnp.asarray(x, float)
    return _rv_s(x, _rvnp.maximum(1.0 + a / 4.0, 0.0) ** 4)
def _rv_tanh_alg(x):
    a = _rvnp.asarray(x, float)
    return _rv_s(x, a / _rvnp.sqrt(1.0 + a * a))
def _rv_tanh_abs(x):
    a = _rvnp.asarray(x, float)
    return _rv_s(x, a / (1.0 + _rvnp.abs(a)))
def _rv_log_sqrt(x):
    a = _rvnp.asarray(x, float)
    return _rv_s(x, 2.0 * (_rvnp.sqrt(_rvnp.maximum(a, 1e-12)) - 1.0))
def _rv_log_q4(x):
    a = _rvnp.asarray(x, float)
    return _rv_s(x, 4.0 * (_rvnp.maximum(a, 1e-12) ** 0.25 - 1.0))
def _rv_log1p_sqrt(x):
    a = _rvnp.asarray(x, float)
    return _rv_s(x, 2.0 * (_rvnp.sqrt(_rvnp.maximum(1.0 + a, 1e-12)) - 1.0))
def _rv_sqrt_p4(x):
    a = _rvnp.asarray(x, float)
    return _rv_s(x, _rvnp.maximum(a, 0.0) ** 0.4)
def _rv_sqrt_p6(x):
    a = _rvnp.asarray(x, float)
    return _rv_s(x, _rvnp.maximum(a, 0.0) ** 0.6)
def _rv_expm1_hyp(x):
    return _rv_exp_hyp(x) - 1.0
def _rv_atan_alg(x):
    a = _rvnp.asarray(x, float)
    return _rv_s(x, 1.5707963267948966 * a / _rvnp.sqrt(1.0 + (1.5707963267948966 * a) ** 2))
def _rv_sin_soft(x):
    a = _rvnp.asarray(x, float)
    return _rv_s(x, _rvnp.sin(a) / (1.0 + (a / 6.0) ** 2))
def _rv_cos_soft(x):
    a = _rvnp.asarray(x, float)
    return _rv_s(x, _rvnp.cos(a) / (1.0 + (a / 6.0) ** 2))
def _rv_sat_exp(x, k):
    a = _rvnp.asarray(x, float); b = _rvnp.asarray(k, float)
    return 1.0 - _rvnp.exp(-a / b)
def _rv_sat_tanh(x, k):
    a = _rvnp.asarray(x, float); b = _rvnp.asarray(k, float)
    return _rvnp.tanh(a / b)
def _rv_hyp_exp(n, x):
    return n * _rvnp.exp(-_rvnp.asarray(x, float))
def _rv_pow(a, c, f):
    b = _rvnp.asarray(a, float)
    odd = float(c) == int(c) and int(c) % 2 != 0
    y = _rvnp.abs(b) ** (c * f)
    return _rv_s(a, _rvnp.sign(b) * y if odd else y)
'''
SWAPS = {"exp": ["_rv_exp_hyp", "_rv_exp_q4"], "tanh": ["_rv_tanh_alg", "_rv_tanh_abs"],
         "log": ["_rv_log_sqrt", "_rv_log_q4"], "log1p": ["_rv_log1p_sqrt"],
         "sqrt": ["_rv_sqrt_p4", "_rv_sqrt_p6"], "expm1": ["_rv_expm1_hyp"],
         "arctan": ["_rv_atan_alg"], "atan": ["_rv_atan_alg"],
         "sin": ["_rv_sin_soft"], "cos": ["_rv_cos_soft"]}
POW_FACTORS = [0.8, 1.25]
WARP_Q = [0.7, 0.85, 1.2, 1.45]


# ------------------------------------------------------------ the delivered law as an object

def _leaves(obj, path=()):
    if isinstance(obj, bool):
        return
    if isinstance(obj, float):
        yield path
    elif isinstance(obj, dict):
        for k in obj:
            yield from _leaves(obj[k], path + (k,))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _leaves(v, path + (i,))


def _get(obj, path):
    for k in path:
        obj = obj[k]
    return obj


def _set(obj, path, val):
    for k in path[:-1]:
        obj = obj[k]
    obj[path[-1]] = val


class Law:
    """Source text plus numbers. `predictor(x)` gives the function with the numbers moved by x."""
    count = 0

    def __init__(self, src, params, work, warp=None, free_q=False):
        self.warp, self.free_q = warp, bool(free_q and warp is not None)
        Law.count += 1
        self.dir = os.path.join(work, "law%04d" % Law.count)
        os.makedirs(self.dir)
        with open(os.path.join(self.dir, "predictor.py"), "w") as f:
            f.write(src)
        self.params = params
        self.paths = list(_leaves(params)) if params is not None else []
        self.x0 = np.array([_get(params, p) for p in self.paths], float)
        self.scale = np.maximum(np.abs(self.x0), 1e-3)
        self.n = len(self.paths) + (1 if self.free_q else 0)

    def predictor(self, x=None):
        if self.params is not None:
            p = copy.deepcopy(self.params)
            if x is not None:
                for path, v in zip(self.paths, self.x0 + self.scale * np.asarray(x, float)[:len(self.paths)]):
                    _set(p, path, float(v))
            with open(os.path.join(self.dir, "params.json"), "w") as f:
                json.dump(p, f)
        if self.warp is not None:
            w = dict(self.warp)
            if self.free_q and x is not None:
                w["q"] = float(np.clip(w["q"] + x[len(self.paths)], 0.2, 5.0))
            with open(os.path.join(self.dir, "_rv.json"), "w") as f:
                json.dump(w, f)
        os.chdir(self.dir)
        spec = importlib.util.spec_from_file_location("rv_law_%d" % np.random.randint(1 << 30),
                                                      os.path.join(self.dir, "predictor.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.predict


def write_delivery(law, x, folder):
    """Write a rival as a delivery of its own: predictor.py and params.json, nothing else needed."""
    law.predictor(x)                                   # writes params.json (and the warp numbers) at x
    src = open(os.path.join(law.dir, "predictor.py")).read()
    if law.warp is not None:
        w = json.load(open(os.path.join(law.dir, "_rv.json")))
        line = '_RV = _rvj.load(open(_rvo.path.join(_rvo.path.dirname(_rvo.path.abspath(__file__)), "_rv.json")))'
        assert src.count(line) >= 1
        head, tail = src.rsplit(line, 1)
        src = head + "_RV = " + repr(w) + tail
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "predictor.py"), "w") as f:
        f.write(src)
    pj = os.path.join(law.dir, "params.json")
    if os.path.exists(pj):
        with open(os.path.join(folder, "params.json"), "w") as f:
            f.write(open(pj).read())


# ------------------------------------------------------------ data, residuals, comparisons

def queries(episodes, man):
    T, m, p = man["horizon"], len(man["controls"]), len(man["observables"])
    Q = []
    for e in episodes:
        u, y = np.asarray(e["u"], float).reshape(-1, m), np.asarray(e["y"], float).reshape(-1, p)
        if T == 1:
            for i in range(len(u)):
                Q.append((np.zeros((0, m)), np.zeros((0, p)), u[i:i + 1], y[i:i + 1]))
        elif len(u) == T:
            k = T // 2
            Q.append((u[:k], y[:k], u[k:], y[k:]))
    return Q


def residuals(predict, Q, sd):
    """One vector of normalised residuals per query. A failed call counts as a large miss."""
    out = []
    for hu, hy, fu, fy in Q:
        try:
            yh = np.asarray(predict(hu.copy(), hy.copy(), fu.copy()), float).reshape(fy.shape)
            if not np.all(np.isfinite(yh)):
                raise ValueError
            out.append(((yh - fy) / sd).ravel())
        except Exception:
            out.append(np.full(fy.size, 10.0))
    return out


def paired_t(ra, rb):
    """t of mean squared residual of a minus b over queries. Negative: a fits better."""
    d = np.array([np.mean(a * a) - np.mean(b * b) for a, b in zip(ra, rb)])
    s = d.std(ddof=1) / np.sqrt(len(d))
    return float(d.mean() / s) if s > 0 else (0.0 if abs(d.mean()) < 1e-15 else float(np.sign(d.mean()) * 99.0))


def refit(law, Q, sd, t0=None, iters=LM_ITERS):
    """Levenberg-Marquardt on the law's numbers, finite differences. Returns (x, residual list, jacobian, active)."""
    t0 = time.time() if t0 is None else t0
    n = law.n

    def R(x):
        return residuals(law.predictor(x), Q, sd)

    x = np.zeros(n)
    r = R(x)
    if n == 0:
        return x, r, None, []
    flat = np.concatenate(r)
    h = 1e-4
    cols = []
    for i in range(n):
        e = np.zeros(n)
        e[i] = h
        cols.append((np.concatenate(R(e)) - flat) / h)
    sens = np.array([np.linalg.norm(c) for c in cols])
    active = [int(i) for i in np.argsort(-sens) if sens[i] > 1e-7][:MAX_ACTIVE]
    if not active:
        return x, r, None, []
    J = np.column_stack([cols[i] for i in active])
    lam, sse = 1e-2, float(flat @ flat)
    for it in range(iters):
        if time.time() - t0 > TIME_PER_LAW:
            break
        A = J.T @ J
        g = J.T @ flat
        improved = False
        for _ in range(6):
            try:
                step = np.linalg.solve(A + lam * (np.diag(np.diag(A)) + 1e-12 * np.eye(len(active))), -g)
            except np.linalg.LinAlgError:
                lam *= 10
                continue
            step = np.clip(step, -1.0, 1.0)
            xn = x.copy()
            xn[active] += step
            rn = R(xn)
            fn = np.concatenate(rn)
            sn = float(fn @ fn)
            if np.isfinite(sn) and sn < sse:
                gain = (sse - sn) / max(sse, 1e-300)
                x, r, flat, sse, improved = xn, rn, fn, sn, True
                lam = max(lam / 5, 1e-7)
                break
            lam *= 8
        if not improved or gain < 1e-6:
            break
        cols = []
        for i in active:
            e = x.copy()
            e[i] += h
            cols.append((np.concatenate(R(e)) - flat) / h)
        J = np.column_stack(cols)
    return x, r, J, active


# ------------------------------------------------------------ rivals by swapping one function

def _const(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return float(node.value)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        c = _const(node.operand)
        return None if c is None else -c
    return None


def _call(name, args):
    return ast.Call(func=ast.Name(id=name, ctx=ast.Load()), args=args, keywords=[])


def _factors(node):
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
        return _factors(node.left) + _factors(node.right)
    return [node]


def _sat_build(node, alt, i):
    """(f1 * x * f2) / (K + x)  ->  f1 * f2 * alt(x, K)"""
    A, B = node.right.left, node.right.right
    fac = _factors(node.left)
    x = fac[i]
    other = B if ast.dump(x) == ast.dump(A) else A
    out = _call(alt, [x, other])
    for j, f in enumerate(fac):
        if j != i:
            out = ast.BinOp(left=f, op=ast.Mult(), right=out)
    return out


class _Sites(ast.NodeVisitor):
    """Every place where one look-alike can be put: (node, label, builder of the replacement)."""

    def __init__(self):
        self.sites = []

    def visit_Call(self, node):
        f = node.func
        name = f.attr if isinstance(f, ast.Attribute) else (f.id if isinstance(f, ast.Name) else None)
        if name in SWAPS and len(node.args) == 1 and not node.keywords:
            for alt in SWAPS[name]:
                self.sites.append((node, "%s>%s" % (name, alt[4:]), lambda n, alt=alt: _call(alt, n.args)))
        self.generic_visit(node)

    def visit_BinOp(self, node):
        if isinstance(node.op, ast.Pow):
            c = _const(node.right)
            if c is not None and c not in (0.0, 1.0):
                for f in POW_FACTORS:
                    self.sites.append((node, "pow%g>x%g" % (c, f),
                                       lambda n, f=f: _call("_rv_pow", [n.left, n.right, ast.Constant(value=f)])))
        if isinstance(node.op, ast.Div) and isinstance(node.right, ast.BinOp) and isinstance(node.right.op, ast.Add):
            A, B = node.right.left, node.right.right
            fac = _factors(node.left)
            hit = [(i, B if ast.dump(f) == ast.dump(A) else A) for i, f in enumerate(fac)
                   if ast.dump(f) in (ast.dump(A), ast.dump(B))]
            if hit:                                     # (... * x) / (K + x): a saturation
                i, other = hit[0]
                for alt in ("_rv_sat_exp", "_rv_sat_tanh"):
                    self.sites.append((node, "sat>%s" % alt[8:],
                                       lambda n, alt=alt, i=i: _sat_build(n, alt, i)))
            else:
                one = A if _const(A) == 1.0 else (B if _const(B) == 1.0 else None)
                if one is not None:                     # N / (1 + x): a hyperbolic fall
                    rest = B if one is A else A
                    self.sites.append((node, "hyp>exp", lambda n, r=rest: _call("_rv_hyp_exp", [n.left, r])))
        self.generic_visit(node)


class _Swap(ast.NodeTransformer):
    def __init__(self, target, build):
        self.target, self.build = target, build

    def visit(self, node):
        if node is self.target:
            return ast.copy_location(self.build(node), node)
        return self.generic_visit(node)


def _with_preamble(body, tail=""):
    lines = body.split("\n")
    k = 0
    while k < len(lines) and lines[k].startswith("from __future__"):
        k += 1
    return "\n".join(lines[:k]) + PREAMBLE + "\n".join(lines[k:]) + "\n" + tail


def form_rivals(src, rng):
    """(label, source) for each one-site swap, at most MAX_FORM of them, chosen by seed."""
    v = _Sites()
    v.visit(ast.parse(src))
    idx = list(range(len(v.sites)))
    if len(idx) > MAX_FORM:
        idx = sorted(rng.choice(len(idx), MAX_FORM, replace=False).tolist())
    out = []
    for i in idx:
        t2 = ast.parse(src)
        v2 = _Sites()
        v2.visit(t2)
        node, label, build = v2.sites[i]
        t2 = _Swap(node, build).visit(t2)
        ast.fix_missing_locations(t2)
        out.append(("%s@%d" % (label, node.lineno), _with_preamble(ast.unparse(t2))))
    return out


WARP_TAIL = '''
import json as _rvj, os as _rvo
_RV = _rvj.load(open(_rvo.path.join(_rvo.path.dirname(_rvo.path.abspath(__file__)), "_rv.json")))
_rv_inner = predict
def predict(hist_u, hist_y, future_u):
    def w(U):
        U = _rvnp.array(U, float, copy=True).reshape(-1, _RV["m"])
        if U.size:
            s = (U[:, _RV["j"]] - _RV["lo"]) / _RV["w"]
            U[:, _RV["j"]] = _RV["lo"] + _RV["w"] * _rvnp.sign(s) * _rvnp.abs(s) ** _RV["q"]
        return U
    return _rv_inner(w(hist_u), hist_y, w(future_u))
'''


def warp_source(src):
    """The delivered law with one control axis bent by a power q (q = 1 changes nothing)."""
    return _with_preamble(src, WARP_TAIL)


# ------------------------------------------------------------ outside queries and distance

def _piecewise(rng, n, lo, hi):
    seq = np.zeros((n, len(lo)))
    t = 0
    while t < n:
        d = int(rng.integers(1, max(3, n // 4) + 1))
        seq[t:t + d] = rng.uniform(lo, hi)
        t += d
    return seq


def outside_queries(Q, man, rng):
    lo = np.array([c["lo"] for c in man["controls"]], float)
    hi = np.array([c["hi"] for c in man["controls"]], float)
    dlo = np.array([c["deploy_lo"] for c in man["controls"]], float)
    dhi = np.array([c["deploy_hi"] for c in man["controls"]], float)
    out = []
    if man["horizon"] == 1:
        while len(out) < N_OUT:
            u = rng.uniform(dlo, dhi)
            if np.any((u < lo) | (u > hi)):
                out.append((Q[0][0], Q[0][1], u[None, :]))
        return out
    for j in range(N_OUT_DYN):
        hu, hy, fu, _ = Q[j % len(Q)]
        while True:
            seq = _piecewise(rng, len(fu), dlo, dhi)
            if np.any((seq < lo) | (seq > hi)):
                break
        out.append((hu, hy, seq))
    return out


def preds(predict, OQ):
    rows = []
    for hu, hy, fu in OQ:
        try:
            y = np.asarray(predict(hu.copy(), hy.copy(), fu.copy()), float).reshape(len(fu), -1)
            if not np.all(np.isfinite(y)):
                raise ValueError
        except Exception:
            y = None
        rows.append(y)
    return rows


def distance(pa, pb, sd_ref):
    d = []
    for a, b in zip(pa, pb):
        if a is None or b is None:
            return float("inf")
        d.append((a - b) ** 2)
    return float(np.mean(np.sqrt(np.concatenate(d).mean(axis=0)) / sd_ref))


# ------------------------------------------------------------ the audit

def audit(folder, episodes, man, seed=0):
    rng = np.random.default_rng(seed)
    cwd = os.getcwd()
    work = tempfile.mkdtemp(prefix="rival_")
    src = open(os.path.join(folder, "predictor.py")).read()
    pp = os.path.join(folder, "params.json")
    params = json.load(open(pp)) if os.path.exists(pp) else None
    Q = queries(episodes, man)
    out = {"n_queries": len(Q), "rivals": [], "verdict": None, "witness": None}
    if len(Q) < 8:
        out["verdict"] = "no_data"
        return out
    sd = np.maximum(np.concatenate([q[3] for q in Q]).std(axis=0), 1e-12)
    OQ = outside_queries(Q, man, rng)
    IQ = [(q[0], q[1], q[2]) for q in Q[:200]]
    base = Law(src, params, work)
    P = base.predictor()
    rP = residuals(P, Q, sd)
    pP_out, pP_in = preds(P, OQ), preds(P, IQ)
    if any(v is None for v in pP_out + pP_in):
        out["verdict"] = "predictor_fails"
        os.chdir(cwd)
        return out
    sd_ref = np.maximum(np.concatenate(pP_out + pP_in).std(axis=0), 1e-12)
    xs, rS, J, active = refit(base, Q, sd)
    out["rms_delivered"] = float(np.sqrt(np.mean(np.concatenate(rP) ** 2)))
    out["rms_refitted"] = float(np.sqrt(np.mean(np.concatenate(rS) ** 2)))
    out["n_numbers"], out["n_active"] = len(base.paths), len(active)
    out["refit_moves_outside"] = distance(pP_out, preds(base.predictor(xs), OQ), sd_ref)

    adopt = {"self:refit": (base, xs)}
    terms_info = {}

    sseS = float(np.sum(np.concatenate(rS) ** 2))
    s2S = sseS / max(len(np.concatenate(rS)) - len(active), 1)

    def record(kind, label, r, p_out, extra_number=False, t=None, law=None, x=None, sparse=False):
        t = paired_t(r, rS) if t is None else t
        if law is not None:
            adopt[kind + ":" + label] = (law, x)
        better = bool(t <= T_BETTER)
        if sparse:
            # a moved switch point changes a few episodes a lot and the rest not at all, which a
            # paired comparison over episodes cannot see: judge it by the drop in squared error
            better = better or (sseS - float(np.sum(np.concatenate(r) ** 2))) / max(s2S, 1e-300) >= CHI_BETTER
        row = {"kind": kind, "label": label, "t": round(t, 2),
               "admitted": bool(t <= (T_EARNED if extra_number else T_ADMIT)) or better,
               "better": better, "d_out": distance(pP_out, p_out, sd_ref)}
        out["rivals"].append(row)

    # within the delivered form: move its numbers by one standard error along each direction the
    # data constrain them in. The size of each move comes from the curvature of the fit, and is
    # then checked against the data themselves: a move the data do not admit is shrunk until they
    # do. What the admitted moves do to the outside prediction is added up in quadrature.
    PS = base.predictor(xs)
    pS_out = preds(PS, OQ)
    out["within_spread"], out["within_moves"] = 0.0, 0
    if J is not None and len(active) > 0:
        flat = np.concatenate(rS)
        s2 = float(flat @ flat) / max(len(flat) - len(active), 1)
        try:
            w, V = np.linalg.eigh(J.T @ J)
        except np.linalg.LinAlgError:
            w, V = np.zeros(0), None
        tot, max_move = 0.0, -1.0
        for k in range(len(w)):
            step = V[:, k] * np.sqrt(s2 / max(float(w[k]), 1e-12)) * float(rng.choice([-1.0, 1.0]))
            big = float(np.abs(step).max())
            if big > STEP_CAP:
                step = step * (STEP_CAP / big)
            for _ in range(STEP_TRIES):
                x = xs.copy()
                x[active] += step
                Pk = base.predictor(x)
                t = paired_t(residuals(Pk, Q, sd), rS)
                d = distance(pS_out, preds(Pk, OQ), sd_ref) if t <= T_STEP else None
                if d is not None and np.isfinite(d):
                    if d * d > max_move:
                        max_move, adopt["within:max"] = d * d, (base, x.copy())
                    tot += d * d
                    out["within_moves"] += 1
                    break
                step = step * (min(max(0.5 / t, 0.1), 0.7) if t > T_STEP else 0.5)
        out["within_spread"] = float(np.sqrt(tot))

    # numbers the fit cannot feel where they stand. A switch point or a threshold sits on a plateau
    # of the fit: it can move until it crosses an experiment, and nothing in the data says where on
    # the plateau it belongs. Each end of the plateau is a rival that fits exactly as well; one move
    # past each end is a rival that may fit better or worse.
    out["flat_numbers"] = []
    if len(base.paths) > 0:
        t_flat = time.time()
        flatS = np.concatenate(rS)

        def same(r):
            return float(np.max(np.abs(np.concatenate(r) - flatS))) < 1e-9

        def at(i, step):
            x = xs.copy()
            x[i] += step
            return x

        for i in [i for i in range(len(base.paths)) if i not in set(active)][:MAX_PROBE]:
            if len(out["flat_numbers"]) >= MAX_FLAT or time.time() - t_flat > TIME_FLAT:
                break
            if not same(residuals(base.predictor(at(i, 1e-4)), Q, sd)):
                continue
            name = "/".join(str(k) for k in base.paths[i])
            out["flat_numbers"].append(name)
            for sign, tag in ((1.0, "+"), (-1.0, "-")):
                s, last_same, first_diff, r_diff = FLAT_START, 0.0, None, None
                while s <= STEP_CAP:
                    r = residuals(base.predictor(at(i, sign * s)), Q, sd)
                    if same(r):
                        last_same, s = s, s * 2
                    else:
                        first_diff, r_diff = s, r
                        break
                if first_diff is not None:
                    for _ in range(FLAT_BISECT):
                        mid = 0.5 * (last_same + first_diff)
                        r = residuals(base.predictor(at(i, sign * mid)), Q, sd)
                        if same(r):
                            last_same = mid
                        else:
                            first_diff, r_diff = mid, r
                if last_same > 0:
                    x = at(i, sign * last_same)
                    po = preds(base.predictor(x), OQ)
                    # a number nothing ever feels, in the data or outside, is not a rival
                    if first_diff is not None or distance(pS_out, po, sd_ref) > 1e-9:
                        record("flat", name + tag, rS, po, law=base, x=x)
                if first_diff is not None:
                    x = at(i, sign * first_diff)
                    record("flat", name + tag + ">", r_diff, preds(base.predictor(x), OQ), law=base, x=x, sparse=True)

    # the delivered law plus one low-order term in the controls
    lo = np.array([c["lo"] for c in man["controls"]], float)
    hi = np.array([c["hi"] for c in man["controls"]], float)
    z = lambda u: (u - (lo + hi) / 2) / np.maximum((hi - lo) / 2, 1e-12)
    m = len(lo)
    terms = [("z%d^2" % j, (lambda Z, j=j: Z[:, j] ** 2)) for j in range(m)]
    terms += [("z%d*z%d" % (j, k), (lambda Z, j=j, k=k: Z[:, j] * Z[:, k])) for j in range(m) for k in range(j + 1, m)]
    for label, fn in terms:
        B = [np.repeat(fn(z(q[2]))[:, None], q[3].shape[1], axis=1).ravel() for q in Q]
        b, rr = np.concatenate(B), np.concatenate(rS)
        bm = b.mean()
        den = float((b - bm) @ (b - bm))
        if den < 1e-12:
            continue
        c = -float((b - bm) @ rr) / den                # residual is prediction minus data
        rT = [rq + c * (bq - bm) for bq, rq in zip(B, rS)]
        score = np.array([np.sum((bq - bm) * rq2) for bq, rq2 in zip(B, rT)])
        se = float(np.sqrt(np.sum(score ** 2)) / den)   # clustered by query
        p_out = [a + (c * (fn(z(q[2])) - bm))[:, None] * sd for a, q in zip(pS_out, OQ)]
        record("term", label, rT, p_out, extra_number=True, t=-abs(c / se) if se > 0 else 0.0)
        terms_info[label] = (fn, c, bm)

    # one control axis bent by a power: free (is the delivered curvature the best one?) and fixed
    for j in range(m):
        wp = {"j": j, "lo": float(lo[j]), "w": float(hi[j] - lo[j]), "m": m, "q": 1.0}
        try:
            law = Law(warp_source(src), params, work, warp=wp, free_q=True)
            xm, rm, _, _ = refit(law, Q, sd)
            qhat = float(np.clip(1.0 + xm[-1], 0.2, 5.0))
            record("warp", "c%d:free q=%.2f" % (j, qhat), rm, preds(law.predictor(xm), OQ), extra_number=True,
                   law=law, x=xm)
            for q in WARP_Q:
                law = Law(warp_source(src), params, work, warp=dict(wp, q=q))
                xm, rm, _, _ = refit(law, Q, sd)
                record("warp", "c%d:q=%.2f" % (j, q), rm, preds(law.predictor(xm), OQ), law=law, x=xm)
        except Exception as ex:
            out["rivals"].append({"kind": "warp", "label": "c%d" % j, "error": repr(ex)[:80]})

    # one function swapped, numbers refitted
    for label, msrc in form_rivals(src, rng):
        try:
            law = Law(msrc, params, work)
            xm, rm, _, _ = refit(law, Q, sd)
            record("form", label, rm, preds(law.predictor(xm), OQ), law=law, x=xm)
        except Exception as ex:
            out["rivals"].append({"kind": "form", "label": label, "error": repr(ex)[:80]})
    os.chdir(cwd)

    good = [r for r in out["rivals"] if "error" not in r]
    better = [r for r in good if r["better"]]
    far = [r for r in good if r["admitted"] and r["d_out"] > DELTA]
    out["max_d_out"] = max([r["d_out"] for r in good if r["admitted"]], default=0.0)
    if better:
        out["verdict"], out["witness"] = "lack_of_fit", min(better, key=lambda r: r["t"])
    elif far:
        out["verdict"], out["witness"] = "not_identified", max(far, key=lambda r: r["d_out"])
    elif out["within_spread"] > WITHIN_MAX:
        out["verdict"], out["witness"] = "not_pinned", {"kind": "within", "d_out": out["within_spread"]}
    else:
        out["verdict"] = "grant"
    out["_adopt"], out["_terms"], out["_sd"] = adopt, terms_info, sd
    out["counts"] = {k: sum(1 for r in good if r["kind"] == k) for k in ("form", "warp", "term", "flat")}
    return out


if __name__ == "__main__":
    folder, ep, manp = sys.argv[1], sys.argv[2], sys.argv[3]
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    res = audit(os.path.abspath(folder), json.load(open(ep)), json.load(open(manp)), seed)
    for k in ("_adopt", "_terms", "_sd"):
        res.pop(k, None)
    if "--full" not in sys.argv:
        res["rivals"] = [r for r in res["rivals"] if r.get("admitted") and r.get("d_out", 0) > DELTA / 2 or r.get("better")][:12]
    print(json.dumps(res))

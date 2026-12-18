"""Minimal reverse-mode autodiff on numpy arrays, with fused transformer ops.
Only what ARC-01 needs: matmul, broadcast add/mul, layernorm, gelu, sigmoid,
embedding, causal attention (full sequence and one step against a cache),
take/stack along time, masked cross-entropy."""
import numpy as np

class T:
    __slots__ = ("v", "g", "parents", "back", "name")
    def __init__(self, v, parents=(), back=None, name=None):
        self.v = v; self.g = None; self.parents = parents; self.back = back; self.name = name
    def acc(self, g):
        if self.g is None: self.g = g.copy() if isinstance(g, np.ndarray) else g
        else: self.g = self.g + g

def param(a, name=None):
    return T(np.asarray(a), name=name)

def const(a):
    return T(np.asarray(a))

def _unbroadcast(g, shape):
    while g.ndim > len(shape):
        g = g.sum(axis=0)
    for i, s in enumerate(shape):
        if s == 1 and g.shape[i] != 1:
            g = g.sum(axis=i, keepdims=True)
    return g

def add(a, b):
    out = T(a.v + b.v, (a, b))
    def back(g):
        a.acc(_unbroadcast(g, a.v.shape)); b.acc(_unbroadcast(g, b.v.shape))
    out.back = back; return out

def mul(a, b):
    out = T(a.v * b.v, (a, b))
    def back(g):
        a.acc(_unbroadcast(g * b.v, a.v.shape)); b.acc(_unbroadcast(g * a.v, b.v.shape))
    out.back = back; return out

def scale(a, c):
    out = T(a.v * c, (a,))
    out.back = lambda g: a.acc(g * c); return out

def matmul(x, W):
    out = T(x.v @ W.v, (x, W))
    def back(g):
        x.acc(g @ W.v.T)
        W.acc(x.v.reshape(-1, x.v.shape[-1]).T @ g.reshape(-1, g.shape[-1]))
    out.back = back; return out

def gelu(x):
    c = np.sqrt(2 / np.pi); u = x.v
    t = np.tanh(c * (u + 0.044715 * u ** 3))
    out = T(0.5 * u * (1 + t), (x,))
    def back(g):
        dt = (1 - t ** 2) * c * (1 + 3 * 0.044715 * u ** 2)
        x.acc(g * (0.5 * (1 + t) + 0.5 * u * dt))
    out.back = back; return out

def sigmoid(x):
    s = 1 / (1 + np.exp(-x.v))
    out = T(s, (x,))
    out.back = lambda g: x.acc(g * s * (1 - s)); return out

def layernorm(x, gam, bet, eps=1e-5):
    u = x.v; mu = u.mean(-1, keepdims=True); xc = u - mu
    var = (xc ** 2).mean(-1, keepdims=True); r = 1 / np.sqrt(var + eps); xh = xc * r
    out = T(xh * gam.v + bet.v, (x, gam, bet))
    def back(g):
        D = u.shape[-1]
        gam.acc(_unbroadcast(g * xh, gam.v.shape)); bet.acc(_unbroadcast(g, bet.v.shape))
        gx = g * gam.v
        x.acc(r * (gx - gx.mean(-1, keepdims=True) - xh * (gx * xh).mean(-1, keepdims=True)))
    out.back = back; return out

def embed(idx, E):
    out = T(E.v[idx], (E,))
    def back(g):
        gE = np.zeros_like(E.v); np.add.at(gE, idx, g); E.acc(gE)
    out.back = back; return out

def take(x, t):
    """x: (B,T,D) -> (B,D) at time t."""
    out = T(x.v[:, t], (x,))
    def back(g):
        gx = np.zeros_like(x.v); gx[:, t] = g; x.acc(gx)
    out.back = back; return out

def stack(xs):
    """list of (B,D) -> (B,T,D)."""
    out = T(np.stack([x.v for x in xs], axis=1), tuple(xs))
    def back(g):
        for i, x in enumerate(xs): x.acc(g[:, i])
    out.back = back; return out

def attn_full(qkv, H):
    """Causal multi-head attention over a full sequence. qkv: (B,T,3D) -> (B,T,D)."""
    B, Tn, D3 = qkv.v.shape; D = D3 // 3; dh = D // H; sc = 1 / np.sqrt(dh)
    q, k, v = (qkv.v[..., i * D:(i + 1) * D].reshape(B, Tn, H, dh).transpose(0, 2, 1, 3) for i in range(3))
    S = (q @ k.transpose(0, 1, 3, 2)) * sc
    S = S + np.triu(np.full((Tn, Tn), -1e9, dtype=S.dtype), 1)
    S = S - S.max(-1, keepdims=True); P = np.exp(S); P /= P.sum(-1, keepdims=True)
    O = P @ v
    out = T(O.transpose(0, 2, 1, 3).reshape(B, Tn, D), (qkv,))
    def back(g):
        dO = g.reshape(B, Tn, H, dh).transpose(0, 2, 1, 3)
        dP = dO @ v.transpose(0, 1, 3, 2); dv = P.transpose(0, 1, 3, 2) @ dO
        dS = P * (dP - (dP * P).sum(-1, keepdims=True)) * sc
        dq = dS @ k; dk = dS.transpose(0, 1, 3, 2) @ q
        gq = np.concatenate([a.transpose(0, 2, 1, 3).reshape(B, Tn, D) for a in (dq, dk, dv)], -1)
        qkv.acc(gq)
    out.back = back; return out

def attn_step(qkvs, H):
    """One step of causal attention: query from the last element of qkvs (list of (B,3D)),
    keys and values from all of them. Returns (B,D)."""
    qkvs = list(qkvs)  # the cache list keeps growing after this step
    last = qkvs[-1]; B, D3 = last.v.shape; D = D3 // 3; dh = D // H; sc = 1 / np.sqrt(dh)
    q = last.v[:, :D].reshape(B, H, dh)
    Kall = np.stack([x.v[:, D:2 * D] for x in qkvs], 1).reshape(B, -1, H, dh).transpose(0, 2, 1, 3)
    Vall = np.stack([x.v[:, 2 * D:] for x in qkvs], 1).reshape(B, -1, H, dh).transpose(0, 2, 1, 3)
    s = np.einsum('bhd,bhjd->bhj', q, Kall) * sc
    s = s - s.max(-1, keepdims=True); p = np.exp(s); p /= p.sum(-1, keepdims=True)
    o = np.einsum('bhj,bhjd->bhd', p, Vall)
    out = T(o.reshape(B, D), tuple(qkvs))
    def back(g):
        do = g.reshape(B, H, dh)
        dp = np.einsum('bhd,bhjd->bhj', do, Vall)
        dV = np.einsum('bhj,bhd->bhjd', p, do)
        ds = p * (dp - (dp * p).sum(-1, keepdims=True)) * sc
        dq = np.einsum('bhj,bhjd->bhd', ds, Kall)
        dK = np.einsum('bhj,bhd->bhjd', ds, q)
        n = len(qkvs)
        dK = dK.transpose(0, 2, 1, 3).reshape(B, n, D); dV = dV.transpose(0, 2, 1, 3).reshape(B, n, D)
        for j, x in enumerate(qkvs):
            gx = np.zeros((B, D3), dtype=last.v.dtype)
            gx[:, D:2 * D] = dK[:, j]; gx[:, 2 * D:] = dV[:, j]
            if j == n - 1: gx[:, :D] = dq.reshape(B, D)
            x.acc(gx)
    out.back = back; return out

def xent(logits, targets, mask):
    """Mean cross-entropy over positions where mask is 1. logits (B,T,V), targets (B,T) int."""
    z = logits.v - logits.v.max(-1, keepdims=True)
    lse = np.log(np.exp(z).sum(-1, keepdims=True)); lp = z - lse
    n = max(mask.sum(), 1)
    nll = -np.take_along_axis(lp, targets[..., None], -1)[..., 0]
    out = T(np.array((nll * mask).sum() / n), (logits,))
    def back(g):
        p = np.exp(lp); oh = np.zeros_like(p)
        np.put_along_axis(oh, targets[..., None], 1, -1)
        logits.acc(g * (p - oh) * mask[..., None] / n)
    out.back = back; return out

def backward(loss):
    order, seen = [], set()
    stackv = [(loss, False)]
    while stackv:
        node, done = stackv.pop()
        if done: order.append(node); continue
        if id(node) in seen: continue
        seen.add(id(node)); stackv.append((node, True))
        for p in node.parents:
            if id(p) not in seen: stackv.append((p, False))
    loss.g = np.ones_like(loss.v)
    for node in reversed(order):
        if node.back is not None and node.g is not None:
            node.back(node.g)

class Adam:
    def __init__(self, params, lr=1e-3, b1=0.9, b2=0.98, wd=0.0, clip=1.0):
        self.p = params; self.lr = lr; self.b1 = b1; self.b2 = b2; self.wd = wd; self.clip = clip
        self.m = [np.zeros_like(p.v) for p in params]; self.s = [np.zeros_like(p.v) for p in params]; self.t = 0
    def step(self, lr=None):
        lr = self.lr if lr is None else lr; self.t += 1
        gs = [p.g if p.g is not None else np.zeros_like(p.v) for p in self.p]
        n = np.sqrt(sum((g ** 2).sum() for g in gs))
        f = min(1.0, self.clip / (n + 1e-12))
        for i, (p, g) in enumerate(zip(self.p, gs)):
            g = g * f
            self.m[i] = self.b1 * self.m[i] + (1 - self.b1) * g
            self.s[i] = self.b2 * self.s[i] + (1 - self.b2) * g * g
            mh = self.m[i] / (1 - self.b1 ** self.t); sh = self.s[i] / (1 - self.b2 ** self.t)
            p.v = p.v - lr * (mh / (np.sqrt(sh) + 1e-8) + self.wd * p.v)
            p.g = None
        return n

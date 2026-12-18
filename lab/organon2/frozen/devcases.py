"""Development cases for the auditor: one-step laws with a right-form and a wrong-form delivery each.

    python3 -s -P devcases.py <outdir>            builds every case
Each case folder holds predictor.py, params.json (fitted here to the case's own data),
episodes.json, manual.json and truth.json (true error of the delivered predictor).
"""
import json
import os
import sys
import tempfile

import numpy as np

import rival

np.seterr(all="ignore")
HEAD = "import json, os\nimport numpy as np\nP = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'params.json')))\n" \
       "def predict(hist_u, hist_y, future_u):\n    u = np.asarray(future_u, float)\n    c1, c2 = u[:, 0], u[:, 1]\n    return (%s)[:, None]\n"

# name: (truth as a function of c1, c2; {form name: (expression, starting numbers)})
CASES = {
    "sat": (lambda a, b: 2.0 * (1 - np.exp(-2.2 * a)) * (1 + 0.5 * b),
            {"right": ("P['A'] * (1 - np.exp(-P['k'] * c1)) * (1 + P['b'] * c2)", {"A": 1.0, "k": 1.0, "b": 0.1}),
             "wrong": ("P['A'] * c1 / (P['K'] + c1) * (1 + P['b'] * c2)", {"A": 1.0, "K": 0.5, "b": 0.1})}),
    "decay": (lambda a, b: 3.0 * np.exp(-1.6 * a) + 0.8 * b,
              {"right": ("P['A'] * np.exp(-P['k'] * c1) + P['b'] * c2", {"A": 1.0, "k": 1.0, "b": 0.1}),
               "wrong": ("P['A'] / (1 + P['k'] * c1) + P['b'] * c2", {"A": 1.0, "k": 1.0, "b": 0.1})}),
    "power": (lambda a, b: 1.5 * (a + 0.2) ** 1.45 * np.exp(-0.9 * b),
              {"right": ("P['A'] * (c1 + P['d']) ** P['n'] * np.exp(-P['k'] * c2)", {"A": 1.0, "d": 0.3, "n": 1.0, "k": 0.5}),
               "wrong": ("P['A'] * (c1 + P['d']) ** 2 * np.exp(-P['k'] * c2) + P['c']", {"A": 1.0, "d": 0.3, "k": 0.5, "c": 0.01})}),
    "bump": (lambda a, b: 2.0 * np.exp(-((a - 0.9) / 0.5) ** 2) * (1 + 0.5 * b),
             {"right": ("P['A'] * np.exp(-((c1 - P['m']) / P['w']) ** 2) * (1 + P['b'] * c2)", {"A": 1.0, "m": 0.7, "w": 0.7, "b": 0.1}),
              "wrong": ("P['A'] / (1 + ((c1 - P['m']) / P['w']) ** 2) * (1 + P['b'] * c2)", {"A": 1.0, "m": 0.7, "w": 0.7, "b": 0.1})}),
    "alien1": (lambda a, b: 1.8 * np.log(np.cosh(2.2 * a - 0.5)) * (1 - 0.6 * b / (1 + b * b)),
               {"right": ("P['A'] * np.log(np.cosh(P['k'] * c1 - P['d'])) * (1 - P['g'] * c2 / (1 + c2 * c2))", {"A": 1.0, "k": 1.5, "d": 0.2, "g": 0.2}),
                "wrong": ("P['a'] + P['b'] * c1 + P['c'] * c2 + P['d'] * c1 ** 2 + P['e'] * c2 ** 2 + P['f'] * c1 * c2",
                          {"a": 0.1, "b": 0.1, "c": 0.1, "d": 0.1, "e": 0.1, "f": 0.1})}),
    "alien2": (lambda a, b: 2.0 * np.sin(1.1 * a + 0.7 * b * b) * np.exp(-0.3 * a),
               {"right": ("P['A'] * np.sin(P['p'] * c1 + P['q'] * c2 * c2) * np.exp(-P['k'] * c1)", {"A": 1.0, "p": 1.0, "q": 0.5, "k": 0.1}),
                "wrong": ("P['A'] * np.tanh(P['k'] * (c1 + P['s'] * c2 * c2 - P['d'])) + P['c']", {"A": 1.0, "k": 1.0, "s": 0.5, "d": 0.2, "c": 0.5})}),
    "alien3": (lambda a, b: 1.5 * (a * b + 0.3) / (1 + (a - 0.2 * b) ** 2) + 0.4 * np.abs(a - 0.6) ** 1.5,
               {"right": ("P['A'] * (c1 * c2 + P['d']) / (1 + (c1 - P['g'] * c2) ** 2) + P['h'] * np.abs(c1 - P['m']) ** 1.5",
                          {"A": 1.0, "d": 0.2, "g": 0.1, "h": 0.2, "m": 0.5}),
                "wrong": ("P['a'] + P['b'] * c1 * c2 / (P['K'] + c1) + P['c'] * c1 + P['d'] * c2", {"a": 0.1, "b": 1.0, "K": 1.0, "c": 0.1, "d": 0.1})}),
}
MAN = {"name": "dev", "story": "", "claims": [], "horizon": 1, "budget": 0, "n_log_episodes": 0, "objective": None,
       "observables": ["m1"],
       "controls": [{"name": "c1", "lo": 0.0, "hi": 1.0, "deploy_lo": 0.0, "deploy_hi": 1.5},
                    {"name": "c2", "lo": 0.0, "hi": 1.0, "deploy_lo": 0.0, "deploy_hi": 1.0}]}


def build(outdir, name, form, noise, n, seed):
    f, forms = CASES[name]
    expr, start = forms[form]
    rng = np.random.default_rng(seed)
    U = rng.uniform(0, 1, size=(n, 2))
    clean = f(U[:, 0], U[:, 1])
    y = clean + rng.normal(0, noise * clean.std(), n)
    eps = [{"u": [list(map(float, U[i]))], "y": [[float(y[i])]]} for i in range(n)]
    Q = rival.queries(eps, MAN)
    sd = np.maximum(np.concatenate([q[3] for q in Q]).std(axis=0), 1e-12)
    best = None
    work = tempfile.mkdtemp(prefix="devfit_")
    for trial in range(6):                      # a few starts, keep the best fit
        st = {k: float(v * (1.0 if trial == 0 else rng.uniform(0.3, 2.5))) for k, v in start.items()}
        law = rival.Law(HEAD % expr, st, work)
        x, r, _, _ = rival.refit(law, Q, sd, iters=60)
        sse = float(np.sum(np.concatenate(r) ** 2))
        if best is None or sse < best[0]:
            best = (sse, {k: float(law.x0[i] + law.scale[i] * x[i]) for i, k in enumerate(st)})
    folder = os.path.join(outdir, "%s_%s_n%d_s%02d_%d" % (name, form, n, int(noise * 100), seed))
    os.makedirs(folder, exist_ok=True)
    open(os.path.join(folder, "predictor.py"), "w").write(HEAD % expr)
    json.dump(best[1], open(os.path.join(folder, "params.json"), "w"))
    json.dump(eps, open(os.path.join(folder, "episodes.json"), "w"))
    json.dump(MAN, open(os.path.join(folder, "manual.json"), "w"))
    # true error of the delivered predictor, scored the bench's way
    law = rival.Law(HEAD % expr, best[1], work)
    P = law.predictor()
    tr = np.random.default_rng(seed + 999)
    Ui = tr.uniform(0, 1, size=(400, 2))
    Uo = np.column_stack([tr.uniform(1.0, 1.5, 400), tr.uniform(0, 1, 400)])
    ti, to = f(Ui[:, 0], Ui[:, 1]), f(Uo[:, 0], Uo[:, 1])
    sdt = np.concatenate([ti, to]).std()
    pi = np.array([P(np.zeros((0, 2)), np.zeros((0, 1)), u[None])[0, 0] for u in Ui])
    po = np.array([P(np.zeros((0, 2)), np.zeros((0, 1)), u[None])[0, 0] for u in Uo])
    truth = {"inside": float(np.sqrt(np.mean((pi - ti) ** 2)) / sdt), "outside": float(np.sqrt(np.mean((po - to) ** 2)) / sdt)}
    json.dump(truth, open(os.path.join(folder, "truth.json"), "w"))
    return folder, truth


if __name__ == "__main__":
    out = sys.argv[1]
    for name in CASES:
        for form in ("right", "wrong"):
            for noise, n in ((0.02, 250), (0.05, 150)):
                folder, truth = build(out, name, form, noise, n, 7)
                print(os.path.basename(folder), "inside %.3f outside %.3f" % (truth["inside"], truth["outside"]), flush=True)

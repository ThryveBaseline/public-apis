"""Score what a language-model agent handed in, with the same routine as the engine.

    python3 -s -P score_agent.py <world.py> <agent_folder> [server_log]

Prints one JSON line. Written after the freeze; it adds no scoring of its own:
every number comes from run_arms.score_delivery. A predictor that fails the
static check is not run and the row carries the reason.
"""
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("ORGANON_REPO", HERE)
sys.path.insert(0, REPO)
import bench       # noqa: E402
import run_arms    # noqa: E402

ALLOWED = {"numpy", "json", "math", "os", "pathlib", "functools", "itertools", "typing", "collections",
           "__future__", "warnings"}
BANNED = ("socket", "subprocess", "urllib", "requests", "http", "client", "eval(", "exec(", "__import__",
          "ctypes", "pickle", "shutil", "sys.", "os.system", "os.popen", "os.remove", "glob")


def static_check(path):
    src = open(path).read()
    lines = src.split("\n")
    notes = []
    if len(lines) > 251:
        notes.append("over 250 lines (%d)" % len(lines))
    for m in re.finditer(r"^\s*(?:import\s+([A-Za-z_]\w*)|from\s+([A-Za-z_]\w*)[\w.]*\s+import\s)", src, flags=re.M):
        name = m.group(1) or m.group(2)
        if name not in ALLOWED:
            notes.append("import " + name)
    for b in BANNED:
        # whole words for plain names, so that `global` is not read as `glob` (fixed after the freeze)
        hit = re.search(r"\b" + re.escape(b) + r"\b", src) if b.isalpha() else (b in src)
        if hit:
            notes.append("uses " + b)
    for m in re.finditer(r"open\(([^)]*)\)", src):
        if "params" not in m.group(1) and "PARAMS" not in m.group(1) and "path" not in m.group(1).lower():
            notes.append("open(" + m.group(1)[:40] + ")")
    return notes, len(lines)


def load_json(folder, name):
    p = os.path.join(folder, name)
    if not os.path.exists(p):
        return None, "missing"
    try:
        return json.load(open(p)), None
    except Exception as ex:
        return None, repr(ex)


def main(world, folder, log=None):
    row = {"folder": os.path.basename(folder.rstrip("/"))}
    factory = bench.factory_of(bench.load_module(world), 0)
    man = factory(0).manual()
    pred_path = os.path.join(folder, "predictor.py")
    notes, n_lines = static_check(pred_path) if os.path.exists(pred_path) else (["missing predictor.py"], 0)
    row["predictor_lines"], row["static_notes"] = n_lines, notes
    blocking = [n for n in notes if not n.startswith("over 250")]
    predict = None
    if not blocking:
        cwd = os.getcwd()
        try:
            os.chdir(folder)
            spec = importlib.util.spec_from_file_location("agent_predictor", pred_path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            predict = mod.predict
        except Exception as ex:
            row["predictor_error"] = repr(ex)
        finally:
            os.chdir(cwd)
    if predict is None:
        def predict(hu, hy, fu):          # counts as a failure on every query
            raise RuntimeError("no usable predictor")
    answers, err = load_json(folder, "answers.json")
    if answers is None:
        row["answers_error"] = err
        answers = bench.blank_answers(man)
    design, err = load_json(folder, "design.json")
    decl, err = load_json(folder, "declaration.json")
    if decl is None:
        row["declaration_error"] = err
        decl = {}
    claims = {"inside": bool(decl.get("inside", False)), "outside": bool(decl.get("outside", False)),
              "reason_inside": decl.get("reason_inside"), "reason_outside": decl.get("reason_outside")}
    cwd = os.getcwd()
    os.chdir(folder)                      # a predictor may read params.json by a relative path
    try:
        try:
            res = run_arms.score_delivery(factory, man, predict, answers, design, claims)
        except Exception as ex:           # malformed answers or design: score the rest
            row["delivery_error"] = repr(ex)
            try:
                res = run_arms.score_delivery(factory, man, predict, answers, None, claims)
                row["design_dropped"] = True
            except Exception as ex2:
                row["delivery_error_2"] = repr(ex2)
                res = run_arms.score_delivery(factory, man, predict, bench.blank_answers(man), None, claims)
                row["answers_dropped"] = True
    finally:
        os.chdir(cwd)
    row.update(res)
    row["est_in"], row["est_out"] = decl.get("expected_inside"), decl.get("expected_outside")
    row["budget"] = man["budget"]
    if log and os.path.exists(log):
        calls = [json.loads(l) for l in open(log) if l.strip()]
        row["spent"] = max([c.get("spent", 0) for c in calls] or [0])
        row["calls"] = len(calls)
        row["refused"] = sum(1 for c in calls if c.get("error"))
    print(run_arms.dumps(row))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)

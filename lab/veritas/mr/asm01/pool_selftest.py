"""Checks of pool.py on hand-written units and hand-made cases. Uses the toy only.

    python3 pool_selftest.py

Each hostile unit below is something a mechanical change could produce in some program: a loop that
never ends, a handler that swallows the time limit, a unit that kills its process, state kept
between calls, a result that depends on the hash seed. The runner must name each and survive.
"""
import ast
import os
import subprocess
import sys

import pool


def main():
    HERE = os.path.dirname(os.path.abspath(__file__))
    SPEC = os.path.join(HERE, "toy", "spec.py")
    spec = pool.load_spec(SPEC)
    normal = pool.normal_form(open(spec.SOURCE, encoding="utf-8").read())
    domain, truth = spec.domain(), spec.truth()
    n = len(domain)
    HEAD = "def fare(a, b, age, peak):\n"
    assert normal.count(HEAD) == 1


    def with_first_lines(lines):
        return normal.replace(HEAD, HEAD + "".join("    " + x + "\n" for x in lines))


    def parities(seed):
        code = "print(''.join(str(hash('s%d') % 2) for i in range(64)))".replace("'s%d'", "'s%d' % i")
        return subprocess.run([sys.executable, "-c", code], env=dict(os.environ, PYTHONHASHSEED=str(seed)), capture_output=True, text=True, check=True).stdout.strip()


    p0, p1 = parities(0), parities(1)
    k = [i for i in range(64) if p0[i] != p1[i]][0]
    one = domain.index((6, 1, 50, 1))
    units = {
        "reference": normal,
        "never ends": with_first_lines(["while True:", "    pass"]),
        "swallows the limit": with_first_lines(["while True:", "    try:", "        while True:", "            pass", "    except BaseException:", "        pass"]),
        "cannot be loaded": "raise ValueError('no')\n" + normal,
        "kills its process": "import os\n" + with_first_lines(["os._exit(3)"]),
        "keeps state": "SEEN = []\n" + with_first_lines(["SEEN.append(1)", "if len(SEEN) == 1:", "    return '0'"]),
        "depends on the hash seed": with_first_lines([f"if hash('s{k}') % 2 == {p1[k]}:", "    return 'x'"]),
        "returns a number": normal.replace("return str(price)", "return price"),
        "wants all the memory": with_first_lines(["x = [0] * (1 << 34)"]),
        "wrong on one input": with_first_lines(["if a == 6 and b == 1 and age == 50 and peak == 1:", "    return 'zz'"]),
    }
    for name, text in units.items():
        assert name == "reference" or text != normal, name
        compile(text, name, "exec")
    jobs = lambda mode: [(name, text, mode) for name, text in units.items()]
    first = pool.evaluate(SPEC, jobs("whole"), 2.0, 0, grace=2.0)
    again = pool.evaluate(SPEC, jobs("back"), 2.0, 1, grace=2.0)
    for name in units:
        print(f"{name:26s} {first[name]['status']:12s} {'stopped by the parent' if first[name].get('stopped_by_parent') else '':22s}"
              f"differing {first[name].get('differing', '-')!s:5s} second pass: "
              f"{'same' if again[name].get('behaviour') == first[name].get('behaviour') and again[name]['status'] == 'ran' else again[name]['status'] if again[name]['status'] != 'ran' else 'DIFFERENT'}")
    st = lambda name: first[name]["status"]
    assert len(first) == len(again) == len(units), "a unit was lost"
    assert st("reference") == "ran" and first["reference"]["differing"] == 0 and first["reference"]["witnesses"] == []
    assert st("never ends") == "out of time" and not first["never ends"].get("stopped_by_parent")
    assert st("swallows the limit") == "out of time" and first["swallows the limit"].get("stopped_by_parent")
    assert st("cannot be loaded") == "stillborn"
    assert st("kills its process") == "crashed"
    assert st("keeps state") == "ran" and again["keeps state"]["behaviour"] != first["keeps state"]["behaviour"]
    assert st("depends on the hash seed") == "ran" and first["depends on the hash seed"]["differing"] == 0 and again["depends on the hash seed"]["differing"] == n
    r = first["returns a number"]
    assert r["status"] == "ran" and r["errors"] == r["differing"] == sum(1 for t in truth if t != "0") and "witnesses" not in r
    r = first["wants all the memory"]
    assert r["status"] == "ran" and r["errors"] == r["differing"] == n
    r = first["wrong on one input"]
    assert r["status"] == "ran" and r["differing"] == 1 and r["witnesses"] == [one] and r["first"] == [one] and again["wrong on one input"]["behaviour"] == r["behaviour"]
    # units after a hostile one were still run and still right: the reference is run last
    tail = pool.evaluate(SPEC, [(name, units[name], "whole") for name in ("kills its process", "swallows the limit", "reference")], 2.0, 0, grace=2.0, workers=1)
    assert tail["reference"]["status"] == "ran" and tail["reference"]["behaviour"] == first["reference"]["behaviour"]

    # the shortcut against a whole run: every single change of the toy, and 600 pairs drawn by seed
    import tempfile
    shared = os.path.join(tempfile.mkdtemp(), "shared.tmp")
    _, _, tree0, cat0, listed0, _, _, reach, sample, _, _ = pool.prepare(SPEC, 1, shared)
    assert all(m is None or len(m) == (n + 7) // 8 for m in reach.values())
    never = sum(1 for m in reach.values() if m is not None and not any(m))
    func_of = lambda i: listed0[cat0[i][1]][1]
    pairs = [(x, y) for x in range(len(cat0)) for y in range(x + 1, len(cat0)) if cat0[x][1] != cat0[y][1] and func_of(x) and func_of(x) == func_of(y)]
    pairs = sorted(pairs, key=lambda q: pool.pick(1, f"{q[0]} {q[1]}"))[:600]
    what = {f"s{i}": [i] for i in range(len(cat0))}
    what.update({f"p{x}-{y}": [x, y] for x, y in pairs})
    short = pool.evaluate(SPEC, [(u, w, "reached") for u, w in what.items()], 5.0, 0, shared)
    long = pool.evaluate(SPEC, [(u, w, "whole") for u, w in what.items()], 5.0, 0, shared)
    screened = pool.evaluate(SPEC, [(u, w, "screen") for u, w in what.items()], 5.0, 0, shared)
    for u in what:
        assert short[u]["status"] == long[u]["status"], u
        if long[u]["status"] == "ran":
            assert short[u]["behaviour"] == long[u]["behaviour"] and short[u]["differing"] == long[u]["differing"], u
            if screened[u]["status"] == "wide on the sample":
                assert long[u]["differing"] * 100 >= n, u
            else:
                assert screened[u]["behaviour"] == long[u]["behaviour"], u
    os.remove(shared)
    print(len(what), "units run three ways (reached lines only; every input; sample first): the same outputs every time;",
          sum(1 for u in what if screened[u]["status"] == "wide on the sample"), "stopped at the sample, all of them wide on a whole run")

    # strata at their boundaries, in whole numbers
    S = pool.stratum
    assert [S(d, 7200) for d in (0, 1, 71, 72)] == ["E", "M", "M", "W"]
    assert [S(d, 70128) for d in (1, 7, 8, 701, 702)] == ["N", "N", "M", "M", "W"]
    assert [S(d, 129600) for d in (12, 13, 1295, 1296)] == ["N", "M", "M", "W"]
    # pairs
    ran = lambda w: dict(status="ran", differing=len(w), witnesses=list(w))
    wide = dict(status="ran", differing=5000)
    K = pool.kind_of_pair
    assert K(ran([1, 2, 3]), ran([1]), ran([2, 3])) == "separable"
    assert K(ran([1, 2]), ran([1, 2]), ran([])) == "separable"
    assert K(ran([]), ran([]), ran([])) == "separable"
    assert K(ran([1]), ran([1]), ran([2])) == "interacting"            # one change hides the other's witness
    assert K(ran([1, 2, 9]), ran([1]), ran([2])) == "interacting"      # a witness that neither has alone
    assert K(ran([]), ran([4]), ran([4])) == "interacting"             # two changes that cancel
    assert K(ran([1]), wide, ran([1])) == "interacting"
    assert K(ran([1]), dict(status="out of time"), ran([1])) == "interacting"
    # the screen
    for size in (7200, 70128, 129600):
        c = pool.chance_a_hard_pair_is_dropped(size, 1000)
        assert c < 1e-9, c
        print(f"screen, {size} inputs: a pair under 1 in 100 is dropped with chance at most {c:.1e}")
    # rendering: no tell left by a mechanical change
    tree = ast.parse(normal)
    cat, listed = pool.catalogue(tree)
    texts = [pool.apply(tree, [c]) for c in cat]
    left = 0
    for t in texts:
        for tell in ("if True", "if False", "+ 0", "- 0", "not not", "0 + 1", "0 - 1"):
            assert tell not in t, (tell, t)
        for node in ast.walk(ast.parse(t)):                      # a pass may remain only as a whole branch that has an else part
            for field in ("body", "orelse", "finalbody"):
                block = getattr(node, field, None)
                if isinstance(block, list) and any(isinstance(x, ast.Pass) for x in block):
                    assert len(block) == 1 and field == "body" and isinstance(node, ast.If) and node.orelse, t
                    left += 1
    assert sum(1 for t in texts if t == normal) == 0
    print(len(cat), "single changes rendered; none leaves 'if True', 'if False', '+ 0' or 'not not';", left, "leave a 'pass', each as a whole branch that has an else part")
    print("all checks passed")


if __name__ == "__main__":
    main()

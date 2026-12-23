"""ARC-17 post-hoc 1 (written after the registered outcome was seen): which change cost the hit rate on the synthetic
streams, the family shape or the two additions?

The registered synthetic arms are BASE, OLD (curves, both additions off), TOOL (curves and families, both additions on)
and NULL. There is no arm with both additions on and curves only, so the registered run cannot say which of the two did
it. This runs that arm (CURVES) on the registered stream, mode, size and seeds, and reruns OLD beside it as a check that
a rerun reproduces the registered figures.

  python3 -s -B curves17.py run <stream> <mode> <out.json>      one stream; about eight minutes on one processor
  python3 -s -B curves17.py report <registered results/syn> <this folder>

Nothing in the freeze list is changed: syn17.py is imported and its table of arms replaced in memory."""
import json
import os
import sys

sys.dont_write_bytecode = True
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
SEEDS = [1771, 1780, 1800]; N = 400


def run(stream, mode, out):
    import syn17
    syn17.ARMS = {"OLD": (False, ("curve",), False), "CURVES": (True, ("curve",), False)}
    syn17.main(stream, mode, N, out, SEEDS)


def report(reg, here):
    for f in sorted(os.listdir(here)):
        if not f.endswith(".json"):
            continue
        p = json.load(open(os.path.join(here, f))); r = json.load(open(os.path.join(reg, f))); kind = np.array(p["kind"])
        assert p["kind"] == r["kind"] and p["seeds"] == r["seeds"] and p["n"] == r["n"]
        old2, cur = np.array(p["arms"]["OLD"]["per_system_outside"]), np.array(p["arms"]["CURVES"]["per_system_outside"])
        old, tool = np.array(r["arms"]["OLD"]["per_system_outside"]), np.array(r["arms"]["TOOL"]["per_system_outside"])
        same = bool((old == old2).all()) and [t["name"] for t in p["arms"]["OLD"]["terms"]] == [t["name"] for t in r["arms"]["OLD"]["terms"]]
        print(f"{p['stream']} {p['mode']}, {p['n']} systems, seeds {p['seeds']}")
        print(f"   the rerun of OLD equals the registered OLD system by system, with the same terms: {same} (rerun {old2.mean():.4f}, registered {old.mean():.4f})")
        rng = np.random.default_rng([17, 1]); n = len(cur); b = (cur - old)[rng.integers(0, n, (2000, n))].mean(1)
        print(f"   hit rate outside: OLD {old.mean():.3f}   CURVES {cur.mean():.3f}   TOOL (registered) {tool.mean():.3f}")
        print(f"   CURVES - OLD {cur.mean() - old.mean():+.3f} [{np.quantile(b, 0.025):+.3f}, {np.quantile(b, 0.975):+.3f}]   TOOL - CURVES {tool.mean() - cur.mean():+.3f}   TOOL - OLD {tool.mean() - old.mean():+.3f}")
        for kj in sorted(set(kind.tolist())):
            m = kind == kj; nm = p["kinds"][kj - 3] if kj >= 3 else f"library class {kj}"
            print(f"      {nm:<18}{int(m.sum()):>4} systems   OLD {old[m].mean():.3f}   CURVES {cur[m].mean():.3f}   TOOL {tool[m].mean():.3f}")
        for arm, src in (("OLD", r), ("CURVES", p), ("TOOL", r)):
            for t in src["arms"][arm]["terms"]:
                print(f"      {arm:<7}{t['name']:<22} evidence {t['evidence']:>7}  share {t['share']:.3f}  agreement: " + ", ".join(f"{k} {v:+.2f}" for k, v in t["agreement"].items()))


if __name__ == "__main__":
    run(*sys.argv[2:5]) if sys.argv[1] == "run" else report(sys.argv[2], sys.argv[3])

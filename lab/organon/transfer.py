"""Does knowledge carry to a related world?

    python3 -s -P transfer.py <world.py> <budget_fraction>

Learns on the canonical world (variant 0) with the full budget. If the engine
makes both claims there, its class and form go into a library. Variant 1 is
then met twice with only a fraction of the budget: cold, and with the library.
Prints one JSON line.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bench       # noqa: E402
import organon     # noqa: E402
import run_arms    # noqa: E402

KEEP = ("inside", "outside", "solved_inside", "solved_outside", "solved", "claims", "est_in", "est_out",
        "n_eval", "reused", "seconds", "spent", "budget", "state")


def brief(r):
    return None if r is None else {k: r.get(k) for k in KEEP}


if __name__ == "__main__":
    path, frac = sys.argv[1], float(sys.argv[2])
    mod = bench.load_module(path)
    f0, f1 = bench.factory_of(mod, 0), bench.factory_of(mod, 1)
    man = f0(0).manual()
    small = max(int(frac * man["budget"]) // man["horizon"] * man["horizon"], 4 * man["horizon"])
    row = {"world": path, "fraction": frac, "small_budget": small}
    try:
        lib = organon.Library()
        src, _ = run_arms.run(f0, "full", 0, False, None, lib)
        row["source"], row["stored"] = brief(src), bool(lib.entries)
        cold, _ = run_arms.run(f1, "full", 5, False, small)
        row["cold"] = brief(cold)
        if lib.entries:
            warm, _ = run_arms.run(f1, "full", 5, False, small, lib)
            row["warm"] = brief(warm)
    except Exception as ex:
        import traceback
        row.update({"error": repr(ex), "trace": traceback.format_exc()[-800:]})
    print(run_arms.dumps(row))

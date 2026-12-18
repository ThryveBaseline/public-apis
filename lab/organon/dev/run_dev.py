"""Development record: the engine on the author's own six worlds, four seeds.

    python3 -s -P dev/run_dev.py <world> <mode> <seed>      one JSON line
    python3 -s -P dev/run_dev.py table <file.jsonl>          the summary table

These worlds were written by the engine's author and were used to build and
tune it. They prove nothing about worlds it has not seen.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)


def table(path):
    rows = [json.loads(line) for line in open(path) if line.startswith("{")]
    rows.sort(key=lambda r: (r["world"], r["mode"], r["seed"]))
    print("| World | Seed | Inside | Outside | Solved | Claim inside | Claim outside | Reason | Classes tried | Seconds |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    n = made_in = made_out = false_in = false_out = solved = 0
    for r in rows:
        c = r["claims"]
        n += 1
        solved += r["solved"]
        made_in += c["inside"]
        made_out += c["outside"]
        false_in += c["inside"] and not r["solved_inside"]
        false_out += c["outside"] and not r["solved_outside"]
        print("| %s | %d | %.3f | %.3f | %s | %s | %s | %s | %s | %.0f |" % (
            r["world"], r["seed"], r["inside"], r["outside"], "yes" if r["solved"] else "no",
            "made" if c["inside"] else "withheld", "made" if c["outside"] else "withheld",
            c["reason_outside"] or "", r["n_eval"], r["seconds"]))
    print()
    print("runs %d, solved %d, inside claims made %d (false %d), outside claims made %d (false %d)" % (
        n, solved, made_in, false_in, made_out, false_out))


if __name__ == "__main__":
    if sys.argv[1] == "table":
        table(sys.argv[2])
    else:
        import devworlds
        import run_arms
        name, mode, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
        cls = devworlds.WORLDS[name]
        res, _ = run_arms.run(lambda sd: cls(sd), mode, seed)
        res["world"] = name
        print(run_arms.dumps(res))

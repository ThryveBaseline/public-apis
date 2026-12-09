#!/usr/bin/env python3
"""VER-01 Stage A run order and timing summary (ARMS.md, Runs and repeats).

    python3 -I lab/veritas/stage_a.py schedule              # the frozen run order, one step per line
    python3 -I lab/veritas/stage_a.py summarize <out_dir> <arm>

Run order (GPT, Dec 8: paired, counterbalanced, one host, comparable cache):
- Run 0 is one untimed warm-up pass of every timed arm, so each arm starts
  its timed runs with the case files already read once (a warm page cache)
  and its interpreter already loaded from disk.
- Runs 1 to 5 interleave the arms. Each run's order is one row of a
  Williams Latin square for 4 arms. Every arm appears once in every
  position across rows 1 to 4, and every arm follows every other arm
  exactly once. Run 5 reuses row 1, so no order is favoured by more than one
  extra repetition.
- Everything runs in one session on one host, whose fingerprint each
  costs file records. summarize refuses to pool runs from different hosts.
"""
import json
import pathlib
import statistics
import sys

TIMED_ARMS = ("P-U", "P-C", "T1", "T2")
WILLIAMS_4 = ((0, 1, 3, 2), (1, 2, 0, 3), (2, 3, 1, 0), (3, 0, 2, 1))
RUNS = 5


def schedule():
    steps = [(0, a) for a in TIMED_ARMS]
    for r in range(1, RUNS + 1):
        steps += [(r, TIMED_ARMS[i]) for i in WILLIAMS_4[(r - 1) % 4]]
    return steps


def summarize(out_dir, arm, runs=RUNS):
    out_dir = pathlib.Path(out_dir)
    costs, missing = [], []
    for r in range(0, runs + 1):
        p = out_dir / f"{arm}.run{r}.costs.json"
        if p.exists():
            costs.append(json.loads(p.read_text()))
        else:
            missing.append(r)
    timed = [c for c in costs if not c.get("warmup") and c.get("status") == "COMPLETE"]
    hosts = {json.dumps(c.get("host"), sort_keys=True) for c in costs}
    status = "COMPLETE" if not missing and len(timed) == runs and len(hosts) == 1 else "INCOMPLETE"
    walls = [c["wall_s_total"] for c in timed]
    cpus = [c["cpu_s_total"] for c in timed]
    void = "VOID"
    return {"arm": arm, "status": status, "missing_runs": missing,
            "incomplete_runs": [c["run"] for c in costs if c.get("status") != "COMPLETE"],
            "hosts": len(hosts), "timed_runs": len(timed),
            "wall_s_median": statistics.median(walls) if status == "COMPLETE" else void,
            "wall_s_min": min(walls) if walls else void, "wall_s_max": max(walls) if walls else void,
            "cpu_s_median": statistics.median(cpus) if status == "COMPLETE" else void,
            "verdicts_identical_across_runs": len({c["verdicts_sha256"] for c in costs}) == 1 if costs else void,
            "scored_run": 1}


def main():
    if sys.argv[1:2] == ["schedule"]:
        for r, a in schedule():
            print("run %d  %s" % (r, a))
    elif sys.argv[1:2] == ["summarize"] and len(sys.argv) == 4:
        print(json.dumps(summarize(sys.argv[2], sys.argv[3]), indent=1))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()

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


HOST_KEYS = ("system", "release", "machine", "cpus", "python")


def _host_ok(h):
    return isinstance(h, dict) and all(h.get(k) not in (None, "") for k in HOST_KEYS)


def summarize(out_dir, arm, runs=RUNS):
    """COMPLETE only when the timing qualification is met (Codex, Dec 9 #6): run 0 exists, is marked warm-up and is
    COMPLETE; runs 1..runs exist, are not warm-ups and are COMPLETE; every run has a full host fingerprint; and all
    of them, warm-up included, ran on one host. Otherwise INCOMPLETE, with each unmet condition listed, and no median."""
    out_dir = pathlib.Path(out_dir)
    costs, missing = {}, []
    for r in range(0, runs + 1):
        p = out_dir / f"{arm}.run{r}.costs.json"
        if p.exists():
            costs[r] = json.loads(p.read_text())
        else:
            missing.append(r)
    unmet = ["run %d missing" % r for r in missing]
    for r, c in sorted(costs.items()):
        if c.get("status") != "COMPLETE":
            unmet.append("run %d status %s" % (r, c.get("status")))
        if c.get("warmup") is not (r == 0):
            unmet.append("run %d warmup flag %r" % (r, c.get("warmup")))
        if not _host_ok(c.get("host")):
            unmet.append("run %d host fingerprint missing or partial" % r)
    hosts = {json.dumps(c.get("host"), sort_keys=True) for c in costs.values()}
    if len(hosts) > 1:
        unmet.append("runs from %d hosts" % len(hosts))
    timed = [c for r, c in sorted(costs.items()) if r >= 1 and c.get("status") == "COMPLETE" and c.get("warmup") is False]
    status = "COMPLETE" if not unmet else "INCOMPLETE"
    walls = [c["wall_s_total"] for c in timed]
    cpus = [c["cpu_s_total"] for c in timed]
    void = "VOID"
    return {"arm": arm, "status": status, "timing_qualification": "met" if not unmet else "unmet", "unmet": unmet,
            "missing_runs": missing,
            "incomplete_runs": [r for r, c in sorted(costs.items()) if c.get("status") != "COMPLETE"],
            "warmup_ok": 0 in costs and not any(u.startswith("run 0 ") for u in unmet),
            "hosts": len(hosts), "timed_runs": len(timed),
            "wall_s_median": statistics.median(walls) if status == "COMPLETE" else void,
            "wall_s_min": min(walls) if walls else void, "wall_s_max": max(walls) if walls else void,
            "cpu_s_median": statistics.median(cpus) if status == "COMPLETE" else void,
            "verdicts_identical_across_runs": len({c["verdicts_sha256"] for c in costs.values()}) == 1 if costs else void,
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

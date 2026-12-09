#!/usr/bin/env python3
"""VER-01 runner for deterministic arms (ARMS.md). Custodian-run only; arms never see the key.

    python3 -I lab/veritas/run_arm.py <arm_name> <cases_dir> <out_dir> <repeats> -- <argv...>

Runs `<argv...> <fresh copy of case_dir>` once per case per repeat, cases in a
fixed order (sorted case_id, shuffled by sha256), each invocation in a fresh
temporary copy of the case directory, with a 120 s timeout. Writes
<out_dir>/<arm>.run<r>.jsonl (verdicts) and <out_dir>/<arm>.costs.json.

Hard ceiling (ACE-STD-001): process executions, reserved per repeat before it starts.
A nonzero exit, timeout or unparseable stdout is INCOMPLETE for that case (ACE-STD-002).
"""
import hashlib
import json
import pathlib
import resource
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "standards"))
from integrity import Budget  # noqa: E402

TIMEOUT_S = 120
EXECUTION_CEILING = 20000


def child_cpu():
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime + r.ru_stime


def main():
    sep = sys.argv.index("--")
    arm, cases_dir, out_dir, repeats = sys.argv[1:sep]
    argv = sys.argv[sep + 1:]
    repeats = int(repeats)
    cases_dir, out_dir = pathlib.Path(cases_dir), pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    ledger_path = out_dir / "executions.json"
    used = json.loads(ledger_path.read_text())["consumed"] if ledger_path.exists() else 0
    budget = Budget("process_executions", EXECUTION_CEILING)
    budget.consumed = used
    ids = sorted((p.name for p in cases_dir.iterdir() if p.is_dir()), key=lambda s: hashlib.sha256(s.encode()).hexdigest())
    runs = []
    for r in range(1, repeats + 1):
        res = budget.reserve(len(ids))
        if res is None:
            runs.append({"run": r, "status": "CEILING_REACHED"})
            break
        verdict_lines, per_case = [], []
        t_run, cpu_run = time.perf_counter(), child_cpu()
        for cid in ids:
            with tempfile.TemporaryDirectory() as tmp:
                d = pathlib.Path(tmp) / cid
                shutil.copytree(cases_dir / cid, d)
                nbytes = sum(f.stat().st_size for f in d.iterdir())
                t0, c0 = time.perf_counter(), child_cpu()
                try:
                    p = subprocess.run(argv + [str(d)], capture_output=True, timeout=TIMEOUT_S, cwd=tmp)
                    res.consume()
                    rc, out = p.returncode, p.stdout
                    state = "ok" if rc == 0 else "nonzero_exit"
                except subprocess.TimeoutExpired:
                    res.consume()
                    rc, out, state = None, b"", "timeout"
                wall, cpu = time.perf_counter() - t0, child_cpu() - c0
                v = None
                if state == "ok":
                    try:
                        v = json.loads(out.decode("utf-8"))
                        if not isinstance(v, dict) or v.get("case_id") != cid:
                            state, v = "bad_stdout", None
                    except (UnicodeDecodeError, ValueError):
                        state = "bad_stdout"
                if v is not None:
                    verdict_lines.append(json.dumps(v, sort_keys=True))
                per_case.append({"case_id": cid, "state": state, "wall_s": round(wall, 6), "cpu_s": round(cpu, 6), "bytes_read": nbytes})
        res.close()
        total_wall, total_cpu = time.perf_counter() - t_run, child_cpu() - cpu_run
        (out_dir / f"{arm}.run{r}.jsonl").write_text("".join(l + "\n" for l in verdict_lines))
        runs.append({"run": r, "status": "COMPLETE" if all(c["state"] == "ok" for c in per_case) else "INCOMPLETE",
                     "wall_s_total": round(total_wall, 6), "cpu_s_total": round(total_cpu, 6),
                     "executions": len(ids), "bytes_read": sum(c["bytes_read"] for c in per_case),
                     "incomplete": [c for c in per_case if c["state"] != "ok"], "per_case": per_case,
                     "verdicts_sha256": hashlib.sha256((out_dir / f"{arm}.run{r}.jsonl").read_bytes()).hexdigest()})
    walls = [x["wall_s_total"] for x in runs if "wall_s_total" in x]
    summary = {"arm": arm, "argv": argv, "repeats_requested": repeats, "runs": runs,
               "wall_s_median": statistics.median(walls) if walls else "VOID",
               "wall_s_min": min(walls) if walls else "VOID", "wall_s_max": max(walls) if walls else "VOID",
               "verdicts_identical_across_runs": len({x.get("verdicts_sha256") for x in runs if "verdicts_sha256" in x}) == 1,
               "budget": budget.receipt()}
    (out_dir / f"{arm}.costs.json").write_text(json.dumps(summary, indent=1))
    ledger_path.write_text(json.dumps({"consumed": budget.consumed, "ceiling": EXECUTION_CEILING}))
    print(json.dumps({k: summary[k] for k in ("arm", "wall_s_median", "verdicts_identical_across_runs", "budget")}))


if __name__ == "__main__":
    main()

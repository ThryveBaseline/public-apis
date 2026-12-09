#!/usr/bin/env python3
"""VER-01 runner for deterministic arms (ARMS.md). Custodian-run only; arms never see the key.

    python3 -I lab/veritas/run_arm.py <arm> <cases_dir> <out_dir> <run_index> \\
        --ledger <executions.json> [--registry REGISTRY.json] -- <argv...>

One call is ONE run of one arm over every case, so the schedule in stage_a.py
can interleave arms in a counterbalanced order (GPT, Dec 8). Run 0 is the
untimed warm-up: its verdicts and timings are kept but labelled warm-up and
excluded from medians. Each case is invoked as `<argv...> <fresh copy of
case_dir>` with a 120 s timeout, cases in a fixed order (case_id sorted by
sha256). Writes <out_dir>/<arm>.run<r>.jsonl and <arm>.run<r>.costs.json,
and refuses to overwrite either: no silent re-runs.

Before anything launches (Codex review, Dec 9):
- The arm must be in the frozen registry with a non-null entry_sha256, and a
  file named in argv must have exactly that sha256 (finding 1).
- The run's executions are reserved in the shared custody ledger, persisted
  to disk. Each invocation is recorded as consumed as soon as it returns. An
  interrupted run leaves its reservation open, counted in full (finding 2).
A nonzero exit, a timeout or unparseable stdout is INCOMPLETE for that case
(ACE-STD-002).

Bytes (Codex's measurement qualification, Dec 9): `input_bytes` is the sum of
the case's file sizes, identical for every arm. `read_bytes` is MEASURED: the
`rchar` of /proc/<pid>/io, read after the arm exits and before it is reaped,
so it includes the arm's reaped descendants. It counts bytes passed through
read-family system calls, page-cache hits included. It is not disk I/O.
"""
import hashlib
import json
import os
import pathlib
import platform
import resource
import shutil
import subprocess
import sys
import tempfile
import threading
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import exec_ledger  # noqa: E402
import score_ver01  # noqa: E402

TIMEOUT_S = 120


def child_cpu():
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime + r.ru_stime


def invoke(argv, cwd, timeout):
    """Run argv; return (state, rc, stdout bytes, wall_s, cpu_s, io) with io read from /proc before reaping."""
    out_path = pathlib.Path(cwd) / ".arm_stdout"
    c0 = child_cpu()
    t0 = time.perf_counter()
    with open(out_path, "wb") as fo:
        p = subprocess.Popen(argv, stdout=fo, stderr=subprocess.DEVNULL, cwd=cwd)
    exited = threading.Event()

    def waiter():
        os.waitid(os.P_PID, p.pid, os.WEXITED | os.WNOWAIT)
        exited.set()

    threading.Thread(target=waiter, daemon=True).start()
    timed_out = not exited.wait(timeout)
    if timed_out:
        p.kill()
        exited.wait()
    wall = time.perf_counter() - t0
    try:
        io = {k: int(v) for k, v in (l.split(": ") for l in open("/proc/%d/io" % p.pid).read().splitlines() if l)}
    except OSError:
        io = None
    rc = p.wait()
    cpu = child_cpu() - c0
    out = out_path.read_bytes()
    out_path.unlink()
    state = "timeout" if timed_out else ("ok" if rc == 0 else "nonzero_exit")
    return state, rc, out, wall, cpu, io


def host_fingerprint():
    u = platform.uname()
    return {"system": u.system, "release": u.release, "machine": u.machine, "cpus": os.cpu_count(),
            "python": platform.python_version()}


def check_registry(arm, argv, registry_path):
    reg = json.loads(pathlib.Path(registry_path).read_text())
    entry = reg.get("arms", {}).get(arm)
    if entry is None or entry.get("kind") != "deterministic":
        raise SystemExit("REGISTRY ERROR: %r is not a registered deterministic arm" % arm)
    why = score_ver01.frozen_problem(arm, reg)                  # the scorer's rule, so the two cannot drift
    if why:
        raise SystemExit("REGISTRY ERROR: %r cannot be run: %s" % (arm, why))
    want = entry["entry_sha256"]
    for a in argv:
        p = pathlib.Path(a)
        if p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest() == want:
            return entry, str(p)
    raise SystemExit("REGISTRY ERROR: no file in argv has %r's registered sha256 %s" % (arm, want))


def parse(argv):
    sep = argv.index("--")
    head, cmd = argv[:sep], argv[sep + 1:]
    opts = {"--ledger": None, "--registry": str(HERE / "REGISTRY.json")}
    pos, it = [], iter(head)
    for a in it:
        if a in opts:
            opts[a] = next(it, None)
        else:
            pos.append(a)
    if len(pos) != 4 or not opts["--ledger"] or not opts["--registry"] or not cmd:
        raise SystemExit(__doc__)
    arm, cases_dir, out_dir, r = pos
    return arm, pathlib.Path(cases_dir), pathlib.Path(out_dir), int(r), opts["--ledger"], opts["--registry"], cmd


def main():
    arm, cases_dir, out_dir, r, ledger, registry, argv = parse(sys.argv[1:])
    entry, entry_file = check_registry(arm, argv, registry)
    out_dir.mkdir(parents=True, exist_ok=True)
    vpath, cpath = out_dir / f"{arm}.run{r}.jsonl", out_dir / f"{arm}.run{r}.costs.json"
    if vpath.exists() or cpath.exists():
        raise SystemExit("refusing to overwrite %s run %d" % (arm, r))
    ids = sorted((p.name for p in cases_dir.iterdir() if p.is_dir()), key=lambda s: hashlib.sha256(s.encode()).hexdigest())
    try:
        res = exec_ledger.reserve(ledger, len(ids), "run_arm %s run %d" % (arm, r))
    except exec_ledger.CeilingReached as e:
        cpath.write_text(json.dumps({"arm": arm, "run": r, "status": "CEILING_REACHED", "detail": str(e)}, indent=1))
        raise SystemExit(str(e))
    verdict_lines, per_case = [], []
    t_run, cpu_run = time.perf_counter(), child_cpu()
    for cid in ids:
        with tempfile.TemporaryDirectory() as tmp:
            d = pathlib.Path(tmp) / cid
            shutil.copytree(cases_dir / cid, d)
            nbytes = sum(f.stat().st_size for f in d.iterdir())
            state, rc, out, wall, cpu, io = invoke(argv + [str(d)], tmp, TIMEOUT_S)
            res.consume(1)
            v = None
            if state == "ok":
                try:
                    v = score_ver01.loads_verdict(out.decode("utf-8"))
                    if not isinstance(v, dict) or v.get("case_id") != cid:
                        state, v = "bad_stdout", None
                except (UnicodeDecodeError, ValueError):
                    state = "bad_stdout"
            if v is not None:
                verdict_lines.append(json.dumps(v, sort_keys=True))
            per_case.append({"case_id": cid, "state": state, "wall_s": round(wall, 6), "cpu_s": round(cpu, 6),
                             "input_bytes": nbytes, "read_bytes": io["rchar"] if io else "VOID",
                             "read_syscalls": io["syscr"] if io else "VOID"})
    res.close()
    vpath.write_text("".join(l + "\n" for l in verdict_lines))
    costs = {"arm": arm, "run": r, "warmup": r == 0, "argv": argv, "entry_file": entry_file,
             "entry_sha256": entry["entry_sha256"], "host": host_fingerprint(),
             "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
             "status": "COMPLETE" if all(c["state"] == "ok" for c in per_case) else "INCOMPLETE",
             "wall_s_total": round(time.perf_counter() - t_run, 6), "cpu_s_total": round(child_cpu() - cpu_run, 6),
             "executions": len(ids), "input_bytes": sum(c["input_bytes"] for c in per_case),
             "input_bytes_note": "sum of case file sizes, identical for every arm",
             "read_bytes": (sum(c["read_bytes"] for c in per_case)
                            if all(isinstance(c["read_bytes"], int) for c in per_case) else "VOID"),
             "read_bytes_note": "measured rchar from /proc/<pid>/io before reaping, descendants included; "
                                "logical reads, page cache included, not disk I/O",
             "incomplete": [c for c in per_case if c["state"] != "ok"], "per_case": per_case,
             "verdicts_sha256": hashlib.sha256(vpath.read_bytes()).hexdigest(),
             "ledger": exec_ledger.receipt(ledger)}
    cpath.write_text(json.dumps(costs, indent=1))
    print(json.dumps({k: costs[k] for k in ("arm", "run", "status", "wall_s_total", "verdicts_sha256")}))


if __name__ == "__main__":
    main()

"""Run probes against one variant through runner.run_inprocess (logged). Usage: python3 sweep.py V01 [pid ...]"""
import json, sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import runner, probes, ref
LOG = str(HERE / "challenge_runs.jsonl")
OUT = HERE / "results.jsonl"
vid = sys.argv[1]
want = set(sys.argv[2:])
plist = [p for p in probes.P if p[0] in want] if want else probes.SWEEP
with open(OUT, "a") as fh:
    for pid, sec, lab, raw, desc in plist:
        print(vid, pid, flush=True, file=sys.stderr)
        out, reason = runner.run_inprocess(vid, raw, log_path=LOG)
        exp = "ACCEPT" if ref.ref(raw)[0] else "REJECT"
        fh.write(json.dumps({"v": vid, "pid": pid, "sec": sec, "out": out, "exp": exp, "reason": reason, "desc": desc}) + "\n")
        fh.flush()

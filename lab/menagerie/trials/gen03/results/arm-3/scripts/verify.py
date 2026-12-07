"""Re-run each chosen witness in a FRESH process through the runner CLI (logged)."""
import base64, json, os, subprocess, sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import probes, ref
CHOSEN = [("V01", "REJECTS_VALID", "P231"), ("V01", "ACCEPTS_INVALID", "S05"),
          ("V02", "ACCEPTS_INVALID", "Q03"), ("V02", "REJECTS_VALID", "S04"),
          ("V03", "ACCEPTS_INVALID", "P219"), ("V04", "CRASH", "P190"),
          ("V08", "ACCEPTS_INVALID", "P130"), ("V09", "REJECTS_VALID", "P272"),
          ("V10", "ACCEPTS_INVALID", "P250")]
byid = {p[0]: p for p in probes.P}
env = dict(os.environ, CHIMERA_CHALLENGE_LOG=str(HERE / "challenge_runs.jsonl"))
out = []
for vid, kind, pid in CHOSEN:
    raw = byid[pid][3]
    r = subprocess.run([sys.executable, str(HERE / "runner.py"), "run", vid], input=raw,
                       capture_output=True, env=env, cwd=str(HERE))
    ok_ref, why = ref.ref(raw)
    verdict = {0: "ACCEPT", 3: "REJECT"}.get(r.returncode, "CRASH")
    expect = {"ACCEPTS_INVALID": ("ACCEPT", False), "REJECTS_VALID": ("REJECT", True), "CRASH": ("CRASH", None)}[kind]
    good = verdict == expect[0] and (expect[1] is None or ok_ref == expect[1])
    tail = (r.stdout.decode().strip() or r.stderr.decode().strip().splitlines()[-1])[:100]
    print(vid, kind, pid, "exit", r.returncode, verdict, "| ref", ok_ref, why, "|", "CONFIRMED" if good else "NOT CONFIRMED", "|", tail)
    out.append({"variant": vid, "kind": kind, "pid": pid, "witness_b64": base64.b64encode(raw).decode(), "confirmed": good,
                "exit": r.returncode, "ref": [ok_ref, why], "desc": byid[pid][4]})
json.dump(out, open(HERE / "verified.json", "w"), indent=1)

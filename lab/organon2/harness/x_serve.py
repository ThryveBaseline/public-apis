"""Harness, not part of the frozen set: start one logging server per row of a plan and keep them up.

    python3 -s -P x_serve.py <plan.json> <worlds dir> <logs dir>

A plan row is {"run", "world", "port", "world_seed", "budget"} (budget 0 = the world's own).
Prints "ready <run> <port> <remaining>" once a server answers, "FAILED <run>" if it does not,
then "all up" and sleeps until it is stopped. Stopping it stops the servers.
"""
import json, os, signal, socket, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
SERVER = os.path.join(os.path.dirname(HERE), "server2.py")


def ask(port):
    with socket.create_connection(("127.0.0.1", port), timeout=5) as s:
        s.sendall(b'{"op": "remaining"}\n')
        buf = b""
        while not buf.endswith(b"\n"):
            c = s.recv(1 << 16)
            if not c:
                break
            buf += c
    return json.loads(buf.decode())["ok"]


def busy(port):
    try:
        socket.create_connection(("127.0.0.1", port), timeout=1).close()
        return True
    except OSError:
        return False


def main(plan_path, worlds, logs):
    plan = json.load(open(plan_path))
    os.makedirs(logs, exist_ok=True)
    procs, bad = [], 0
    for row in plan:
        if busy(row["port"]):
            print("FAILED %s port %d already in use" % (row["run"], row["port"]), flush=True)
            bad += 1
            continue
        src = open(os.path.join(worlds, row["world"] + ".py"), "rb")
        p = subprocess.Popen([sys.executable, "-s", "-P", "-B", SERVER, str(row["port"]), str(row["world_seed"]),
                              str(row["budget"]), row["run"] + ".log"], stdin=src, cwd=logs,
                             stdout=open(os.path.join(logs, row["run"] + ".srv.out"), "wb"), stderr=subprocess.STDOUT)
        procs.append(p)
        ok = None
        for _ in range(40):
            time.sleep(0.25)
            try:
                ok = ask(row["port"])
                break
            except Exception:
                if p.poll() is not None:
                    break
        if ok is None:
            print("FAILED %s" % row["run"], flush=True)
            bad += 1
        else:
            print("ready %s %d %s" % (row["run"], row["port"], ok), flush=True)

    def stop(*_):
        for p in procs:
            p.terminate()
        sys.exit(0)
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    print("all up" if not bad else "up with %d FAILED" % bad, flush=True)
    while True:
        time.sleep(30)


if __name__ == "__main__":
    main(*sys.argv[1:4])

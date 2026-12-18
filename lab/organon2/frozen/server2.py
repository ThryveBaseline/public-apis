"""Serve one hidden world to a discoverer that must not read its source.

    python3 -s -P server2.py <port> <world_seed> <budget or 0> <logfile> < world.py

The same server as `../organon/server.py`, with one addition: after every reset
and step it writes the experiments run so far to `<logfile>.episodes.json`, so
that an auditor can later work from the discoverer's own data at no extra cost.
The client sees no difference.
"""
import json
import os
import socketserver
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("ORGANON_REPO", os.path.join(HERE, "..", "organon")))
import bench   # noqa: E402


def build(source, seed, budget):
    mod = types.ModuleType("organon_world")
    exec(compile(source, "<world>", "exec"), mod.__dict__)
    return bench.Lab(mod.World(seed), budget or None)


class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        lab, log = self.server.lab, self.server.log
        try:
            req = json.loads(self.rfile.readline().decode())
            op = req.get("op")
            if op == "manual":
                out = lab.manual()
                out["budget"] = lab.budget
            elif op == "reset":
                lab.reset()
                out = True
            elif op == "step":
                out = lab.step(req["u"])
            elif op == "logs":
                out = lab.logs()
            elif op == "remaining":
                out = lab.remaining()
            else:
                raise ValueError("unknown op")
            resp = {"ok": out}
        except Exception as ex:
            resp = {"error": "%s: %s" % (type(ex).__name__, ex)}
        with open(log, "a") as f:
            f.write(json.dumps({"op": req.get("op") if "req" in dir() else None, "spent": lab.spent,
                                "error": resp.get("error")}) + "\n")
        if resp.get("error") is None and req.get("op") in ("reset", "step"):
            tmp = log + ".episodes.json.tmp"
            with open(tmp, "w") as f:
                json.dump(lab.episodes, f)
            os.replace(tmp, log + ".episodes.json")
        self.wfile.write((json.dumps(resp) + "\n").encode())


if __name__ == "__main__":
    port, seed, budget, logfile = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    srv = socketserver.TCPServer(("127.0.0.1", port), Handler)
    srv.lab, srv.log = build(sys.stdin.read(), seed, budget), logfile
    srv.serve_forever()

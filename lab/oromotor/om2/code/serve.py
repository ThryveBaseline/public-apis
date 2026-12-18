"""ORO-MOTOR-02: serve the hidden motor cases to an agent that must not see them.

    python3 serve.py <port> <replicate> <logfile> < cases.json

One TCP server, newline-delimited JSON. Each case is a motor.MotorWorld with the hidden
truth, world seed 1000*replicate + case number, budget 16. The baseline reading (hold12,
cost 0) is taken when a case is first opened, as the planner does, so a client that runs
the same actions as the planner gets the same readings.

Requests:
  {"op": "cases"}
  {"op": "info", "case": "M3"}
  {"op": "run", "case": "M3", "action": "step6"}
  {"op": "history", "case": "M3"}
"""
import json
import socketserver
import sys
import threading
import time

import numpy as np

sys.path.insert(0, "/home/user/public-apis/lab/oromotor")
import motor as M  # noqa: E402

BUDGET = 16
LOCK = threading.Lock()


def arr(x):
    return [None if not np.isfinite(v) else float(v) for v in x]


class Case:
    def __init__(self, c, rep, k):
        self.c = c
        self.w = M.MotorWorld(c["truth"], c["cands"], 1000 * rep + k, actions=c["actions"], budget=BUDGET)
        self.spent = 0
        self.runs = []

    def reading(self, action):
        y = self.w.execute(action)
        r = {"action": action, "current": arr(y[:, 0]),
             "speed": arr(y[:, 1]) if M.ACTIONS[action]["speed"] else None}
        self.runs.append(r)
        LOG.write(json.dumps(dict(t=time.time(), case=self.c["case"], **r)) + "\n")
        LOG.flush()
        return r

    def info(self):
        if not self.runs:
            self.reading("hold12")
        return {"case": self.c["case"], "candidates": [M.fam_name(M.fam_key(f)) for f in self.c["cands"]],
                "actions": {a: M.ACTIONS[a]["cost"] for a in self.c["actions"]},
                "library": list(M.LIBRARY), "budget": BUDGET, "spent": self.spent,
                "remaining": BUDGET - self.spent, "baseline": self.runs[0]}


class H(socketserver.StreamRequestHandler):
    def handle(self):
        for line in self.rfile:
            try:
                q = json.loads(line)
                with LOCK:
                    out = answer(q)
                ok = {"ok": out}
            except Exception as e:  # report, never crash
                ok = {"error": str(e)}
            self.wfile.write((json.dumps(ok) + "\n").encode())
            self.wfile.flush()


def answer(q):
    op = q.get("op")
    if op == "cases":
        return sorted(CASES)
    cs = CASES.get(q.get("case"))
    if cs is None:
        raise ValueError("unknown case")
    if op == "info":
        return cs.info()
    if op == "history":
        cs.info()
        return cs.runs
    if op == "run":
        cs.info()
        a = q.get("action")
        if a not in cs.c["actions"]:
            raise ValueError("action not available in this case: %s" % a)
        cost = M.ACTIONS[a]["cost"]
        if cs.spent + cost > BUDGET:
            raise ValueError("over budget: spent %d, action costs %d, budget %d" % (cs.spent, cost, BUDGET))
        cs.spent += cost
        r = cs.reading(a)
        return dict(r, spent=cs.spent, remaining=BUDGET - cs.spent)
    raise ValueError("unknown op")


class S(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    port, rep, logf = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    cases = json.load(sys.stdin)
    LOG = open(logf, "a")
    CASES = {c["case"]: Case(c, rep, int(c["case"][1:])) for c in cases}
    with S(("127.0.0.1", port), H) as srv:
        print("serving %d cases on %d" % (len(CASES), port), flush=True)
        srv.serve_forever()

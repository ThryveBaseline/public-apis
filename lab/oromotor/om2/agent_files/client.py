"""Client for the hidden motors. The port is given in your prompt.

    from client import Motors
    m = Motors(PORT)
    m.cases()                    # ["M1", ..., "M8"]
    m.info("M3")                 # candidates, actions and costs, library, budget, spent,
                                 # and the baseline reading (hold12, free, taken once)
    r = m.run("M3", "step6")     # runs one action on the hidden motor; costs its price
    r["current"], r["speed"]     # 150 readings each; speed is None unless the action reads it
    m.history("M3")              # every reading taken on that case, baseline first

Readings are numpy-free lists; wrap them with numpy.array. An action that would exceed the
case's budget is refused and costs nothing.
"""
import json
import socket


class Motors:
    def __init__(self, port, host="127.0.0.1"):
        self.addr = (host, int(port))

    def _ask(self, **q):
        with socket.create_connection(self.addr, timeout=120) as s:
            s.sendall((json.dumps(q) + "\n").encode())
            buf = b""
            while not buf.endswith(b"\n"):
                c = s.recv(1 << 20)
                if not c:
                    break
                buf += c
        out = json.loads(buf.decode())
        if "error" in out:
            raise RuntimeError(out["error"])
        return out["ok"]

    def cases(self):
        return self._ask(op="cases")

    def info(self, case):
        return self._ask(op="info", case=case)

    def run(self, case, action):
        return self._ask(op="run", case=case, action=action)

    def history(self, case):
        return self._ask(op="history", case=case)

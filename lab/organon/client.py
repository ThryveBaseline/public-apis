"""The only door to a served world. Same calls as the bench's lab.

    from client import Lab
    lab = Lab(port)
    man = lab.manual(); lab.reset(); y = lab.step([0.2, 1.0]); lab.logs(); lab.remaining()
"""
import json
import socket


class Lab:
    def __init__(self, port):
        self.port = int(port)

    def _call(self, **req):
        with socket.create_connection(("127.0.0.1", self.port), timeout=60) as s:
            s.sendall((json.dumps(req) + "\n").encode())
            buf = b""
            while not buf.endswith(b"\n"):
                chunk = s.recv(1 << 20)
                if not chunk:
                    break
                buf += chunk
        resp = json.loads(buf.decode())
        if "error" in resp:
            raise RuntimeError(resp["error"])
        return resp["ok"]

    def manual(self):
        return self._call(op="manual")

    def reset(self):
        return self._call(op="reset")

    def step(self, u):
        return self._call(op="step", u=[float(v) for v in u])

    def logs(self):
        return self._call(op="logs")

    def remaining(self):
        return self._call(op="remaining")

"""F-03 worker: run one reader's accepts() over an input file, in its own process.

    python3 -I f03_worker.py <reader_dir> <inputs.jsonl> <out.txt>

One line per input: A (True), R (False), X (raised), N (non-bool return), T (over 2 s).
"""
import base64
import importlib.util
import json
import signal
import sys


class Timeout(Exception):
    pass


def _alarm(*_):
    raise Timeout()


def main():
    rdir, inp, out = sys.argv[1:4]
    sys.path.insert(0, rdir)
    spec = importlib.util.spec_from_file_location("reader_accepts", rdir + "/accepts.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    f = m.accepts
    signal.signal(signal.SIGALRM, _alarm)
    res = []
    for line in open(inp, encoding="utf-8"):
        raw = base64.b64decode(json.loads(line)["b64"])
        signal.setitimer(signal.ITIMER_REAL, 2.0)
        try:
            r = f(raw)
            c = "A" if r is True else "R" if r is False else "N"
        except Timeout:
            c = "T"
        except BaseException:
            c = "X"
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
        res.append(c)
    open(out, "w").write("".join(res))


if __name__ == "__main__":
    main()

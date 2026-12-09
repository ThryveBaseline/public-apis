"""VER-01 shared process-execution ledger (ACE-STD-001, persisted). Codex review, Dec 9, finding 2.

One JSON file in custody counts every process execution of Stage A: arm
invocations (run_arm.py), quality control (qc_ver01.py), the scorer
(score_ver01.py) and builder re-runs. All of them share one ceiling.

Rules:
- A reservation is written to disk *before* anything it covers is launched.
- An open reservation counts in full. If a process is interrupted, its
  reservation stays open, so the attempt is counted conservatively and is
  never lost.
- Closing a reservation records what was actually consumed and releases
  only the unused remainder.
- A reservation that would cross the ceiling is refused, and nothing
  launches.

Writes are atomic (temporary file, then rename) under an exclusive lock.
"""
import contextlib
import fcntl
import json
import os
import pathlib
import time

CEILING = 20000


class CeilingReached(Exception):
    pass


@contextlib.contextmanager
def _locked(path):
    lock = open(str(path) + ".lock", "a+")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield
    finally:
        fcntl.flock(lock, fcntl.LOCK_UN)
        lock.close()


def _load(path):
    if not path.exists():
        return {"resource": "process_executions", "ceiling": CEILING, "entries": []}
    d = json.loads(path.read_text())
    if d.get("ceiling") != CEILING:
        raise SystemExit("ledger ceiling %r differs from the declared %d" % (d.get("ceiling"), CEILING))
    return d


def _save(path, d):
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(d, indent=1))
    os.replace(tmp, path)


def counted(d):
    """Executions counted against the ceiling: consumed by closed entries, reserved by open ones."""
    return sum(e["consumed"] if e["state"] == "closed" else e["reserved"] for e in d["entries"])


class Reservation:
    def __init__(self, path, idx):
        self.path, self.idx = path, idx

    def consume(self, n=1):
        """Record n executions as done. Persisted at once, so a crash after it keeps the count."""
        with _locked(self.path):
            d = _load(self.path)
            e = d["entries"][self.idx]
            if e["state"] != "open":
                raise SystemExit("reservation %d is closed" % self.idx)
            if e["consumed"] + n > e["reserved"]:
                raise SystemExit("reservation %d would exceed what it reserved" % self.idx)
            e["consumed"] += n
            _save(self.path, d)

    def close(self):
        with _locked(self.path):
            d = _load(self.path)
            e = d["entries"][self.idx]
            e["state"], e["closed_at"] = "closed", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            _save(self.path, d)


def reserve(path, n, purpose):
    """Reserve n executions for `purpose`, persisted before return. Raises CeilingReached if it would cross."""
    path = pathlib.Path(path)
    with _locked(path):
        d = _load(path)
        used = counted(d)
        if used + n > d["ceiling"]:
            raise CeilingReached("%s: %d counted + %d requested > ceiling %d" % (purpose, used, n, d["ceiling"]))
        d["entries"].append({"purpose": purpose, "reserved": n, "consumed": 0, "state": "open",
                             "opened_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
        _save(path, d)
        return Reservation(path, len(d["entries"]) - 1)


def receipt(path):
    path = pathlib.Path(path)
    d = _load(path)
    open_ = [e for e in d["entries"] if e["state"] == "open"]
    return {"resource": d["resource"], "ceiling": d["ceiling"], "counted": counted(d),
            "remaining": d["ceiling"] - counted(d), "entries": len(d["entries"]),
            "open_entries_counted_in_full": len(open_)}


class _Uncounted:
    """The one explicit development entry point (Codex, Dec 9 #5). Never a path, so no command line can produce it
    by accident: a campaign tool asks for --ledger, or for --development, which labels its output development_only."""
    def __repr__(self):
        return "UNCOUNTED"


UNCOUNTED = _Uncounted()


@contextlib.contextmanager
def single_execution(path, purpose):
    """For a tool that is itself one process (scorer, quality control): reserve 1 before work, consume, close.
    path is required. Only exec_ledger.UNCOUNTED (tests, development) counts nothing; None is refused."""
    if path is UNCOUNTED:
        yield
        return
    if path is None:
        raise ValueError("no ledger: campaign accounting is mandatory (pass exec_ledger.UNCOUNTED for development)")
    r = reserve(path, 1, purpose)
    r.consume(1)
    try:
        yield
    finally:                                                 # also on sys.exit inside the block
        r.close()

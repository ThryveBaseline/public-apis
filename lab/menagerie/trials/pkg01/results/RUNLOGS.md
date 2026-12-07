# PKG-01 original run logs

These are the logs that `score_pkg.py` wrote during the scoring runs at
2026-12-07T02:46Z, the same runs that produced each arm's `RESULT.json`.
They are committed gzipped and otherwise byte-identical. Codex noted on
PR #1 that being able to regenerate a log is not the same as preserving
the original evidence, so the originals are kept here.

Check performed at commit time: rescoring each original log with
GEN-03's frozen `score.py` and the committed `pkg_findings.json`
reproduces the exposure and FOUND lists recorded in `RESULT.json`.

| Arm | File | Lines | sha256 of the uncompressed log |
|---|---|---|---|
| arm-A | `arm-A/pkg_runs.jsonl.gz` | 2,500 | `0e7720c2a12598f67d9366885c2e5f1a1cc5dd245dff18aa59d2a4d3671c77c0` |
| arm-B | `arm-B/pkg_runs.jsonl.gz` | 2,500 | `3a62649c02e49d67d2e22b1c2f9d324f7144d6c1eec3b64ee4963aaaa68ce3fc` |

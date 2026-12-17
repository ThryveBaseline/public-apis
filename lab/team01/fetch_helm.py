#!/usr/bin/env python3
"""TEAM-01 data step: per-item outcomes from a public HELM release.

Reads only the public bucket crfm-helm-public (no credentials, no model calls).
For every run in the release whose scenario has a 0/1 correctness metric, it
keeps one compact record per (model, item): correct, short answer, runtime,
output tokens.  Raw files are not kept; their sha256 goes into a manifest so
the inputs are pinned.

A run's display_predictions.json is used when it exists.  A few runs do not
have one; for those the same correctness metric is read from
per_instance_stats.json and the answer is recorded as unreadable ("?").

Usage: fetch_helm.py <project> <release> <outdir> [threads]
  e.g. fetch_helm.py lite v1.13.0 /path/outside/the/repo/lite
Model names stay in <outdir>; nothing here writes them into the repository.
"""
import concurrent.futures as cf, hashlib, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

BUCKET = "https://storage.googleapis.com/crfm-helm-public"
# Fixed before any outcome was read: each scenario's main metric, taken from the
# releases' schema.json (metadata).  Scenarios whose main metric is not a
# correctness score (F1, BLEU, rubric scores) are left out.
MAIN = {"commonsense": "exact_match", "mmlu": "exact_match",
        "gsm": "final_number_exact_match", "math": "math_equiv_chain_of_thought",
        "legalbench": "quasi_exact_match", "med_qa": "quasi_exact_match",
        "mmlu_pro": "chain_of_thought_correctness", "gpqa": "chain_of_thought_correctness",
        "omni_math": "omni_math_accuracy"}
DROP_ARGS = re.compile(r",?(model=[^,]+|stop=none|num_output_tokens=\d+)")
BOXED = re.compile(r"\\boxed\{((?:[^{}]|\{[^{}]*\})*)\}")
NUM = re.compile(r"-?\d[\d,]*\.?\d*")


def get(url, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404 or k == tries - 1:       # a missing file is an answer, not a network error
                raise
            time.sleep(2 ** (k + 1))
        except Exception as e:  # network errors only; retried with backoff
            if k == tries - 1:
                raise
            time.sleep(2 ** (k + 1))


def scenario_key(run):
    s = DROP_ARGS.sub("", run)
    return s.replace(":,", ":").rstrip(",").rstrip(":") or s


LETTER = re.compile(r"answer\s*(?:is|:)\s*:?\s*\$?\\?(?:boxed\{|text\{|\()?\s*\(?([A-J])\b", re.I)
COT_CHOICE = ("gpqa", "mmlu_pro")      # multiple choice answered after free reasoning
SOLO = re.compile(r"\(?([A-Ja-j])\)?[.:]?")


def short_answer(text, mapped, prefix=""):
    """A short normalised answer, used only to see whether two members agree."""
    t = (text or "").strip()
    if prefix in COT_CHOICE:
        # A letter or nothing.  Some sources store the text encrypted; a stored
        # placeholder must not pass as an answer, however short it is.
        c = t.replace("*", "")
        m = LETTER.findall(c)
        if m:
            return m[-1].lower()
        solo = SOLO.fullmatch(c)
        return solo.group(1).lower() if solo else "?"
    if len(t) <= 24:
        return t.lower()
    m = BOXED.findall(t)
    if m:
        return re.sub(r"\s+", "", m[-1])[:48]
    tail = t[-200:]
    n = NUM.findall(tail)
    if n:
        return n[-1].replace(",", "").rstrip(".")
    return hashlib.sha256(tail.encode()).hexdigest()[:12]


def from_stats(rows, metric):
    """Rows from per_instance_stats.json: the same metric, runtime and output
    tokens, and no answer text."""
    acc = {}
    for r in rows:
        if r.get("train_trial_index", 0) != 0 or r.get("perturbation"):
            continue
        d = acc.setdefault(r["instance_id"], {})
        for st in r.get("stats", []):
            nm = st.get("name", {})
            if nm.get("perturbation") or not st.get("count"):
                continue
            if nm.get("name") in (metric, "inference_runtime", "num_output_tokens"):
                d[nm["name"]] = st["sum"] / st["count"]
    out = []
    for i, d in acc.items():
        v = d.get(metric)
        if v is None or not (0 <= v <= 1):
            return None
        out.append([i, int(v > 0.5), "?", round(float(d.get("inference_runtime", -1)), 4),
                    int(d.get("num_output_tokens", -1))])
    return out


def one(args):
    project, suite, run = args
    metric = MAIN.get(run.split(":")[0])
    if metric is None:
        return run, None, "main metric is not a correctness score"
    base = f"{BUCKET}/{project}/benchmark_output/runs/{suite}/{urllib.parse.quote(run, safe='')}/"
    source = "display_predictions.json"
    try:
        raw = get(base + source)
    except urllib.error.HTTPError as e:
        if e.code != 404:
            return run, None, "fetch failed: HTTPError"
        source = "per_instance_stats.json"
        try:
            raw = get(base + source)
        except Exception as e2:
            return run, None, f"fetch failed: {type(e2).__name__}"
    except Exception as e:
        return run, None, f"fetch failed: {type(e).__name__}"
    sha = hashlib.sha256(raw).hexdigest()
    try:
        rows = json.loads(raw)
    except Exception:
        return run, None, "not json"
    if source == "per_instance_stats.json":
        out = from_stats(rows, metric)
        if out is None:
            return run, None, f"metric {metric} missing or outside [0,1]"
        return run, {"sha256": sha, "bytes": len(raw), "metric": metric, "rows": out, "source": source}, None
    out = []
    for r in rows:
        if r.get("train_trial_index", 0) != 0 or r.get("perturbation"):
            continue
        st = r.get("stats", {})
        v = st.get(metric)
        if v is None or not (0 <= v <= 1):
            return run, None, f"metric {metric} missing or outside [0,1]"
        # 0/1 metrics pass through; a fractional score (several judges) counts
        # as correct only above one half.
        out.append([r["instance_id"], int(v > 0.5), short_answer(r.get("predicted_text"), r.get("mapped_output"), run.split(":")[0]),
                    round(float(st.get("inference_runtime", -1)), 4), int(st.get("num_output_tokens", -1))])
    return run, {"sha256": sha, "bytes": len(raw), "metric": metric, "rows": out, "source": source}, None


def main():
    project, release, outdir = sys.argv[1:4]
    threads = int(sys.argv[4]) if len(sys.argv) > 4 else 12
    os.makedirs(outdir, exist_ok=True)
    r2s = json.loads(get(f"{BUCKET}/{project}/benchmark_output/releases/{release}/runs_to_run_suites.json"))
    with open(os.path.join(outdir, "runs_to_run_suites.json"), "w") as f:
        json.dump(r2s, f, sort_keys=True)
    jobs = sorted((project, suite, run) for run, suite in r2s.items())
    manifest, skipped, n = {}, {}, 0
    out = open(os.path.join(outdir, "items.jsonl"), "w")
    with cf.ThreadPoolExecutor(threads) as ex:
        for run, rec, err in ex.map(one, jobs):
            n += 1
            if err:
                skipped[run] = err
                continue
            model = re.search(r"model=([^,]+)", run).group(1)
            manifest[run] = {"sha256": rec["sha256"], "bytes": rec["bytes"], "metric": rec["metric"], "n": len(rec["rows"]),
                             "source": rec["source"]}
            out.write(json.dumps({"scenario": scenario_key(run), "model": model, "metric": rec["metric"], "rows": rec["rows"]}) + "\n")
            if n % 200 == 0:
                print(n, "of", len(jobs), "runs", flush=True)
    out.close()
    with open(os.path.join(outdir, "manifest.json"), "w") as f:
        json.dump({"project": project, "release": release, "kept": manifest, "skipped": skipped}, f, sort_keys=True, indent=1)
    reasons = {}
    for v in skipped.values():
        reasons[v] = reasons.get(v, 0) + 1
    print("kept", len(manifest), "skipped", len(skipped), reasons)


if __name__ == "__main__":
    main()

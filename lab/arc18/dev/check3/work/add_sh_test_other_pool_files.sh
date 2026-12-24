#!/bin/bash
# run18.sh itself (a byte-for-byte copy of after/arc18/run18.sh) with stand-ins for the three Python programs it starts,
# to see what the script checks, deletes and appends on a first start and on a start with the word resume.
# usage: bash add_sh_test.sh <audit folder>
B="$1"; S="$B/work/add_tmp/sh"; rm -rf "$S"; mkdir -p "$S/arc18" "$S/arc17" "$S/run"
cp "$B/after/arc18/run18.sh" "$S/arc18/run18.sh"; cmp "$B/after/arc18/run18.sh" "$S/arc18/run18.sh" && echo "run18.sh is the file of after/arc18, byte for byte"
cat > "$S/arc18/planted18.py" <<'PY'
import sys, json
print("planted stand-in"); json.dump({"checks": {"a": True}}, open(sys.argv[1], "w"))
PY
cat > "$S/arc18/pool18.py" <<'PY'
import sys, os, json
part, pool, data, res = sys.argv[1:5]
print(f"pool stand-in, part {part}: pool file {os.path.basename(pool)}; data folder holds {sorted(os.listdir(data))}; results folder holds {sorted(os.listdir(res))}")
open(os.path.join(data, "pkg__Item.csv"), "w").write("x\n"); json.dump({"pool": os.path.basename(pool)}, open(os.path.join(res, "pool.json"), "w"))
PY
cat > "$S/arc18/analyse18.py" <<'PY'
import sys, os, json
print("analysis stand-in: pool files on record", [json.load(open(os.path.join(sys.argv[1], p, "pool.json")))["pool"] for p in ("one", "multi")])
PY
(cd "$S/arc18" && sha256sum run18.sh planted18.py pool18.py analyse18.py > FREEZE.sha256); echo x > "$S/arc17/f.py"; (cd "$S/arc17" && sha256sum f.py > FREEZE.sha256)
cd "$S/run"; for f in p1 p2 q1 q2; do echo "order $f" > $f.csv; done
run() { echo; echo "\$ bash run18.sh $*"; bash "$S/arc18/run18.sh" "$@"; echo "   (exit $?)"; }
show() { for f in run_log.txt freeze_check.txt one_log.txt; do echo "   --- $f"; sed 's/^/   | /' "out/$f" | sed -E 's/[0-9]{4}-[0-9-]+T[0-9:]+Z/<time>/'; done; }
echo; echo "1. a first start"; run p1.csv p2.csv data out; show
echo; echo "2. the same command again, without the fifth word"; run p1.csv p2.csv data out
echo; echo "3. a fifth word that is not resume"; run p1.csv p2.csv data out again
echo; echo "4. resume, with a .part file left in the data folder"; echo cut > data/one/pkg__Other.csv.part; run p1.csv p2.csv data out resume; echo "   .part files left: $(find data -name '*.part' | wc -l)"; show
echo; echo "5. resume with two other pool files"; run q1.csv q2.csv data out resume; sed 's/^/   | /' out/analysis18.txt
echo; echo "6. resume into folders that do not exist"; run p1.csv p2.csv data6 out6 resume; sed 's/^/   | /' out6/run_log.txt | sed -E 's/[0-9]{4}-[0-9-]+T[0-9:]+Z/<time>/'
echo; echo "7. resume after one frozen file was changed"; echo "# changed" >> "$S/arc18/analyse18.py"; run p1.csv p2.csv data out resume; tail -n 6 out/freeze_check.txt | sed 's/^/   | /'
rm -rf "$S"

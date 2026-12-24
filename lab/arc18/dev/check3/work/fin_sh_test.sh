#!/bin/bash
# run18.sh as it will be frozen (a byte-for-byte copy of final/arc18/run18.sh) with stand-ins for the three Python programs:
# what a start with the word resume is refused for. usage: bash fin_sh_test.sh <audit folder>
B="$1"; S="$B/work/fin_tmp/sh"; rm -rf "$S"; mkdir -p "$S/arc18" "$S/arc17" "$S/run"
cp "$B/final/arc18/run18.sh" "$S/arc18/run18.sh"; cmp "$B/final/arc18/run18.sh" "$S/arc18/run18.sh" && echo "run18.sh is the file of final/arc18, byte for byte"
printf 'import sys, json\nprint("planted stand-in"); json.dump({"checks": {"a": True}}, open(sys.argv[1], "w"))\n' > "$S/arc18/planted18.py"
printf 'import sys, os\nprint("pool stand-in, part", sys.argv[1], os.path.basename(sys.argv[2]))\nopen(os.path.join(sys.argv[3], "pkg__Item.csv"), "w").write("x")\n' > "$S/arc18/pool18.py"
printf 'print("analysis stand-in")\n' > "$S/arc18/analyse18.py"
(cd "$S/arc18" && sha256sum run18.sh planted18.py pool18.py analyse18.py > FREEZE.sha256); echo x > "$S/arc17/f.py"; (cd "$S/arc17" && sha256sum f.py > FREEZE.sha256)
cd "$S/run"; echo one > p1.csv; echo two > p2.csv; echo three > q1.csv; cp p1.csv same_as_p1.csv
run() { echo; echo "\$ bash run18.sh $*"; bash "$S/arc18/run18.sh" "$@"; echo "   (exit $?)"; }
echo; echo "1. a first start; run_id.txt has $(bash "$S/arc18/run18.sh" p1.csv p2.csv data out > /dev/null; wc -l < out/run_id.txt) lines; line 2 is the SHA-256 of p1.csv: $([ "$(sed -n 2p out/run_id.txt | cut -c1-64)" = "$(sha256sum < p1.csv | cut -c1-64)" ] && echo yes || echo no); line 4 is that of the data folder's path: $([ "$(sed -n 4p out/run_id.txt | cut -c1-64)" = "$(printf %s "$S/run/data" | sha256sum | cut -c1-64)" ] && echo yes || echo no)"
echo; echo "2. resume, the same command"; run p1.csv p2.csv data out resume; grep -c "start again" out/one_log.txt out/multi_log.txt out/planted_log.txt out/freeze_check.txt | sed 's/^/   lines "start again" in /'
echo; echo "3. resume with another first pool file"; run q1.csv p2.csv data out resume
echo; echo "4. resume with a pool file of another name and the same content"; run same_as_p1.csv p2.csv data out resume
echo; echo "5. resume with another data folder"; run p1.csv p2.csv data_other out resume
echo; echo "6. resume into an output folder that was never started"; run p1.csv p2.csv data out_new resume
echo; echo "7. resume after run_id.txt was taken away"; mv out/run_id.txt out/run_id.away; run p1.csv p2.csv data out resume; mv out/run_id.away out/run_id.txt
echo; echo "8. resume after the freeze list itself changed (a line added to FREEZE.sha256)"; cp "$S/arc18/FREEZE.sha256" "$S/keep"; (cd "$S/arc17" && sha256sum f.py | sed 's#f.py#../arc17/f.py#') >> "$S/arc18/FREEZE.sha256"; run p1.csv p2.csv data out resume; cp "$S/keep" "$S/arc18/FREEZE.sha256"
echo; echo "9. the planted check fails (stand-in exits 1) on a first start: what runs after it"; printf 'import sys\nprint("planted stand-in fails"); sys.exit(1)\n' > "$S/arc18/planted18.py"; (cd "$S/arc18" && sha256sum run18.sh planted18.py pool18.py analyse18.py > FREEZE.sha256); run p1.csv p2.csv data9 out9; echo "   files in the output folder: $(ls out9 | tr '\n' ' ')| in the data folder: $(find data9 -type f | wc -l)"
rm -rf "$B/work/fin_tmp"

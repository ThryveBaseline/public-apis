#!/bin/bash
# Dry run of the rules and analysis scripts before the freeze, on COPIES OF THE 2024 DEVELOPMENT SEASON relabelled as seasons
# 2024, 2025 and 2026, with made-up readers. Nothing here is data of 2025 or 2026, and no reader answered anything.
# Run from the repository root:   bash <this file> <dir of the ARC-20 code> <the 2024 season dir> <an empty work dir>
A=$1; DEV=$2; F=$3; export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
R="python3 -s -B $A/rules20.py"; N="python3 -s -B $A/analyse20.py $F/A $F/B $F/C"
python3 -I -B $A/audit/dry_run_fake.py $DEV $F > /dev/null
# copy B: last year's values of one panel blanked, as the rule for the two US panels blanks them in 2025
python3 -I -c "
import csv, sys
p = sys.argv[1]; rows = list(csv.reader(open(p, newline='')))
for r in rows[1:]: r[3] = ''
csv.writer(open(p, 'w', newline='')).writerows(rows)" $F/B/data/fx__s2024.csv
$R $F/A $F/A/rules.json > $F/A/rules_out.txt; echo "1. copy A (2024), no earlier table needed: exit $?"
$R $F/B $F/B/rules.json > /dev/null 2> $F/e1.txt; echo "2. copy B without an earlier table: exit $? : $(cat $F/e1.txt)"
$R $F/C $F/C/rules.json $F/A/rules.json > /dev/null 2> $F/e2.txt; echo "3. copy C given the table of two seasons back: exit $? : $(cat $F/e2.txt)"
$R $F/B $F/B/rules.json $F/A/rules.json > $F/B/rules_out.txt; echo "4. copy B with copy A's table: exit $?"
$R $F/C $F/C/rules.json $F/B/rules.json > $F/C/rules_out.txt; echo "5. copy C with copy B's table: exit $?"
python3 -I -c "
import json, sys
a = {r['panel']: r for r in json.load(open(sys.argv[1]))}; b = {r['panel']: r for r in json.load(open(sys.argv[2]))}; c = {r['panel']: r for r in json.load(open(sys.argv[3]))}
x = b['fx']['adv']; print('6. copy B, the panel without last year: NAIVE', repr(x['NAIVE']), 'SEASONAL', repr(x['SEASONAL']), 'equal:', x['NAIVE'] == x['SEASONAL'], '; FIXED %.3f' % x['FIXED'])
print('   copy C, the same panel: LASTWIN took', c['fx']['took']['LASTWIN'], '(%.3f);' % c['fx']['adv']['LASTWIN'], 'NAIVE %.3f, SEASONAL %.3f' % (c['fx']['adv']['NAIVE'], c['fx']['adv']['SEASONAL']))
same = [p for p in b if p != 'fx']
print('7. on the', len(same), 'panels that are plain copies: LASTWIN in B equals the best of NAIVE, SEASONAL, FIXED of A:', all(abs(b[p]['adv']['LASTWIN'] - max(a[p]['adv'][k] for k in ('NAIVE', 'SEASONAL', 'FIXED'))) < 1e-12 for p in same),
      '; LASTALL in B equals the best answer of A:', all(abs(b[p]['adv']['LASTALL'] - a[p]['adv']['BESTALL']) < 1e-12 for p in same), '; ROLL the same in A and B:', all(a[p]['took']['ROLL'] == b[p]['took']['ROLL'] for p in same))
" $F/A/rules.json $F/B/rules.json $F/C/rules.json
$N > $F/out.txt 2> $F/err.txt; echo "8. analysis of the three copies: exit $?, bytes on stderr $(wc -c < $F/err.txt)"; grep "same sign" $F/out.txt
grep -h "V1\. \|V2\. \|V3\. \|is above .* rules" $F/out.txt | tail -n 10
ARC20_DROP_READERS="2024:K9" $N > /dev/null 2> $F/e3.txt; echo "9. asked to leave out a reader that does not exist: exit $? : $(cat $F/e3.txt)"
ARC20_DROP_READERS="2024:K1, 2024:K2" $N > $F/o4.txt 2> $F/e4.txt; echo "10. a blank after the comma: exit $? : $(grep -m1 'LEFT OUT' $F/o4.txt)"
ARC20_DROP_PANELS="2024:fxx" $N > /dev/null 2> $F/e5.txt; echo "11. a panel that does not exist: exit $? : $(cat $F/e5.txt)"
ARC20_DROP_PANELS="fx" $N > /dev/null 2> $F/e6.txt; echo "12. an entry without a year: exit $? : $(cat $F/e6.txt)"
ARC20_DROP_PANELS="2026:fx,2026:ghcn" ARC20_DROP_READERS="2026:N2" $N > $F/o7.txt 2> $F/e7.txt; echo "13. well-formed entries: exit $? : $(grep 'LEFT OUT' $F/o7.txt)"; grep -c "season 2026: 18 panels" $F/o7.txt
mkdir -p $F/D; cp -r $F/A/. $F/D/; rm -f $F/D/rules.json
python3 -I -c "
import json, sys
p = sys.argv[1]; j = json.load(open(p))
for l in j['laws']:
    if l['family'] == 'line': l['rmse'] = None
json.dump(j, open(p, 'w'), indent=1)" $F/D/ceiling/fx__s2024.json
$R $F/D $F/D/rules.json > $F/D/rules_out.txt 2> $F/e8.txt; echo "14. the line made to fail on one panel: exit $?, bytes on stderr $(wc -c < $F/e8.txt): $(sed -n '2p' $F/D/rules_out.txt)"

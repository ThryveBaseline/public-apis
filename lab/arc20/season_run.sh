#!/bin/bash
# One season, in two stages. Run from the repository root. A stage stops at its first failed step, and refuses to
# write into outputs that already exist (delete them first, by hand, so that nothing stale is reused).
#   bash <this file> panels <raw dir> <season dir> <year>
#       builds the panel files, the descriptions and the readers' window files. Computes no error of any rule.
#   bash <this file> rules <season dir> <workers> [the rules json of the season one year earlier]
#       every answer of the menu and every rule against SMOOTH. Run only after the readers' answers are committed.
#       For a season after 2024 the earlier season's rules json is required (the rule LASTWIN reads it).
STAGE=$1; A=$(dirname $0); P=lab/arc19/pilot
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
step() { name=$1; shift; "$@" >> $LOG 2>&1; rc=$?; echo "$name exit $rc" >> $LOG; if [ $rc -ne 0 ]; then echo "STOPPED at $name; $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> $LOG; echo "stopped at $name (exit $rc)"; exit 1; fi; }
if [ "$STAGE" = "panels" ]; then
  RAW=$2; D=$3; Y=$4
  if [ -e $D/data ] || [ -e $D/windows ] || [ -e $D/descriptions ]; then echo "$D already holds panel outputs"; exit 2; fi
  mkdir -p $D; LOG=$D/panels_log.txt; echo "season $Y; panels start $(date -u +%Y-%m-%dT%H:%M:%SZ)" > $LOG
  step build python3 -I -B $A/build20.py $RAW $D $Y
  step describe python3 -I -B $A/describe20.py $D
  step windows python3 -s -B $P/tools/windows.py lab $D $D/data $D/windows
  echo "panels end $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> $LOG
elif [ "$STAGE" = "rules" ]; then
  D=$2; W=${3:-4}; LAST=$4
  if [ -e $D/ceiling ] || [ -e $D/forward ] || [ -e $D/rules.json ]; then echo "$D already holds rule outputs"; exit 2; fi
  Y=$(python3 -I -c "import json, sys; print(json.load(open(sys.argv[1]))['season'])" $D/pool.json) || { echo "cannot read $D/pool.json"; exit 2; }
  if [ "$Y" -gt 2024 ] && [ -z "$LAST" ]; then echo "season $Y needs the rules json of season $((Y - 1)) as the last argument"; exit 2; fi
  if [ -n "$LAST" ] && [ ! -f "$LAST" ]; then echo "no such file: $LAST"; exit 2; fi
  LOG=$D/rules_log.txt; echo "rules start $(date -u +%Y-%m-%dT%H:%M:%SZ); earlier season's table: ${LAST:-none}" > $LOG
  step ceiling python3 -s -B $A/ceiling20.py lab $D $D/data $D/ceiling $W
  step forward python3 -s -B $P/posthoc2/forward19.py lab $D $D/data $D/forward $W
  python3 -s -B $A/rules20.py $D $D/rules.json $LAST > $D/rules_out.txt 2>> $LOG; rc=$?; echo "rules exit $rc; end $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> $LOG
  if [ $rc -ne 0 ]; then echo "stopped at rules (exit $rc)"; exit 1; fi
else
  echo "first argument: panels or rules"; exit 2
fi

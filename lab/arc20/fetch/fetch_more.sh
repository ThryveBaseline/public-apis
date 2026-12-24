#!/bin/bash
RAW=$1; F="bash $(dirname $0)/fetch.sh $RAW"   # as run on 2026-12-24, with the folder now an argument
for id in $(python3 -I -c "import json,sys; print(' '.join(s['id'] for s in json.load(open(sys.argv[1]))))" $RAW/ghcn_meta/picked.json); do
  $F ghcn $id.csv https://noaa-ghcn-pds.s3.amazonaws.com/csv/by_station/$id.csv
done
for p in $(python3 -I -c "import json,sys; print(' '.join(x['name'] for x in json.load(open(sys.argv[1]))['packages'][:60]))" $RAW/packagist_meta/popular.json); do
  fn=$(echo $p | tr '/' '~')
  for y in 2023 2024 2025 2026; do
    from=$(python3 -I -c "import datetime,sys; print(datetime.date.fromisocalendar(int(sys.argv[1]),32,1))" $y); to=$(python3 -I -c "import datetime,sys; print(datetime.date.fromisocalendar(int(sys.argv[1]),49,7))" $y)
    $F packagist "$fn~$y.json" "https://packagist.org/packages/$p/stats/all.json?average=weekly&from=$from&to=$to"; sleep 0.4
  done
done
for y in 2023 2024 2025 2026; do for m in 08 09 10 11; do
  $F citibike_jc $y$m.zip https://s3.amazonaws.com/tripdata/JC-$y$m-citibike-tripdata.csv.zip
  [ "$(tail -n 1 $RAW/FETCH.tsv | cut -f2)" = "200" ] || $F citibike_jc $y$m.zip https://s3.amazonaws.com/tripdata/JC-$y$m-citibike-tripdata.zip
done; done
echo done2 >> $RAW/FETCH.tsv

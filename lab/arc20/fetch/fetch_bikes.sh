#!/bin/bash
# the three further bike-share systems: the key for each month is read from the bucket's own listing
RAW=$1; F="bash $(dirname $0)/fetch.sh $RAW"   # as run on 2026-12-24, with the folder now an argument
for sys in "divvy https://divvy-tripdata.s3.amazonaws.com" "baywheels https://s3.amazonaws.com/baywheels-data" "bluebikes https://s3.amazonaws.com/hubway-data"; do
  set -- $sys; name=$1; base=$2; mkdir -p $RAW/${name}_meta
  curl -s -A "research-client" -o $RAW/${name}_meta/listing.xml --max-time 60 "$base?list-type=2&max-keys=1000"
  for y in 2023 2024 2025 2026; do for m in 08 09 10 11; do
    key=$(python3 -I -c "
import re,sys
s=open(sys.argv[1],errors='replace').read(); ks=[k for k in re.findall(r'<Key>([^<]+)</Key>',s) if re.match(r'^'+sys.argv[2]+r'-[a-z]+-tripdata(\.csv)?\.zip$',k)]
print(ks[0] if ks else '')" $RAW/${name}_meta/listing.xml $y$m)
    [ -n "$key" ] && $F $name $y$m.zip "$base/$key" || printf '%s\tNOKEY\n' "$name/$y$m" >> $RAW/FETCH.tsv
  done; done
done
echo done3 >> $RAW/FETCH.tsv

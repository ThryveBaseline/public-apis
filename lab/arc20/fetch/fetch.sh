#!/bin/bash
# fetch one file into its own folder and record url, status, size, hash and time:  fetch.sh <raw dir> <name> <file name> <url>
RAW=$1; name=$2; fn=$3; url=$4; mkdir -p "$RAW/$name"
for t in 1 2 3; do
  code=$(curl -s -L -A "research-client" -o "$RAW/$name/$fn" -w '%{http_code}' --max-time 900 "$url"); [ "$code" = "200" ] && break; sleep $((t * 4))
done
printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$name/$fn" "$code" "$(stat -c %s "$RAW/$name/$fn" 2>/dev/null)" "$(sha256sum "$RAW/$name/$fn" 2>/dev/null | cut -c1-64)" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$url" >> "$RAW/FETCH.tsv"

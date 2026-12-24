# How the raw files were fetched

Run once on 2026-12-24, 10:12 to 10:28 UTC, in this order: `fetch_all.sh <raw dir>`; `pick_stations.py
<raw dir>/ghcn_meta/ghcnd-stations.txt <raw dir>/ghcn_meta/picked.json`; `fetch_more.sh <raw dir>`;
`fetch_bikes.sh <raw dir>`; then by hand, with `fetch.sh`, one bike-share month that the listing names as a bare
`.csv` (`bluebikes/202609.csv`) and the job-postings files (`jobs/`, `jobs_country/`). `../FETCH.tsv` is the log
those scripts wrote: file, HTTP status, bytes, SHA-256, time, address. The raw files (about 1.8 GB) are not in the
repository; the log's hashes identify them. Lines with status 404 are first attempts at an address that a
second line then fetched under another name; `NOKEY` marks the month fetched by hand; one fetched file
(`rki_grippeweb`) is used by no panel.

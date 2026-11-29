# Do Paris transit strikes measurably change PM2.5? A pre-registered matched-day natural experiment

**Author persona**: open-data-experimentalist (`lab/new-specialists/open-data-experimentalist.md`)
**Status**: PRE-REGISTERED DESIGN — frozen before any outcome data is examined.
**Date frozen**: 2026-11-29

> **Execution note (stated plainly)**: this sandbox has no internet egress, so every API
> call below is *designed and syntax-checked but not executed*. This document is the
> pre-registration: the protocol, endpoints, matching rule, test, threshold and stopping
> rule are frozen here, before collection. The appendix script compiles
> (`python3 -m py_compile` passes) and is ready to run verbatim on any connected machine.
> The two "live qualification" columns in the instrument sheet are marked **[to verify
> on first connected run]** — the protocol *requires* completing them before collection,
> and aborting any instrument that fails qualification.

---

## 1. Protocol document

### 1.1 Question, hypotheses, and one primary metric

**Question**: On days when the Paris Métro/RER network is on major strike, is city-wide
PM2.5 different from carefully matched ordinary weekdays?

- **H1 (as posed by the task)**: 24h mean PM2.5 across the frozen Paris station panel is
  *lower* on major transit-strike days than on matched control weekdays ("air improves").
- **H0**: no difference in 24h mean PM2.5 between strike days and matched controls.

**Prior-evidence grounding (declared before data)**: the published literature points the
*opposite* way from the folk hypothesis H1. Bauernschuster, Hener & Rainer (2017, *AEJ:
Economic Policy*), using German public-transit strikes, found particulate pollution
*increased* (~14% PM10) on strike days — commuters substitute cars for trains, and the
foregone transit ridership outweighs any reduction in bus traffic. Anderson (2014, *AER*)
found the 2003 Los Angeles transit strike sharply increased highway congestion.
Because the a-priori directional expectations conflict, the primary test is **two-sided**.
Either sign is a finding; a tight null is also a finding.

**Single pre-specified primary metric** (there is exactly one; everything else is
secondary): **Δlog-PM2.5** = mean over strike days of
`log(cityPM25_strike) − log(cityPM25_matched_controls)`,
where `cityPM25_d` = unweighted mean of the 24h (local-midnight-to-midnight,
Europe/Paris) PM2.5 averages across the **frozen station panel** (§3.2) on day *d*,
requiring ≥18 of 24 hourly values per station-day and ≥75% of panel stations reporting.
Log scale because daily PM2.5 is right-skewed; Δlog ≈ percent difference.

**Minimum effect of interest**: |Δ| = 10% (≈1.2 µg/m³ at a Paris baseline of ~12 µg/m³).
Smaller true effects are declared below our detection floor, not "absent".

**Causal humility clause (binding)**: strikes are not randomized; strike days may differ
from control days in unmeasured ways (telework surges, school closures, demonstrations
that co-occur with strikes). The write-up may conclude "strike days are *associated*
with X% higher/lower PM2.5 after matching on weather and calendar" — never "strikes
*cause* X" from this design alone.

### 1.2 City choice: Paris, France — justification

| Criterion | Paris |
|---|---|
| Strike frequency (statistical power) | French national strike culture delivers 5–15 major RATP/SNCF strike days per year — the highest base rate of any city with reference-grade open AQ data; e.g. the Dec 2019–Jan 2020 pension-reform strike and the March 2023 pension strikes. |
| Transit mode share (dose) | ~60%+ of motorized trips in Paris proper use public transit, so removing it is a large perturbation — the "treatment dose" is bigger than in car-centric cities. |
| Instrument coverage | Airparif operates a dense reference-grade monitor network; its stations flow into **OpenAQ**, which the catalog lists with a free key. Historical daily aggregates reach back years. |
| Strike documentation | French law requires a *préavis de grève* (advance strike notice) and RATP publishes service-level forecasts; strikes are therefore datable to the day from official and press sources — crisp treatment timing. |
| Confound tractability | Flat terrain, no single dominant industrial source inside the city; weather (esp. wind and boundary-layer ventilation) is the main driver and is available as a covariate from **Open-Meteo**. |

### 1.3 Design: matched-day comparison (paired), with DiD sensitivity check

Chosen per the persona hierarchy *paired comparison > before/after > correlation*:

1. **Treatment days**: every "major strike day" in the study window (§1.5) per the frozen
   roster rule (§3.3). Consecutive strike days collapse into one episode; the primary
   analysis uses episode-mean PM2.5 to avoid pseudo-replication of multi-week strikes.
2. **Controls**: for each strike episode, up to 4 non-strike weekdays matched by the
   rule in §1.4.
3. **Primary contrast**: paired difference in log city PM2.5 (strike episode vs. mean of
   its matched controls).
4. **Sensitivity (secondary, pre-declared, not a second primary)**: a
   difference-in-differences using hourly shape — strike vs. control days, rush hours
   (07–10, 17–20 local) vs. overnight (01–04). Traffic-driven effects should concentrate
   in rush hours; a "difference" that is flat across the diurnal cycle suggests a
   regional air-mass confound that matching missed.

### 1.4 Matching rule for control days (frozen)

A candidate control day for strike episode *E* must satisfy **all** eligibility filters,
then the 4 nearest by weather distance are kept:

- **Eligibility**: same weekday-type as the strike day (Mon–Fri only; if the episode
  spans several weekdays, match the episode's modal weekday); within ±21 calendar days
  of *E* in the **same year or ±1 year** (pins season and fleet/regulatory era); not
  itself a strike day, not adjacent (±1 day) to any strike day; not a French public
  holiday, not inside Paris (Zone C) school-vacation periods; not in the COVID exclusion
  window (§1.5).
- **Weather distance** (Mahalanobis, computed from Open-Meteo daily covariates over all
  eligible days): daily mean temperature, max 10m wind speed, dominant wind direction
  (as sin/cos pair), precipitation sum, mean surface pressure, shortwave radiation sum.
  Keep the 4 nearest eligible days; if fewer than 2 eligible controls exist within the
  caliper (distance ≤ 2.0), the episode is dropped and the drop is reported.

### 1.5 Study window

**2022-01-01 → 2025-10-31** (≈46 months). 2020–2021 are excluded entirely (COVID mobility
collapse makes "ordinary weekday" undefined). The window is extendable backward to
2017–2019 *only* if the power check on the realized strike count demands it, decided
before unblinding outcomes (the strike roster and station completeness may be inspected;
PM2.5 values on strike/control days may not).

### 1.6 Confound table (confound → design-level mitigation, not disclaimers)

| # | Confound | Why it bites | Design-level mitigation |
|---|---|---|---|
| 1 | **Weather / ventilation** (wind, rain washout, inversions) | Dominant driver of daily PM2.5; a calm anticyclone on a strike day fakes a huge "effect" | Mahalanobis matching on 6 Open-Meteo covariates (§1.4) **plus** post-match covariate-balance check; residual adjustment via regression on the same covariates as sensitivity |
| 2 | **Seasonality** (winter heating PM, summer photochemistry) | Strikes cluster in winter (e.g. December pension strikes); winter has higher baseline PM2.5 | Controls constrained to ±21 days, same season, same or adjacent year |
| 3 | **Weekday / holiday travel rhythm** | Weekend & holiday traffic differs by design; strike days are workdays | Exact weekday-type match; public holidays and school vacations excluded from both arms |
| 4 | **Regional/transboundary air mass** (PM2.5 is partly imported, e.g. NE continental flow) | City-wide PM2.5 can be set 500 km away, swamping local traffic signal | Wind-direction term in the match; diurnal DiD (§1.3.4) isolates the rush-hour local component; CAMS-modelled regional background (Open-Meteo AQ endpoint) as a declared secondary covariate |
| 5 | **Sensor siting & station churn** (traffic vs. background stations; stations appearing/disappearing) | A panel that drifts toward traffic stations fabricates trends | Station panel frozen *before* collection from one locations query (reference-grade `monitor=true` only); station-days <75% hourly coverage dropped; panel-day <75% station coverage dropped |
| 6 | **API backfill/revision** (OpenAQ re-ingests; values can change) | Re-running later silently changes the dataset | Raw JSON responses snapshotted to disk with SHA-256 checksums at collection time; analysis runs only on the snapshot |
| 7 | **Strike-day behavioral co-shifts** (telework, cancelled school, demonstrations) | Changes emissions through channels other than mode substitution | Cannot be removed by matching — *declared as an interpretation limit*: the estimand is the total strike-day effect, not the pure mode-substitution effect |

### 1.7 Power / feasibility sketch (cadence × history × rate limits)

- **Expected treatment N**: Paris averaged roughly 6–12 major transit-strike days/year in
  recent years; after collapsing consecutive days into episodes, the 46-month window
  should yield **n ≈ 20–30 strike episodes** (the realized n comes from the roster and
  is reported whatever it is).
- **Outcome variability**: Paris urban-background daily PM2.5 ≈ 10–14 µg/m³ with daily
  SD ≈ 7–9 µg/m³ (right-skewed); on the log scale, SD(log daily PM2.5) ≈ 0.45–0.55.
  Matching on weather + season + weekday is the whole point: weather regression models
  routinely explain 50–70% of daily log-PM variance, so the **paired** difference SD is
  plausibly σ_pair ≈ 0.30 (conservative) down to 0.22 (optimistic).
- **MDE at 80% power, α = 0.05 two-sided, paired t**: MDE ≈ 2.83 × σ_pair/√n.
  - n = 20, σ_pair = 0.30 → MDE ≈ 0.19 log-points (≈ 21%) — underpowered for 10%.
  - n = 30, σ_pair = 0.30 → MDE ≈ 0.155 (≈ 17%).
  - n = 30, σ_pair = 0.22 → MDE ≈ 0.114 (≈ 12%) — near the 10% minimum effect of interest.
  - n = 60 (window extended to 2017–2019), σ_pair = 0.22 → MDE ≈ 0.080 (≈ 8%) — adequate.
- **Feasibility verdict (honest)**: the base window is powered for effects ≈12–17%, close
  to but not comfortably below the 14% found in the German strike literature. The
  pre-declared remedy (§1.5) is to extend backward to 2017–2019 before unblinding if the
  roster yields n < 30 episodes — *shrinking the question's uncertainty by adding
  history, never shrinking the rigor*.
- **API budget**: ~15 stations × ~46 months of daily aggregates ≈ 60 paginated OpenAQ
  requests + 2 Open-Meteo requests. At OpenAQ's free-tier limit (60 req/min; script
  sleeps 1.2 s/request) the full pull takes **under 5 minutes**. Zero cost. Open-Meteo's
  non-commercial free tier (10,000 calls/day) is touched twice.

### 1.8 Stopping rule and peeking policy (frozen)

- Collection runs **once**, over the fixed window, after the strike roster is frozen.
  No sequential looks at outcomes, no optional stopping.
- The only permitted pre-unblinding action: extending the window per §1.5 based on
  roster size and station completeness alone.
- The analysis script runs exactly the §5 plan. Any additional analysis is labeled
  **exploratory** in the report, full stop.

---

## 2. Instrument sheet (from `/home/user/public-apis/README.md` catalog)

All three instruments are free for this sample size. Catalog rows cited verbatim
(Auth / HTTPS / CORS as listed). Live-qualification fields marked
**[to verify on first connected run]** per the execution note.

### 2.1 OpenAQ — primary PM2.5 instrument

| Field | Value |
|---|---|
| Catalog entry | `README.md` → Environment: **OpenAQ** — "Open air quality data" — Auth `apiKey` / HTTPS Yes / CORS Unknown |
| Base URL | `https://api.openaq.org/v3` |
| Auth | Free API key (register at explore.openaq.org), sent as `X-API-Key` header — no paid tier needed for this sample |
| Example request (stations) | `curl -H "X-API-Key: $OPENAQ_API_KEY" "https://api.openaq.org/v3/locations?bbox=2.2241,48.8156,2.4699,48.9022&parameters_id=2&monitor=true&limit=100"` |
| Example request (daily PM2.5) | `curl -H "X-API-Key: $OPENAQ_API_KEY" "https://api.openaq.org/v3/sensors/{sensor_id}/days?datetime_from=2022-01-01&datetime_to=2025-10-31&limit=365"` |
| Cadence / units | Hourly source data, server-side daily aggregates; µg/m³ |
| Rate limit | Documented free tier ~60 req/min **[to verify on first connected run]** |
| Historical depth for Paris | Airparif in OpenAQ spans the study window **[to verify on first connected run — qualification gate: if daily coverage <90% for the window, extend window or abort]** |
| Known quirks | v2 retired → use v3; mixes reference monitors and low-cost sensors (mitigated by `monitor=true`); backfills happen (mitigated by snapshot+checksum, confound #6) |

### 2.2 Open-Meteo — weather covariates + CAMS cross-check

| Field | Value |
|---|---|
| Catalog entry | `README.md` → Weather: **Open-Meteo** — "Global weather forecast API for non-commercial use" — Auth **No** / HTTPS Yes / CORS **Yes** |
| Endpoints used | Historical archive: `https://archive-api.open-meteo.com/v1/archive` (ERA5-based reanalysis, 1940→); Air quality: `https://air-quality-api.open-meteo.com/v1/air-quality` (CAMS Europe, modelled PM2.5) |
| Auth | None (free, non-commercial) |
| Example request (weather) | `curl "https://archive-api.open-meteo.com/v1/archive?latitude=48.8566&longitude=2.3522&start_date=2022-01-01&end_date=2025-10-31&daily=temperature_2m_mean,precipitation_sum,wind_speed_10m_max,wind_direction_10m_dominant,surface_pressure_mean,shortwave_radiation_sum&timezone=Europe%2FParis"` |
| Example request (CAMS PM2.5) | `curl "https://air-quality-api.open-meteo.com/v1/air-quality?latitude=48.8566&longitude=2.3522&start_date=2022-01-01&end_date=2025-10-31&hourly=pm2_5&timezone=Europe%2FParis"` |
| Cadence / units | Daily aggregates (archive) and hourly (AQ); SI units, µg/m³ for PM2.5 |
| Rate limit | Free tier ~10,000 calls/day — this protocol uses 2 |
| Role | (a) the six matching covariates of §1.4; (b) CAMS modelled PM2.5 as the **data-quality spot check** against OpenAQ (Spearman ρ of daily series; qualification gate ρ ≥ 0.7 **[to verify on first connected run]**) and as the regional-background covariate (confound #4). Modelled data never substitutes for the measured primary outcome. |
| Known quirks | Reanalysis grid cell ≠ street level (fine for covariates); timezone parameter must be set or days split at UTC midnight (timezone trap, handled in script) |

### 2.3 Strike-day roster — Open Government France (+ news corroboration)

There is no "strike API". The roster is a **manually compiled, two-source-corroborated
input file** (`strikes.csv`), frozen before any PM2.5 value is examined — treated as an
instrument with its own qualification rule.

| Field | Value |
|---|---|
| Catalog entry (primary) | `README.md` → Government: **Open Government, France** (data.gouv.fr) — "French Government Open Data" — Auth `apiKey` / HTTPS Yes / CORS Unknown. Hosts RATP/ÎdF Mobilités service and traffic datasets usable to confirm strike-day service reductions. Example: `curl "https://www.data.gouv.fr/api/1/datasets/?q=greve+ratp"` (dataset search; read access works without key on the public search endpoint **[to verify on first connected run]**) |
| Catalog entry (corroboration) | `README.md` → News: **GNews** — "Search for news from various sources" — Auth `apiKey` / HTTPS Yes / CORS Yes. Free tier (~100 req/day) suffices to date-confirm each candidate strike. Example: `curl "https://gnews.io/api/v4/search?q=gr%C3%A8ve%20RATP%20m%C3%A9tro&from=2023-03-06T00:00:00Z&to=2023-03-08T23:59:59Z&lang=fr&token=$GNEWS_KEY"` |
| Catalog entry (context) | `README.md` → Transportation: **Transport for Paris, France** (RATP Open Data) — Auth No / HTTPS **No** / CORS Unknown — context only; its HTTPS=No listing disqualifies it as a primary instrument under this protocol's hygiene rule |
| Frozen inclusion rule | A date enters the roster as a **major strike day** iff (a) a national or RATP-specific *préavis de grève* covered the Métro/RER network that day, (b) contemporaneous reporting or official service bulletins document ≤50% of normal Métro service, and (c) two independent sources corroborate. Partial/minor strikes (single line, >50% service) are logged but excluded from the primary analysis (pre-declared secondary: dose-response across service levels). |
| Known quirks | News-search free tiers limit historical range — roster building leans on data.gouv.fr datasets and archived official bulletins, with news APIs for date confirmation; every roster row carries its two source URLs so a stranger can audit it |

---

## 3. Collection plan

1. **Freeze roster** (`strikes.csv`: date, episode_id, service_level, source_url_1,
   source_url_2) per §2.3 — before any PM2.5 download.
2. **Freeze station panel**: run the §2.1 locations query once; keep reference-grade
   PM2.5 monitors inside the Paris bbox; write `stations.csv`; freeze.
3. **One-shot pull** with the appendix script (cron not required — historical window):
   daily PM2.5 per sensor, daily weather, hourly CAMS. Raw JSON snapshots + SHA-256
   checksums stored beside the tidy CSVs.
4. **Tidy data schema** (one row per station-day): `date, sensor_id, location_id,
   pm25_ugm3, n_hours, temperature_2m_mean, precipitation_sum, wind_speed_10m_max,
   wind_dir_sin, wind_dir_cos, surface_pressure_mean, shortwave_radiation_sum,
   cams_pm25_daily, is_strike, episode_id, is_holiday, is_school_vacation, weekday`.

## 4. Analysis plan (frozen; effect size + CI before p-value)

1. Build city-day series per §1.1 completeness rules; qualification gates (§2) checked
   and reported.
2. Match per §1.4; report covariate balance (standardized mean differences; all |SMD|
   < 0.25 required, else widen controls to 6 per episode and re-report).
3. **Primary**: paired mean Δlog-PM2.5 (strike episode − mean of matched controls) with
   **95% CI** (t-based; BCa bootstrap over episodes as robustness), *then* the paired
   two-sided t-test p-value at α = 0.05. Wilcoxon signed-rank as distributional
   sensitivity.
4. **Secondary (pre-declared, labeled as such)**: (a) diurnal DiD per §1.3.4;
   (b) regression adjustment adding the §1.4 covariates + CAMS background to the matched
   sample; (c) dose-response across logged service levels; (d) NO₂ as a traffic-specific
   tracer *if* the frozen station panel reports it (decided at panel freeze, not after).
5. **Results template** (the report must fill every row, in this order):

   | Field | Entry |
   |---|---|
   | Effect size | Δlog-PM2.5 = ____ (≈ ____ % change; ≈ ____ µg/m³ at baseline) |
   | 95% CI | [____, ____] |
   | p-value (two-sided, paired t) | ____ |
   | n episodes / n control days | ____ / ____ |
   | Covariate balance (max \|SMD\|) | ____ |
   | Verdict (one of) | association detected (sign + magnitude) / **inconclusive** (CI spans ±MDE) / null within MDE |
   | Limitations | mandatory free text — must address confound #7 and the observational nature of the design |

   An "inconclusive" verdict is a legitimate, publishable outcome of this protocol.

## 5. Limitations (declared up front)

- **Observational**: matching removes measured confounds only; telework and school
  responses to strikes (confound #7) are inseparable from mode substitution → the
  estimand is the *total strike-day association*, and no causal language beyond that
  is licensed.
- **One city**: Paris's high transit share means any effect is an upper-bound setting;
  generalization to car-centric cities is not claimed.
- **Episode collapsing** costs power during long strikes but prevents pseudo-replication;
  the per-day analysis is exploratory only.
- **Roster subjectivity**: "major strike" requires judgment; the two-source rule and
  published per-row sources make it auditable, not infallible.
- **Instrument qualification incomplete** until the **[to verify]** gates pass on a
  connected machine; the protocol aborts (not improvises) if they fail.

## 6. Replication kit ($0)

- This document (the frozen protocol).
- `collect.py` (Appendix A) — Python 3.9+ stdlib only; `--dry-run` prints every request
  without network access.
- Free OpenAQ key (and optional GNews key for roster verification); Open-Meteo needs none.
- `strikes.csv` with per-row source URLs, so any stranger can re-derive the roster.
- Analysis is a paired t-test + bootstrap — runnable in stdlib `statistics`/`random` or
  any free stats package. Publish results back via a PR to this `lab/experiments/` folder.

---

## Appendix A — collection script (syntax-checked: `python3 -m py_compile` ✒ passed; not executed against the network in this sandbox)

```python
#!/usr/bin/env python3
"""
collect.py -- pre-registered data collection for the Paris transit-strike / PM2.5 study.

Python 3.9+ standard library ONLY (urllib, json, csv, argparse, time, os).
No third-party packages. Runs for $0.

Instruments (see design doc instrument sheet):
  1. OpenAQ v3            https://api.openaq.org   (free apiKey via X-API-Key header)
  2. Open-Meteo archive   https://archive-api.open-meteo.com      (no auth)
  3. Open-Meteo air qual. https://air-quality-api.open-meteo.com  (no auth, CAMS cross-check)

Usage:
  export OPENAQ_API_KEY=...       # free key from explore.openaq.org
  python3 collect.py --dry-run    # print every request URL, make NO network calls
  python3 collect.py --out data/  # actually collect (not run in the sandbox)

The strike-day roster (strikes.csv) is compiled manually per the protocol's
two-source corroboration rule and is an INPUT to this script, not an output.
"""

import argparse
import csv
import json
import os
import sys
import time
import urllib.parse
import urllib.request

# ---------------------------------------------------------------- frozen config
# Pre-registered: station panel is frozen before analysis. These are OpenAQ
# *location* IDs for Airparif reference stations inside Paris city limits
# (urban background + traffic, PM2.5). Fill from a single locations query,
# then freeze; stations added later are ignored.
PARIS_BBOX = (2.2241, 48.8156, 2.4699, 48.9022)  # lon_min, lat_min, lon_max, lat_max
PARIS_CENTER = (48.8566, 2.3522)                 # lat, lon for Open-Meteo
STUDY_START = "2022-01-01"
STUDY_END = "2025-10-31"

OPENAQ_BASE = "https://api.openaq.org/v3"
OM_ARCHIVE_BASE = "https://archive-api.open-meteo.com/v1/archive"
OM_AQ_BASE = "https://air-quality-api.open-meteo.com/v1/air-quality"

RATE_SLEEP_S = 1.2  # stay far under OpenAQ free-tier 60 req/min


def http_get_json(url, headers=None, dry_run=False):
    """GET url, parse JSON. In dry-run mode, print the request and return None."""
    if dry_run:
        print("DRY-RUN GET %s" % url)
        if headers:
            print("         headers: %s" % ", ".join(sorted(headers)))
        return None
    req = urllib.request.Request(url, headers=headers or {})
    req.add_header("User-Agent", "pm25-strike-protocol/1.0 (open replication kit)")
    with urllib.request.urlopen(req, timeout=60) as resp:
        body = resp.read().decode("utf-8")
    time.sleep(RATE_SLEEP_S)
    return json.loads(body)


def openaq_headers():
    key = os.environ.get("OPENAQ_API_KEY", "")
    if not key:
        sys.stderr.write("WARNING: OPENAQ_API_KEY not set (required for live runs)\n")
    return {"X-API-Key": key}


def list_pm25_sensors(dry_run=False):
    """Step 1: enumerate PM2.5 sensors at monitor locations inside the Paris bbox."""
    params = urllib.parse.urlencode({
        "bbox": ",".join(str(v) for v in PARIS_BBOX),
        "parameters_id": 2,          # 2 = pm25 in OpenAQ v3
        "monitor": "true",           # reference-grade only (excludes low-cost sensors)
        "limit": 100,
    })
    url = "%s/locations?%s" % (OPENAQ_BASE, params)
    data = http_get_json(url, openaq_headers(), dry_run)
    sensors = []
    for loc in (data or {}).get("results", []):
        for s in loc.get("sensors", []):
            if s.get("parameter", {}).get("name") == "pm25":
                sensors.append({
                    "location_id": loc["id"],
                    "location_name": loc.get("name", ""),
                    "sensor_id": s["id"],
                })
    return sensors


def fetch_daily_pm25(sensor_id, dry_run=False):
    """Step 2: daily-aggregated PM2.5 for one sensor over the study window."""
    rows, page = [], 1
    while True:
        params = urllib.parse.urlencode({
            "datetime_from": STUDY_START, "datetime_to": STUDY_END,
            "limit": 365, "page": page,
        })
        url = "%s/sensors/%s/days?%s" % (OPENAQ_BASE, sensor_id, params)
        data = http_get_json(url, openaq_headers(), dry_run)
        if data is None:          # dry run: show one page per sensor, then stop
            return rows
        results = data.get("results", [])
        for r in results:
            rows.append({
                "sensor_id": sensor_id,
                "date": r.get("period", {}).get("datetimeFrom", {}).get("local", "")[:10],
                "pm25_ugm3": r.get("value"),
                "n_hours": r.get("coverage", {}).get("observedCount"),
            })
        if len(results) < 365:
            return rows
        page += 1


def fetch_weather(dry_run=False):
    """Step 3: daily meteorological covariates for Paris from Open-Meteo archive."""
    lat, lon = PARIS_CENTER
    params = urllib.parse.urlencode({
        "latitude": lat, "longitude": lon,
        "start_date": STUDY_START, "end_date": STUDY_END,
        "daily": ",".join([
            "temperature_2m_mean", "precipitation_sum", "wind_speed_10m_max",
            "wind_direction_10m_dominant", "surface_pressure_mean",
            "shortwave_radiation_sum",
        ]),
        "timezone": "Europe/Paris",
    })
    url = "%s?%s" % (OM_ARCHIVE_BASE, params)
    data = http_get_json(url, dry_run=dry_run)
    rows = []
    daily = (data or {}).get("daily", {})
    for i, day in enumerate(daily.get("time", [])):
        rows.append({"date": day} | {k: v[i] for k, v in daily.items() if k != "time"})
    return rows


def fetch_cams_crosscheck(dry_run=False):
    """Step 4: CAMS-modelled PM2.5 for the same point (instrument spot-check only;
    never substituted into the primary analysis)."""
    lat, lon = PARIS_CENTER
    params = urllib.parse.urlencode({
        "latitude": lat, "longitude": lon,
        "start_date": STUDY_START, "end_date": STUDY_END,
        "hourly": "pm2_5", "timezone": "Europe/Paris",
    })
    url = "%s?%s" % (OM_AQ_BASE, params)
    data = http_get_json(url, dry_run=dry_run)
    hourly = (data or {}).get("hourly", {})
    return [{"datetime": t, "cams_pm25": v}
            for t, v in zip(hourly.get("time", []), hourly.get("pm2_5", []))]


def write_csv(path, rows):
    if not rows:
        print("no rows for %s (dry run?)" % path)
        return
    with open(path, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print("wrote %d rows -> %s" % (len(rows), path))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default="data", help="output directory for tidy CSVs")
    ap.add_argument("--dry-run", action="store_true",
                    help="print request URLs only; make no network calls")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    sensors = list_pm25_sensors(args.dry_run)
    write_csv(os.path.join(args.out, "stations.csv"), sensors)

    pm_rows = []
    for s in sensors or [{"sensor_id": "<frozen-sensor-id>"}]:
        pm_rows.extend(fetch_daily_pm25(s["sensor_id"], args.dry_run))
    write_csv(os.path.join(args.out, "pm25_daily.csv"), pm_rows)

    write_csv(os.path.join(args.out, "weather_daily.csv"), fetch_weather(args.dry_run))
    write_csv(os.path.join(args.out, "cams_hourly.csv"), fetch_cams_crosscheck(args.dry_run))
    print("done. Join on date with strikes.csv (manual, two-source-corroborated roster).")


if __name__ == "__main__":
    main()
```

---

## Self-score (against `open-data-experimentalist.md` fitness rubric)

| # | Criterion | Verdict | Evidence |
|---|---|---|---|
| 1 | Exactly one pre-specified primary metric; falsifiable H0/H1 fixed before analysis choices | **Pass** | §1.1: single Δlog-PM2.5 metric, two-sided test, MDE stated; everything else explicitly labeled secondary/exploratory (§4.4, §1.8) |
| 2 | Every instrument verified free with a concrete runnable example request | **Pass with a flagged caveat** | §2: all three catalog entries are free (OpenAQ free key, Open-Meteo no auth, data.gouv.fr/GNews free tiers) with copy-pasteable curl examples and the stdlib script; *live* verification is impossible in this no-egress sandbox, so qualification gates are marked **[to verify on first connected run]** and the protocol aborts if they fail — designed-but-unfired rather than hypothetical |
| 3 | Power/feasibility calculation from the API's cadence and history | **Pass** | §1.7: MDE computed from n(episodes) × σ_pair under stated assumptions, with the honest verdict that the base window is powered for ~12–17% (not 10%) and a pre-declared, outcome-blind remedy; request-budget math against rate limits included |
| 4 | ≥3 confounds, each with a design-level mitigation | **Pass** | §1.6: 7 confounds; 6 have design mitigations (matching variables, exclusions, frozen panel, snapshots); #7 is honestly classified as an estimand limit rather than papered over |
| 5 | Results template: effect size + CI before p-value, limitations mandatory | **Pass** | §4.5: ordered template; "inconclusive" is an explicitly legitimate verdict; limitations row is mandatory |
| — | At-risk failure mode (causal overclaim from the ab-test parent) | **Guarded** | §1.1 causal-humility clause binds the report to "associated with", never "causes"; prior literature (opposite-sign) cited so a surprising result is checked against evidence, not narrative |

**Overall self-score: 5/5 criteria met, with criterion 2's live-fire verification
honestly deferred to the first connected run — the one thing a no-internet sandbox
cannot pre-register away.**

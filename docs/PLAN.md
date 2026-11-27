# Toronto Telemetry Lakehouse: critique, plan, tests, CI/CD, resume and interview prep

Prepared 2026-11-27. Target: Lead Analytics Engineer applications (dbt or SQLMesh, Airflow, Python, AWS Glue and Redshift, Git, testable and repeatable database development).

**How to read the evidence labels**
- **Verified** means I read it in a source during this session (links in section 12).
- **Unverified** means I could not confirm it. Every unverified item has a Day-1 gate in section 5 so you find out in hour 1, not week 3.
- My sandbox could not reach open.toronto.ca, Environment Canada or Databricks, so **I downloaded no data files**. Dataset metadata and links come from the City's CKAN API JSON, read through a summarizing fetch tool. Row counts, column lists and encodings below are therefore NOT verified. Profiling the real files is a Week 1 task.

---

## 1. Blunt critique of the scope

### Verdict
As written, this is too much for 3 weeks and just barely fits in 4. It fits in 4 only if you cut hard and pass a Day-1 gate. At 6 hours a week for 3 weeks (18 hours), it does not fit.

### Hour budget (your constraint is 18 to 32 hours total)

| Work item | Full scope | After my cuts |
|---|---|---|
| Day-1 gates (Free Edition, PAT, dbt connect, job trigger) | 2 | 2 |
| Repo, tooling, CI skeleton | 2 | 1 |
| Extractor + landing to Volume | 4 | 3 |
| Bronze + silver PySpark | 6 | 5 |
| dbt models (staging, dims, facts) | 8 | 6 |
| Data quality tests + unit tests | 5 | 6 |
| Airflow (new tool, Docker friction) | 6 | 4 |
| CI/CD | 5 | 3 |
| README, lineage, evidence | 4 | 2 |
| **Total** | **42** | **32** |

The cut version is 32 hours of work against a 32-hour ceiling (4 weeks at 8 hours). That is no slack. I raised data quality in the cut version because it is what the posting emphasizes. Plan a fifth week as a buffer, and slip README polish into it first because that is the cheapest thing to defer.

### Where your idea is weak (ranked by damage)

1. **You are building a Databricks project to apply for an AWS Glue and Redshift role.** Databricks is the one tool in your stack the posting does not list. dbt, Airflow, Python, Git and testing are warehouse-portable, so the project still proves most of the posting. It proves nothing about Glue or Redshift. Do not let a README or resume line imply otherwise. I kept Databricks because it is free, I verified the constraints, and it is on your own career plan. The cost is an explicit gap you must own in interviews (question 10 in section 10).
2. **A portfolio project does not prove "Lead".** Your 8 years do that. The project closes the dbt and Airflow gap and shows engineering habits. To signal lead behaviour, add a decisions log, PR template, CODEOWNERS and a short CONTRIBUTING file. These are cheap and hiring managers do notice them.
3. **The telemetry story is weaker than you hope.** None of the Toronto datasets is a raw event stream with a player or user ID. Bike Share trips are session-level records with a bike ID, not a user ID. You can model events, dedupe, late-arriving data and restated loads. You cannot do retention, cohorts or funnels. Say this up front. Never claim "game telemetry experience".
4. **Spark is overkill at this size.** Bike Share is on the order of millions of trips a year (Wikipedia gives 7.8 million rides for 2025, which I did not cross-check against the files). That fits in pandas or DuckDB. Defend PySpark honestly as "practicing the platform and the patterns", never as big data.
5. **Free Edition is a fragile evidence host.** The quota is unpublished and can shut off compute for the rest of the day or even the month. There is one 2X-Small SQL warehouse shared by your dev runs, CI, Airflow and your own queries. Accounts can be deleted after prolonged inactivity. It is non-commercial. Commit evidence (run screenshots, logs, `dbt docs` output) to the repo so the project survives the account.
6. **CI last is a trap.** The posting stresses testable and repeatable database development, and CI is the proof. People run out of time before reaching it. I keep your build order but add a 20-minute CI skeleton on day 1 (lint plus `dbt parse`) so it grows with the repo.
7. **Airflow runs only while your laptop is on.** That is fine, but evidence matters more than uptime. Commit a log of a full DAG run and a 60-second screen recording. Make `docker compose up` the only setup step.
8. **If AI wrote parts of it, you must defend every line.** Interviewers will ask you to explain a MERGE, a test, a DAG task. Anything you cannot explain is a liability. Type the hard parts yourself.

### What I would cut or reorder
- **Cut** TTC, 311 and the live GBFS station feed from the core scope. One event source plus one enrichment source is enough.
- **Cut** Redshift and Glue. Document a port as a trade-off. Do not build it.
- **Cut to stretch**: a `fct_trip_events` table, dbt microbatch, a published docs site, Astronomer Cosmos.
- **Reorder**: keep your order (ingest and Databricks, dbt, quality tests, Airflow, CI/CD), but run the Day-1 gates first and put the CI skeleton in week 1.

---

## 2. Verified constraints (and what is still unverified)

| Topic | Finding | Status |
|---|---|---|
| Compute | Serverless only. Custom compute not supported. Notebook compute has limited size and usage. | Verified |
| Quota | Fair-usage policy, numeric quota not published. If exceeded, compute is shut off for the rest of the day, in extreme cases the rest of the month. Data is not deleted. | Verified |
| SQL warehouse | One warehouse, 2X-Small. Community answer says you cannot create a new one but can use the pre-created Serverless Starter Warehouse. | Verified |
| Jobs | Max 5 concurrent job tasks per account. Docs mention no scheduling limits. | Verified |
| Pipelines | One active Lakeflow pipeline per type. | Verified |
| Languages | Serverless supports Python and SQL only. Spark Connect only, no RDD API. R and Scala unsupported. | Verified |
| Outbound internet | Limited to trusted domains. No published list. pypi.org works, general sites like wikipedia.org may not, and the list can differ by region. | Verified |
| Reaching Toronto Open Data or ECCC from a notebook | Not listed anywhere I could read. | **Unverified. Gate G4.** Design assumes it fails. |
| Admin | No account console or account-level APIs. Sign-in via email OTP, Google or Microsoft. | Verified |
| Terms | Non-commercial use only. Inactive accounts may be deleted. No SLA. | Verified |
| dbt on Free Edition | dbt-databricks connects through a SQL warehouse (`http_path`). Supported auth: PAT, service principal token, OAuth, OIDC federation. One Free Edition write-up connected dbt platform with a PAT, but could not use OAuth because the app registration needs account-console features Free Edition lacks. | Verified for PAT, via a third-party write-up. Not in official Free Edition docs. **Gate G2 confirms locally.** |
| Databricks CLI auth | A 2025 community thread reports `databricks OAuth is not supported for this host` on Free Edition. A PAT works, and another community post uploads CSVs to a Unity Catalog Volume with the CLI using a PAT. | Community-sourced. **Gate G3.** |
| Service principals for CI | Not confirmed. Plan on a PAT stored as a GitHub secret. | **Unverified.** |
| Scheduled (cron) jobs on Free Edition | Docs list no limit. I found no confirmation either way. | **Unverified. Gate G5.** |
| Airflow to Databricks | The Databricks provider operators call the Jobs REST API with a PAT. | Verified (docs), not tested on Free Edition. **Gate G5.** |
| dbt versions | dbt v2 (Rust, Fusion) is GA. dbt v1 (Python dbt-core) remains Apache 2.0 and security-supported. Docs reference v1.12. | Verified |
| Airflow | Current docs show 3.3.x and 3.4.0. 3.2+ supports Python 3.10 to 3.14. Official Docker Compose uses CeleryExecutor and wants at least 4 GB Docker memory, ideally 8 GB. `airflow standalone` runs everything on SQLite, for local development only. | Verified |

**dbt version choice (my judgement, not a verified market fact):** use dbt v1.x (`dbt-core` plus `dbt-databricks`, pinned at setup after you check the latest compatible versions). Reason: it is the documented, Python-based, security-supported line, and I cannot verify that employers have moved to v2. Run `dbt parse` under v2 at the end as an optional compatibility note. Do not claim v2.

---

## 3. Dataset evaluation and recommendation

All four candidates were checked against the City's CKAN API on 2026-11-27. Refresh cadence is what the portal declares, not what I observed.

| Candidate | Exists | Format | Declared refresh | Licence | Telemetry fit | Verdict |
|---|---|---|---|---|---|---|
| Bike Share Toronto Ridership Data | Yes, metadata modified 2026-11-24 | One ZIP per year (2017 to 2026), XLSX for 2014 to 2016 | Monthly | Open Government Licence - Toronto | Best: millions of timestamped trips, two dimensions that change over time, real schema drift | **Core fact source** |
| TTC Subway Delay Data | Yes, metadata modified 2026-11-23 | XLSX per year to 2024, CSV/JSON/XML "since 2025" | Monthly | OGL - Toronto | Good for data quality (code table gaps), but small and no volume story | Next project, not this one |
| 311 Service Requests | Yes, metadata modified 2026-11-09 | ZIP per year (2010 to 2026) | Monthly | OGL - Toronto | Ticket lifecycle, but one row per request, not event history | Skip |
| Environment Canada hourly weather | Yes | CSV via bulk endpoint, plus an OGC API collection | Hourly observations, archive published continuously | Open Government Licence - Canada per the ECCC catalogue record (the climate site also carries its own licence agreement requiring attribution; read both) | Enrichment, not events | **Enrichment source** |

### Recommendation: Bike Share trips (core) plus ECCC hourly weather (enrichment)

Why Bike Share wins:
- **Volume and cadence.** The trip files are monthly releases with year-sized ZIPs. That gives you partitioned incremental loads and real backfills.
- **Restatement risk.** The 2024, 2025 and 2026 ZIPs all show the same last-modified time (2026-11-24 11:02), which suggests the publisher re-uploaded every year at once. Whether the content changed is unknown. Compare checksums on day 1. Either way it forces you to design for restated files. That is a great interview story.
- **Schema drift.** A third-party analysis reports a `Model` (bike type) column added in 2024. Treat that as unverified until you open both files. Loading 2023 plus 2024 to 2026 gives you a cheap, real schema-evolution test.
- **Dimensions.** Station, user type and bike model exist in the trip records. Weather adds hourly context.
- **Known data problems to test against.** A City-published article on 2017 data found trip durations up to about 74 days. Third-party analyses report station IDs and names changing and some IDs missing.

Why not the others now: TTC delay data is small, so PySpark and incremental loading become theatre. It is the better data quality case, so keep it as the follow-up project. 311 has no event history in what I could verify.

### Mapping to game telemetry (and where it breaks)

| Telemetry concept | Toronto analogue | Honest caveat |
|---|---|---|
| Session start and end events | Trip start and end timestamps | Already a session, not a raw event stream. An optional `fct_trip_events` unpivots to two events per trip. |
| `event_id` and dedupe | `Trip Id` | Check whether it repeats across restated files. |
| Player segment | `User Type` (annual vs casual) | Segment only. There is no user ID, so no retention or cohorts. |
| Platform or device | Bike model (2024 onward) | Null before 2024. |
| Map or region | Station | Station identity drifts, so you need a type-2 dimension. |
| External context (patch, event, holiday) | Hourly weather | Joins on a time key, with a timezone trap (section 7). |
| Backfill and replay | Restated yearly ZIPs | Handle with partition replace, not just MERGE. |
| Incremental daily loads | Monthly file drops | Coarser than daily. |

### Download links (from CKAN metadata, not downloaded by me)

CKAN API (use this for discovery in code instead of hard-coding):
- https://ckan0.cf.opendata.inter.prod-toronto.ca/api/3/action/package_show?id=bike-share-toronto-ridership-data
- https://ckan0.cf.opendata.inter.prod-toronto.ca/api/3/action/package_show?id=ttc-subway-delay-data
- https://ckan0.cf.opendata.inter.prod-toronto.ca/api/3/action/package_show?id=311-service-requests-customer-initiated

Portal page: https://open.toronto.ca/dataset/bike-share-toronto-ridership-data/

Bike Share trip ZIPs (backfill window I recommend: 2023 to 2026):
- https://opendata.toronto.ca/toronto.parking.authority/bike-share-toronto-ridership-data/bikeshare-ridership-2023.zip
- https://opendata.toronto.ca/toronto.parking.authority/bike-share-toronto-ridership-data/bikeshare-ridership-2024.zip
- https://opendata.toronto.ca/toronto.parking.authority/bike-share-toronto-ridership-data/bikeshare-ridership-2025.zip
- https://opendata.toronto.ca/toronto.parking.authority/bike-share-toronto-ridership-data/bikeshare-ridership-2026.zip
- Readme (XLSX): https://ckan0.cf.opendata.inter.prod-toronto.ca/dataset/7e876c24-177c-4605-9cef-e50dd74c617f/resource/ad78f9f7-d4f2-42a1-9a1c-61dbc83f84c8/download/bikeshare-ridership-readme.xlsx

ECCC hourly weather (URL pattern; `timeframe=1` is hourly, 2 daily, 3 monthly):
- https://climate.weather.gc.ca/climate_data/bulk_data_e.html?format=csv&stationID=51459&Year=2025&Month=6&Day=1&timeframe=1&submit=Download+Data
- Station 51459 is Toronto Intl A (Pearson), climate ID 6158731. **Verified.** It sits well west of downtown, so it is a compromise for lakefront and downtown trips. I could not confirm a station ID for Toronto City Centre (Billy Bishop). Looking up a nearer station with hourly data is a Week 1 task. Do not use station 31688 ("Toronto City"): the station record I saw lists monthly data ending in 2006.
- OGC API alternative: https://api.weather.gc.ca/collections/climate-hourly (a subset of stations only)
- Technical documentation: https://www.canada.ca/en/environment-climate-change/services/climate-change/canadian-centre-climate-services/display-download/technical-documentation-hourly-data.html

Optional follow-up sources (not in scope): TTC subway delays since 2025 (CSV) and delay code list:
- https://ckan0.cf.opendata.inter.prod-toronto.ca/dataset/996cfe8d-fb35-40ce-b569-698d51fc683b/resource/0b6e5c52-e993-46d6-8d74-8602ee224457/download/ttc-subway-delay-data-since-2025.csv
- https://ckan0.cf.opendata.inter.prod-toronto.ca/dataset/996cfe8d-fb35-40ce-b569-698d51fc683b/resource/b2d8f5e0-0997-46b5-8abd-caa685a0290b/download/code-descriptions.csv

Licence obligations: OGL - Toronto and OGL - Canada both require attribution. Put the attribution text in the README and do not commit raw ZIPs to the repo (link and checksum them instead).

---

## 4. Target architecture

### Layers

```
Toronto CKAN / ECCC
        |  (Python extractor, runs in Airflow or locally; Databricks cannot reach these hosts, assumed)
        v
LANDING   UC Volume: /Volumes/<catalog>/raw/landing/{source}/{partition}/  + manifest (url, sha256, bytes, fetched_at)
        |  (PySpark notebooks, run as Databricks Jobs)
        v
BRONZE    append-only Delta, raw strings + lineage columns
        |  (PySpark: type, clean, dedupe, MERGE / partition replace, quarantine)
        v
SILVER    typed, deduped Delta + rejected-rows table
        |  (dbt)
        v
STAGING -> MARTS   thin contract views, then dims and facts, tests, docs
```

**Division of labour (you will be asked why both):** PySpark owns the hard, source-specific problems (schema drift across years, parsing, dedupe, quarantine, restated files). dbt owns business modelling, tests, docs and lineage. dbt staging models are deliberately thin: rename, cast, and `source()` with freshness.

Catalog and schema names: use whatever catalog Free Edition gives you (Day-1 check, unverified) and parameterize it. Suggested schemas: `raw` (volume), `bronze`, `silver`, `analytics` (dbt marts), plus per-developer and per-PR dbt schemas.

### Table list and grain

| Layer | Table | Grain (one row per...) | Key |
|---|---|---|---|
| Bronze | `bronze.bikeshare_trips_raw` | source row as delivered | none; has `_source_file`, `_file_sha256`, `_batch_id`, `_ingested_at`, `_schema_version` |
| Bronze | `bronze.eccc_hourly_raw` | source row as delivered | same lineage columns |
| Silver | `silver.bikeshare_trips` | trip | `trip_id` |
| Silver | `silver.bikeshare_trips_rejected` | rejected source row | `_batch_id` + row hash; has `reject_reason` |
| Silver | `silver.weather_hourly` | station, observation hour | `station_id`, `obs_ts_local_standard` |
| Silver | `silver.station_observations` | station ID, station name, month | derived from trips; `first_seen`, `last_seen` |
| dbt staging | `stg_bikeshare__trips`, `stg_eccc__hourly`, `stg_bikeshare__stations` | same as silver | |
| dbt dim | `dim_date` | calendar date | `date_key` (dbt_utils date spine) |
| dbt dim | `dim_hour` | hour of day 0 to 23 | `hour_key` |
| dbt dim | `dim_station` | station, validity period (type 2) | `station_key` (surrogate from `station_id` + `valid_from`) |
| dbt dim | `dim_user_type` | normalized user type | `user_type_key` (from a seed that maps raw labels) |
| dbt dim | `dim_bike_model` | bike model, with an explicit "unknown" member | `bike_model_key` |
| dbt dim | `dim_weather_hour` | weather station, hour (local standard time) | `weather_hour_key` |
| dbt fact | `fct_trips` | trip | `trip_id`; foreign keys to all dims; measures: `duration_seconds`; flags: `is_outlier_duration`, `is_round_trip` |
| dbt fact | `fct_station_hour` | start station, start hour | aggregate: departures, arrivals, avg duration; feeds one exposure/dashboard |
| dbt fact (stretch) | `fct_trip_events` | trip, event type (start or end) | `trip_id` + `event_type`; the telemetry-style table |

Station dimension note: the dataset has no station reference table in the files I could verify. Derive `dim_station` from observed ID/name pairs and compute `valid_from` and `valid_to` from first and last seen. A deterministic SQL type-2 beats a dbt snapshot here because the source is not a series of point-in-time extracts.

### Incremental design
- **Detect change** per yearly ZIP: compare the CKAN resource `last_modified` and a SHA-256 of the downloaded file against the manifest.
- **Load** unchanged months never. For changed or new files, replace the affected month partitions in silver (Delta `replaceWhere` or delete-then-insert by month). A plain MERGE on `trip_id` cannot remove rows the publisher deleted. Use MERGE only for same-file reruns.
- **dbt** `fct_trips` incremental with `unique_key = trip_id` and the `merge` strategy, plus a lookback window on `start_date`. Microbatch is optional. I did not verify adapter support, so check before choosing it.

### Lineage (put this Mermaid block in the README; GitHub renders it)

```mermaid
flowchart LR
  A[Toronto CKAN: Bike Share ZIPs] --> L1[(Volume: landing/bikeshare)]
  B[ECCC hourly CSV] --> L2[(Volume: landing/eccc)]
  L1 --> BR1[bronze.bikeshare_trips_raw]
  L2 --> BR2[bronze.eccc_hourly_raw]
  BR1 --> S1[silver.bikeshare_trips]
  BR1 --> S1R[silver.bikeshare_trips_rejected]
  BR2 --> S2[silver.weather_hourly]
  S1 --> ST1[stg_bikeshare__trips]
  S1 --> ST3[stg_bikeshare__stations]
  S2 --> ST2[stg_eccc__hourly]
  ST3 --> D1[dim_station]
  ST2 --> D5[dim_weather_hour]
  ST1 --> F1[fct_trips]
  D1 --> F1
  D5 --> F1
  F1 --> F2[fct_station_hour]
```

---

## 5. Week-by-week plan (4 weeks at about 8 hours, plus a buffer week)

### Day-1 gates (first 2 hours of Week 1; do these before writing any real code)

| Gate | Test | If it fails |
|---|---|---|
| G1 | Free Edition account created with a personal email. Find the default catalog. Create schemas `raw`, `bronze`, `silver`, `analytics` and a Volume. | Stop and re-plan. |
| G2 | `dbt debug` from your laptop using a PAT against the Serverless Starter Warehouse. Run one trivial model with `dbt run`. | Fall back to `dbt-duckdb` locally (GA per dbt's 2026 summit post). You keep dbt, Airflow, Python and CI claims and **drop every Databricks claim**. |
| G3 | Databricks CLI or SDK with a PAT uploads a file to the Volume. `databricks bundle validate` works with the PAT. | Upload through the Files REST API with the PAT. If that fails too, treat as G2 failing. |
| G4 | From a notebook, `requests.get` to `open.toronto.ca`, `ckan0.cf.opendata.inter.prod-toronto.ca` and `climate.weather.gc.ca`. | Expected to fail. The design already assumes it. Record the result in an ADR either way. |
| G5 | Create a Job that runs a notebook. Trigger it by REST `run-now`. Try a cron schedule. | If cron is blocked, Airflow is the scheduler anyway. If REST trigger is blocked, Airflow cannot orchestrate Databricks and you need a design change before week 4. |
| G6 | Locally download one Bike Share ZIP and one ECCC month. Record SHA-256, column names, encodings, row counts. Check whether `Trip Id` repeats. Find out what timezone the timestamps are in. Compare the 2023 and 2024 headers. | Whatever you find goes into `docs/data-profile.md`. It drives the rest of the design. |

### Week 1: ingestion and Databricks bronze (about 8 hours)
- Repo skeleton, `Makefile`, pre-commit (ruff, sqlfluff, yamllint, gitleaks) and a CI skeleton that runs lint plus pytest (1 hour).
- Extractor package: CKAN `package_show` discovery, download, SHA-256, manifest, upload to Volume, skip when unchanged (3 hours).
- DDL notebook `00_ddl` creates bronze tables. Bronze load notebooks only write (keep DDL separate from load logic, as in your Fabric work). Load a 3-month sample (2025-06 to 2025-08) for both sources (2 hours).
- **Definition of done:**
  - Gate results and the data profile are committed.
  - `make extract SOURCE=bikeshare YEAR=2025 MONTH=6` lands the file and writes a manifest row. A second run reports "unchanged, skipped".
  - Bronze notebooks run as a Databricks Job. Rerunning does not change bronze row counts for already-ingested files (asserted in a test).
  - CI is green on a pull request.

### Week 2: silver and dbt (about 8 hours)
- Silver notebooks (3 hours): typed columns, dedupe on `trip_id`, `replaceWhere`-style month reload, rejected-rows table with reason codes (missing key or timestamps, negative duration, end before start beyond the DST tolerance). Flag, do not reject, durations over 24 hours (`is_outlier_duration`).
- dbt project (5 hours): sources, three staging models, `dim_date`, `dim_hour`, `dim_station` (type 2), `dim_user_type` (seed-mapped), `dim_bike_model`, `dim_weather_hour`, `fct_trips` (incremental, merge), `fct_station_hour`.
- **Definition of done:**
  - `dbt build` passes against Free Edition on the sample.
  - A second run after adding one new month touches only that month. Show it in the run log.
  - `dbt docs generate` lineage screenshot is committed to `docs/evidence/`.
  - One analysis query (trips by user type and temperature band) runs on the marts.

### Week 3: data quality (about 8 hours)
- dbt generic tests, source freshness, singular tests and unit tests (section 7).
- PySpark-side checks: schema-drift check per year, reject-share threshold, duplicate `Trip Id` count per batch.
- Run the full backfill (2023 to 2026) once, after the sample pipeline is stable, and commit a data quality report.
- **Definition of done:**
  - Every test in the section 7 catalogue exists and passes on the full backfill (or is explicitly marked "warn: known source issue" with the observed count).
  - For each custom test, you have seen it fail on a bad input (a fixture or mock row). A test you never saw fail is not evidence.
  - The schema-drift check fails on a synthetic file with an unknown column.
  - `docs/evidence/dq-report-YYYYMMDD.md` is committed.

### Week 4: Airflow, CI/CD, polish (about 8 hours, overloaded by design)
- Airflow (4 hours): official Docker Compose pinned to one version, dbt in an isolated virtualenv inside a custom image (avoids dependency conflicts), one DAG: `check_new_data` (short-circuit on checksum/last-modified change), `extract`, `upload`, `run_bronze_silver_job` (Databricks provider), `dbt_build`, `dq_gate`.
- CI/CD (3 hours): section 8.
- README and evidence (1 hour; the rest slips into the buffer week).
- **Definition of done:**
  - `docker compose up` starts Airflow and the DAG runs end to end once, with logs committed. A failure is demonstrated (kill a task, watch the retry).
  - PR checks and the merge workflow have each run at least once and are visible in the repo.
  - **Fresh-clone test:** in an empty directory, following only the README, `make setup && make test` passes.

### Cut list, in order, if you slip
1. `fct_trip_events` 2. docs site publishing 3. 2023 backfill (keeps the drift test, loses the cheap schema-change story) 4. merge-triggered deploy becomes manual 5. `fct_station_hour` 6. Airflow sensors and fancy retries 7. dbt unit tests.
**Never cut:** the Day-1 gates, idempotency, custom data quality tests with negative proof, the fresh-clone test, evidence capture.

### If you insist on 3 weeks
You can only do it at 8 hours a week, and you must drop `fct_station_hour`, the 2023 backfill, sensors, and run the warehouse CI job on demand instead of every PR. Even then it is about 24 hours, so expect it to spill. I would not promise 3 weeks.

---

## 6. Repo structure and README outline

```
toronto-bikeshare-pipeline/      # renamed, see docs/decisions/ADR-000-repo-name.md
├── README.md
├── CONTRIBUTING.md            # branch, PR, test expectations (lead-level signal)
├── CODEOWNERS
├── Makefile                   # setup, extract, bronze, silver, dbt-build, test, lint
├── pyproject.toml             # ruff, pytest, pinned extractor deps
├── .pre-commit-config.yaml    # ruff, sqlfluff, yamllint, gitleaks
├── .env.example               # variable names only, never values
├── docs/
│   ├── decisions/             # ADR-001-databricks-free-edition.md, ADR-002-pyspark-vs-dbt.md ...
│   ├── data-profile.md        # what you actually found in the files (Gate G6)
│   ├── lineage.md             # Mermaid diagram + dbt docs screenshot
│   └── evidence/              # run logs, screenshots, dq reports
├── extractor/                 # Python package: ckan.py, eccc.py, manifest.py, upload.py, cli.py
│   └── tests/ + fixtures/     # tiny sample files, no network in tests
├── databricks/
│   ├── databricks.yml         # bundle: jobs and notebooks
│   └── notebooks/             # 00_ddl, 10_bronze_*, 20_silver_*
├── dbt/
│   ├── dbt_project.yml, packages.yml, profiles.yml.example
│   ├── models/{staging,marts}/ + _sources.yml + schema yml (tests, contracts)
│   ├── seeds/                 # user_type_map.csv, dst_transitions.csv, known_gaps.csv
│   ├── tests/                 # singular tests
│   └── macros/                # custom generic tests
├── airflow/
│   ├── docker-compose.yaml    # pinned official file
│   ├── Dockerfile             # dbt in isolated venv
│   └── dags/toronto_telemetry_monthly.py
└── .github/
    ├── workflows/{pr.yml, main.yml, backfill.yml}
    └── pull_request_template.md
```

### README outline
1. **What this is and is not.** One honest paragraph: personal project, public data, Databricks Free Edition, not production, not streaming.
2. **Architecture** with the Mermaid lineage diagram and one sentence per layer.
3. **Data sources and licences.** Attribution text for OGL - Toronto and OGL - Canada, links, refresh cadence.
4. **Quickstart.** Prerequisites, Free Edition setup steps (catalog, schemas, Volume, PAT), `.env` variables, then five commands: `make setup`, `make extract`, `make bronze`, `make silver`, `make dbt-build`.
5. **Orchestration.** How to start Airflow, the DAG diagram, how to trigger a backfill.
6. **Data quality.** Test catalogue table (section 7) and a link to the latest report.
7. **CI/CD.** The two workflows as a diagram and what each check protects.
8. **Decisions and trade-offs** (table: decision, alternatives, why, cost). Seed it with: PySpark vs dbt split; MERGE vs partition replace; dbt v1 vs v2; GitHub Actions vs Azure DevOps; PAT vs OIDC; one shared warehouse and serialized CI; Airflow Compose vs standalone; ECCC station choice; local-time vs UTC handling; Free Edition's non-commercial terms.
9. **Known limitations.** No user ID, no streaming, no Glue or Redshift, Spark is oversized for this volume, Free Edition quota and deletion risk.
10. **Evidence.** Links into `docs/evidence/`.
11. **Roadmap.** TTC delays as a second source; optional Redshift port. Mark as not done.

---

## 7. Test plan

### Catalogue

| # | Layer | Test | Type | Severity | Real problem it targets |
|---|---|---|---|---|---|
| 1 | silver / stg | `trip_id` unique and not null | dbt generic | error | Duplicates from restated yearly files |
| 2 | stg | `start_ts`, `end_ts` not null | dbt generic | error | Broken rows |
| 3 | stg | `user_type` accepted values after seed mapping, unmapped labels counted | dbt generic + seed | warn | Label drift across years |
| 4 | stg | `duration_seconds >= 0` | dbt_utils `accepted_range` | error | Corrupt durations |
| 5 | fct | `start_station_key`, `end_station_key` relationships to `dim_station` | dbt generic | warn, plus a singular test that errors above a share threshold (starting at 0.5%, calibrate on the profile) | Missing or changed station IDs |
| 6 | dim | `dim_station` keys unique, validity ranges do not overlap | dbt generic + singular | error | Bad type-2 logic |
| 7 | dim | `dim_date`, `dim_hour`, `dim_user_type`, `dim_bike_model` unique and not null | dbt generic | error | Join fan-out |
| 8 | source | Freshness on `_ingested_at` (below) | dbt source freshness | warn then error | Publisher stops updating (TTC bus data, for example, was reported missing a month in a 2026 update) |
| 9 | fct | Recency: latest trip date within an agreed window | `dbt_utils.recency` | warn | Silent upstream lag |
| 10 | stg | **Duration reconciles** to end minus start within 60 seconds | custom singular | error | Parse or timezone bugs, corrupt rows |
| 11 | stg | **No trip starts in the spring-forward gap** (02:00 to 02:59 on those dates) | custom singular | error | Tells you whether stored timestamps are really local wall time |
| 12 | stg | **Monthly volume band** vs the same month last year | custom singular | warn | Truncated or partial file uploads |
| 13 | stg | **Station ID to name stability** (one ID with several names, one name with several IDs, per month) | custom singular | warn, report counts | Renamed or re-numbered stations |
| 14 | silver | **Reject share per month** below threshold | PySpark check | error | Unannounced format changes |
| 15 | bronze | **Schema drift**: columns present vs expected per year | PySpark check | error | New columns (`Model` in 2024) or renamed ones |
| 16 | fct | **Weather join coverage** at least 98% of trips matched, and at least 95% of hours present per month | custom singular | warn | ECCC gaps, wrong station, wrong time key |
| 17 | stg | Missing-month completeness against `known_gaps` seed | custom singular | error | Silent missing months |
| 18 | logic | dbt unit tests for the local-time/standard-time conversion, using DST-edge rows | dbt unit tests (v1.8+, confirm on your pinned version) | error | Regressions in the part most likely to break |

Thresholds marked "calibrate" and the 98% / 95% / 0.5% / 3x / 0.5x numbers are my starting guesses, not measured facts. Set them from your own profile and write the reasoning in the README.

### Source freshness (note that this runs on `_ingested_at`)
Silver tables keep `_ingested_at` and `_source_file` from bronze. Because ingestion only writes when upstream changes, this measures "time since the publisher last gave us new data".

```yaml
sources:
  - name: silver
    schema: silver
    loaded_at_field: _ingested_at
    freshness:
      warn_after: {count: 40, period: day}   # calibrate after watching 3 monthly releases
      error_after: {count: 75, period: day}
    tables:
      - name: bikeshare_trips
      - name: weather_hourly
```

### Custom checks (singular SQL, Databricks SQL dialect)

Duration reconciliation (check 10). The fall-back exclusion is itself a hypothesis to test against your data.

```sql
-- tests/assert_trip_duration_reconciles.sql
select t.trip_id, t.start_ts_local, t.end_ts_local, t.duration_seconds,
       unix_timestamp(t.end_ts_local) - unix_timestamp(t.start_ts_local) as computed_seconds
from {{ ref('stg_bikeshare__trips') }} t
left join {{ ref('dst_transitions') }} d
  on cast(t.start_ts_local as date) = d.transition_date and d.kind = 'fall_back'
where d.transition_date is null
  and abs((unix_timestamp(t.end_ts_local) - unix_timestamp(t.start_ts_local)) - t.duration_seconds) > 60
```

Spring-forward gap (check 11). If timestamps are local wall time, this returns zero rows. Rows mean the timestamps are in standard time or UTC. Seed `dst_transitions` with Ontario's dates: spring forward 2023-03-12, 2024-03-10, 2025-03-09, 2026-03-08; fall back 2023-11-05, 2024-11-03, 2025-11-02, 2026-11-01.

```sql
-- tests/assert_no_trips_in_spring_forward_gap.sql
select t.trip_id, t.start_ts_local
from {{ ref('stg_bikeshare__trips') }} t
join {{ ref('dst_transitions') }} d
  on cast(t.start_ts_local as date) = d.transition_date and d.kind = 'spring_forward'
where hour(t.start_ts_local) = 2
```

Monthly volume band (check 12). Exclude the latest, still-filling month in practice.

```sql
-- tests/assert_monthly_volume_in_band.sql
with m as (
  select date_trunc('month', start_ts_local) as month, count(*) as trips
  from {{ ref('stg_bikeshare__trips') }}
  group by 1
)
select cur.month, cur.trips, prev.trips as same_month_last_year
from m cur
join m prev on prev.month = add_months(cur.month, -12)
where cur.trips < 0.5 * prev.trips or cur.trips > 3.0 * prev.trips
```

### Timezone hypotheses to test in Gate G6
- **Hypothesis A:** Bike Share timestamps are local wall-clock time with no zone. Test with check 11.
- **Hypothesis B:** the ECCC hourly CSV is labelled local standard time, so it sits one hour behind wall-clock time during daylight time. I believe the column header says LST, but verify on the first file. If true, join on a standard-time hour key and write down the decision. A join that "matches 100% of rows" can still be off by one hour, which is why check 16 alone is not enough.

---

## 8. CI/CD design

### Recommendation: GitHub Actions
- The repo is public, so reviewers can see runs, badges and checks directly.
- You already have Azure DevOps CI/CD evidence from your day job. A second system broadens the story.
- Pull-request checks, environments and secrets are first-class. Databricks publishes a `setup-cli` GitHub Action.
- Trade-offs: I did not verify GitHub's current free-minutes terms for public repos, so check the pricing page before relying on it. If a target employer standardizes on Azure DevOps, mirror the same pipeline there as a documented option, but do not build both.
- Free Edition has no account console, so I could not confirm service principals. Plan on a PAT in a GitHub environment secret. In a real organization you would use a service principal with OIDC federation (the dbt-Databricks docs list OIDC as a supported auth type). Write this in an ADR.

### On pull request
| Job | Needs secrets | What runs |
|---|---|---|
| `lint-test` | No | pre-commit (ruff, sqlfluff, yamllint, gitleaks), pytest for the extractor with fixture files and no network |
| `dbt-static` | No | `dbt deps`, `dbt parse` with a dummy profile (confirm that parse does not need a live connection; otherwise move compile into the warehouse job) |
| `warehouse` | Yes (same-repo PRs only) | `databricks bundle validate`, then `dbt build --target ci --select state:modified+ --defer --state <prod manifest>` into schema `ci_pr_<number>`, restricted to the sample months through a dbt var |

Safety and cost rules:
- **Fork PRs get no secrets by default.** Only `lint-test` and `dbt-static` run for them. Do not work around this.
- **Serialize the warehouse job** with a `concurrency` group (and cancel superseded runs). You have one 2X-Small warehouse and an unpublished quota.
- **Clean up** the `ci_pr_<number>` schema when the PR closes.
- Require all three checks through branch protection.

### On merge to main
1. Re-run the PR checks.
2. `databricks bundle deploy -t prod` (jobs and notebooks).
3. `dbt build --target prod --select state:modified+`. Use a manual `workflow_dispatch` with `--full-refresh` for incremental-logic changes and backfills.
4. Upload `manifest.json` as the state artifact for the next PR's `--defer`.
5. Stretch: `dbt docs generate` and publish to GitHub Pages.

Scheduled loads belong to Airflow, not GitHub. Optional: a weekly cheap query keeps the Free Edition account active, but do not rely on it, because evidence in the repo matters more.

---

## 9. What you can truthfully say on your resume

### List a tool only when this is true

| Tool | List it only when... |
|---|---|
| Databricks (Free Edition) | Bronze and silver run as Databricks Jobs and you can show a run log |
| PySpark, Delta Lake | The notebooks are in the repo and ran on Databricks |
| Unity Catalog (Volumes) | You created and used a Volume |
| dbt Core with dbt-databricks | `dbt build` passes in CI against the warehouse |
| Apache Airflow | The DAG ran end to end locally and the log is committed |
| GitHub Actions | PR checks and the merge workflow have each actually run |
| Databricks Asset Bundles | `bundle deploy` actually ran from CI |
| dbt unit tests, source freshness | They exist and ran |

**Never list:** AWS Glue, Redshift, SQLMesh, dbt Cloud or dbt platform, "production Airflow", "production Databricks", streaming, Kafka, or "game telemetry experience". Leave out any claim whose condition above is not met.

### Placement and wording rules
- Put it under Projects, labelled "personal project, public Toronto Open Data, Databricks Free Edition". Not under Experience.
- Keep your official job title and "8+ years" as they are. Your production evidence is SSIS, SQL Server and Fabric.
- Every number comes from `docs/evidence/`. Do not round up, and do not quote counts you did not measure.

### Draft bullets (delete any line whose condition is not met, fill every bracket from your own runs)
- Built a public Toronto Open Data lakehouse on Databricks Free Edition (PySpark, Delta, Unity Catalog volumes): bronze and silver loads with checksum-based change detection, month-level idempotent reloads and a quarantine table for rejected rows.
- Modeled a star schema in dbt ([N] models, [N] tests including [N] custom checks for timezone handling and station-ID drift), with a type-2 station dimension and incremental fact loads.
- Orchestrated monthly loads with Apache Airflow in Docker: change detection, Databricks job trigger, dbt build and a data quality gate.
- Implemented GitHub Actions CI: lint, secret scanning, unit tests and dbt builds into per-PR schemas, with [bundle deploy] on merge.

### Cover letter line
"My production experience is SQL Server, SSIS and Fabric lakehouse work. To close the dbt and Airflow gap I built and published [repo link], a tested, CI-checked pipeline on public Toronto data." Do not add a sentence about Glue or Redshift unless you ran them.

---

## 10. Ten likely interview questions, with the answers you should be able to give

Answer from what you actually built. Where I wrote a bracket, replace it with your own finding. If the repo does not show it, do not say it.

**1. Why use both PySpark and dbt? Where is the line?**
Source-specific mess lives in PySpark: schema drift between years, parsing, dedupe, quarantine, restated files. Business logic lives in dbt: dimensions, facts, tests, documentation and lineage. If it needs file-level knowledge or Spark features it is PySpark. If an analyst could review it as SQL and test it as a model, it is dbt. dbt staging models are a thin contract over silver. The cost is two places to look, which I reduce with one naming convention and the lineage docs.

**2. How do you make loads idempotent, and what happens when the publisher re-uploads a year?**
Each downloaded file gets a SHA-256 stored in a manifest. Unchanged files are skipped. Changed files replace their month partitions in silver, because MERGE on the key cannot delete rows the publisher removed. MERGE is only for same-file reruns. I tested it by loading a month twice and asserting the row counts were identical, and [what you saw when you compared the 2024 to 2026 ZIPs].

**3. Why Spark for a dataset this small?**
It is not needed for volume. Millions of rows a year fit in a single-node engine. I used it to practice the Databricks platform and the bronze/silver patterns I use elsewhere, and I say so in the README. The dbt layer does not depend on it.

**4. What is the grain of `fct_trips`, and how do you handle station changes?**
One row per trip, keyed by `trip_id`. Stations are a type-2 dimension derived from observed ID/name pairs, with `valid_from` and `valid_to` computed from first and last seen, so a fact joins to the station version in effect at trip start. I did it in SQL rather than a dbt snapshot because the source is not a series of point-in-time extracts.

**5. Which of your tests caught real problems, and how did you pick severities?**
Name only failures you actually saw, for example [your finding from the duration, station-ID or reject-share checks]. If you saw none, say so, and describe how you proved each test can fail with a fixture. Error means the data contradicts its own contract (duplicate key, duration that contradicts the timestamps). Warn means a known property of the source (orphan station IDs under a threshold). Thresholds came from the data profile, and I recorded the reasoning.

**6. Tell me about the timezone handling.**
I treated timestamps as an untested assumption. I checked whether any trip starts inside the spring-forward gap, which tells you if the stored values are local wall time. The weather file is labelled local standard time [confirm on your file], so I joined on a standard-time hour key. A join that matches every row can still be off by one hour, so coverage alone is not a test. [State what your profile showed.]

**7. Walk me through the Airflow DAG, and what would change in production.**
A short-circuit task compares checksums and last-modified. If nothing changed, the run ends. Otherwise: extract, upload to the Volume, run the Databricks job, run `dbt build` in an isolated environment, then a quality gate. Tasks are idempotent, so retries are safe, and backfills pass a month parameter. In production I would use a Celery or Kubernetes executor, a real secrets backend instead of an `.env` file, a service principal, alerting and SLAs. I have not run those parts.

**8. Describe your CI/CD, and how you worked around the free-tier limits.**
On pull request: lint, secret scan and unit tests with no secrets, `dbt parse`, then a warehouse job that builds only changed models and their children into a per-PR schema on a small sample, deferring to the production manifest. A concurrency group serializes runs because there is one warehouse and an unpublished quota. Fork PRs get no secrets. On merge: bundle deploy, `dbt build`, and the new manifest is stored for the next PR. In a real org I would replace the PAT with a service principal and OIDC.

**9. How does this map to game telemetry, and what does it not cover?**
Trips are sessions, user type is a player segment, bike model is a platform, stations are map regions, weather is external context, restated files are backfills, and `Trip Id` plays the role of an event ID for dedupe. It does not cover raw event streams, user or player IDs (so no retention or cohorts), streaming, or high-cardinality clickstream. I do not claim telemetry experience from this project.

**10. You have no Glue or Redshift experience. How would you port this?**
I have not run either, and I would not claim to. The dbt models would port by swapping the adapter, but materialization configs (distribution and sort keys), SQL functions and Delta-specific features such as `replaceWhere` would need rework. Glue would replace my extractor and PySpark notebooks as the managed Spark and ETL layer, Redshift would be the warehouse, and Airflow has AWS provider packages. I would start with a one-week spike on one table and one DAG task, and I recorded the port as a roadmap item, not a claim.

---

## 11. Assumptions I made instead of asking

1. The repo is public on your personal GitHub, and Databricks Free Edition uses a personal email, not an employer account.
2. You have a laptop that can run Docker with at least 8 GB available for it (Airflow's docs recommend at least 4 GB, ideally 8).
3. Backfill window is 2023 to 2026, chosen to include a likely schema change cheaply.
4. Weather uses station 51459 until you find a nearer station with hourly data.
5. dbt v1.x, with versions pinned at setup. PAT authentication. Official Airflow Compose, falling back to `airflow standalone` if RAM or Docker is the problem.
6. 8 hours a week for 4 weeks, with a fifth week as buffer.

**Unverified items, each covered by a gate:** reaching the source hosts from Databricks (G4), PAT with CLI and bundles on Free Edition (G3), local dbt against Free Edition (G2), scheduled jobs and REST triggers (G5), the Bike Share column lists, timestamp timezone and `Model` column (G6), the ECCC LST label (G6), and dbt unit-test, microbatch and parse-without-connection behaviour on your pinned versions (Week 2 and 3).

---

## 12. Sources

Databricks and dbt
- Free Edition limitations: https://docs.databricks.com/aws/en/getting-started/free-edition-limitations
- Serverless limitations: https://learn.microsoft.com/en-us/azure/databricks/compute/serverless/limitations
- Outbound access discussion: https://community.databricks.com/t5/databricks-free-edition-help/nookup-in-web-console/m-p/146552
- dbt with Free Edition (Starter Warehouse): https://community.databricks.com/t5/administration-architecture/dbt-databrics/m-p/133803/highlight/true
- dbt platform with PAT on Free Edition: https://dev.classmethod.jp/articles/databricks-dbt-platform/
- Free Edition and bundles/CLI auth: https://community.databricks.com/t5/get-started-discussions/free-edition-and-databricks-asset-bundles/td-p/122137
- CLI upload to a Volume on Free Edition: https://community.databricks.com/t5/community-articles/episode-1-getting-data-in-learning-databricks-one-brick-at-a/td-p/132759
- dbt Databricks setup: https://docs.getdbt.com/docs/local/connect-data-platform/databricks-setup.md
- dbt v2 and v1 status: https://www.getdbt.com/blog/fivetran-dbt-labs-announces-new-capabilities-to-make-enterprise-data-agent-ready-at-dbt-summit
- Adapter availability (DuckDB GA): https://www.getdbt.com/blog/dbt-summit-2026-product-announcements
- Airflow with Databricks jobs: https://docs.databricks.com/aws/en/jobs/how-to/use-airflow-with-jobs

Airflow
- Docker Compose: https://airflow.apache.org/docs/apache-airflow/3.2.2/howto/docker-compose/index.html
- Quick start / standalone: https://airflow.apache.org/docs/apache-airflow/3.4.0/start.html

Data
- Bike Share metadata: https://ckan0.cf.opendata.inter.prod-toronto.ca/api/3/action/package_show?id=bike-share-toronto-ridership-data
- TTC subway metadata: https://ckan0.cf.opendata.inter.prod-toronto.ca/api/3/action/package_show?id=ttc-subway-delay-data
- TTC bus metadata: https://ckan0.cf.opendata.inter.prod-toronto.ca/api/3/action/package_show?id=ttc-bus-delay-data
- 311 metadata: https://ckan0.cf.opendata.inter.prod-toronto.ca/api/3/action/package_show?id=311-service-requests-customer-initiated
- 2017 duration outliers (City of Toronto Open Data post): https://medium.com/open-data-toronto/exploring-toronto-bike-share-ridership-using-python-5c0e79fad442
- Bike Share schema notes (third party): https://zain-ghias.github.io/projects/bikeshare/index.html
- Bike Share ridership totals: https://en.wikipedia.org/wiki/Bike_Share_Toronto
- TTC data gaps and unmapped codes: https://stevemunro.ca/2026/06/27/reviewing-ttc-surface-delay-data-2025-2026/
- ECCC hourly technical documentation: https://www.canada.ca/en/environment-climate-change/services/climate-change/canadian-centre-climate-services/display-download/technical-documentation-hourly-data.html
- ECCC licence (catalogue record): https://catalogue.ec.gc.ca/geonetwork/srv/api/records/df2e6e1a-6057-4c4d-a509-94aa57705a8c
- ECCC licence agreement: https://climate.weather.gc.ca/prods_servs/attachment1_e.html
- Toronto Intl A station 51459: https://www.eas.ualberta.ca/jdwilson/EAS372_15/exams/yyz_dailydata_Feb2014.pdf


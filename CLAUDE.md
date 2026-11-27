# CLAUDE.md: project context for Claude Code

## What this repo is
A public portfolio project that Anson (data engineer, 8+ years SQL Server/SSIS/Fabric, new to Databricks, dbt and Airflow) must be able to defend line by line in interviews for Lead Analytics Engineer roles. The posting asks for dbt or SQLMesh, Airflow, Python, AWS Glue and Redshift, Git, and testable, repeatable database development.

Data: Toronto Bike Share trips (yearly ZIPs, City of Toronto Open Data, OGL-Toronto) plus Environment Canada hourly weather (station 51459, Toronto Intl A) as enrichment.

Pipeline: public files -> landing (Unity Catalog Volume) -> bronze (append-only Delta) -> silver (PySpark, typed/deduped, rejects table) -> dbt marts -> Airflow orchestration -> GitHub Actions CI/CD -> data quality tests throughout.

## Read first
`docs/PLAN.md` is the full plan: scope critique, verified constraints, architecture and table grains, week-by-week plan with definitions of done, repo layout, test plan, CI/CD design, resume rules and interview Q&A. It is the source of truth. If code and plan disagree, say so and ask which wins; record the decision in `docs/decisions/` as a short ADR.

## Build order (do not skip ahead)
1. Day-1 gates G1 to G6 (see PLAN.md section 5). Nothing real gets built until they pass or the fallback is chosen.
2. Ingestion and Databricks bronze/silver
3. dbt models
4. Data quality tests
5. Airflow (local Docker, pinned versions)
6. CI/CD (a lint plus `dbt parse` skeleton goes in during week 1)

## Hard rules
- **No invented claims.** A tool is listed in the README or resume only if it runs end to end in this repo. Never claim Glue, Redshift, SQLMesh, dbt Cloud, "production" use or game telemetry experience.
- **Do not guess facts about the data.** Column names, timestamp timezones, row counts and restatement behaviour are unverified until profiled from the downloaded files. Profile first, then code. Put findings in `docs/evidence/`.
- **Databricks Free Edition limits:** serverless only, one 2X-Small SQL warehouse shared by everything, unpublished quota, outbound internet limited to trusted domains (assume source hosts are unreachable from Databricks, so download in Python and upload to a Volume), non-commercial use. Auth is a PAT (OAuth reportedly fails for CLI/bundles). Check any new feature against these limits before using it.
- **Layer boundaries:** PySpark owns source-specific mess (schema drift, parsing, dedupe, quarantine, restated files). dbt owns business modelling, tests, docs and lineage. DDL lives apart from load logic.
- **Restated files:** use month-partition replace (`replaceWhere` or delete-insert), not MERGE, because MERGE cannot delete rows the publisher removed. Detect change with a `last_modified` plus SHA-256 manifest.
- **dbt:** v1.x (`dbt-core` plus `dbt-databricks`), incremental `merge` with `unique_key`. Check current version pins at setup rather than trusting the plan.
- **Secrets:** PAT and tokens only in env vars, `.env` (gitignored) or GitHub secrets. Never commit raw data, tokens or `profiles.yml`.
- **Fallback:** if gates G2 or G3 fail, switch to `dbt-duckdb` locally and drop every Databricks claim.

## How to work with Anson
- He writes the hard parts himself so he can explain them. Explain *why* before big code, keep diffs small, and flag anything he could not defend in an interview.
- Challenge weak decisions directly; do not just agree. State assumptions and mark anything unverified.
- Prefer boring, testable, repeatable over clever. Every model and notebook needs a test or a check.
- Evidence matters: commit run logs, `dbt docs` output and screenshots under `docs/evidence/` because the Free Edition account may disappear.

## Commands
- Download raw data: `python download_data.py` (writes `data/raw/`, gitignored, plus `manifest.csv` with SHA-256)
- Everything else: add here as it comes into existence (dbt, bundle deploy, `docker compose up`, pytest, lint).

## Status
Update this section at the end of each session.
- [ ] Day-1 gates G1 to G6
- [ ] Raw data downloaded and profiled (column lists per year, timezone check)
- [ ] Bronze/silver
- [ ] dbt
- [ ] DQ tests
- [ ] Airflow
- [ ] CI/CD

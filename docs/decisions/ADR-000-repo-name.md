# ADR-000: Repository name

- Status: accepted
- Date: 2026-11-27

## Context
PLAN.md section 6 names the repo `toronto-telemetry-lakehouse`. Two problems:
- "Telemetry" suggests game or device telemetry experience, which the project rules forbid claiming. Bike trips are trip records.
- "Lakehouse" is Databricks architecture vocabulary. If gates G2/G3 fail and the project falls back to `dbt-duckdb`, the name would claim something the repo no longer does.

## Decision
Name the repo `toronto-bikeshare-pipeline`. It describes what the repo does and stays accurate on either path.

## Consequences
PLAN.md section 6 is updated to match. The repo can be renamed on GitHub later (GitHub redirects old URLs), but avoid doing so once it is on a resume.

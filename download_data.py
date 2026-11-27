"""Download raw data for the Toronto Bike Share lakehouse project.

Usage (from the repo root):
    python download_data.py            # everything
    python download_data.py --start 2025-01   # weather from a given month

Writes to data/raw/ (gitignore this folder; never commit raw data).
Standard library only. Safe to re-run: existing valid files are skipped.
Produces data/raw/manifest.csv with size and SHA-256 per file (this is the
change-detection manifest the pipeline design relies on).
"""

import argparse
import csv
import datetime as dt
import hashlib
import io
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

RAW = Path("data/raw")
UA = {"User-Agent": "bikeshare-lakehouse-portfolio/0.1 (personal learning project)"}

BIKE_BASE = (
    "https://opendata.toronto.ca/toronto.parking.authority/"
    "bike-share-toronto-ridership-data/bikeshare-ridership-{year}.zip"
)
BIKE_YEARS = [2023, 2024, 2025, 2026]
README_URL = (
    "https://ckan0.cf.opendata.inter.prod-toronto.ca/dataset/"
    "7e876c24-177c-4605-9cef-e50dd74c617f/resource/"
    "ad78f9f7-d4f2-42a1-9a1c-61dbc83f84c8/download/"
    "bikeshare-ridership-readme.xlsx"
)

# ECCC hourly data, Toronto Intl A (station 51459). One CSV per month.
WX_URL = (
    "https://climate.weather.gc.ca/climate_data/bulk_data_e.html"
    "?format=csv&stationID=51459&Year={y}&Month={m}&Day=1&timeframe=1"
    "&submit=Download+Data"
)
WX_START = (2023, 1)


def fetch(url, timeout=120):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def sha256(b):
    return hashlib.sha256(b).hexdigest()


def valid_zip(path):
    try:
        with zipfile.ZipFile(path) as z:
            return z.testzip() is None
    except zipfile.BadZipFile:
        return False


def months(start, end):
    y, m = start
    while (y, m) <= end:
        yield y, m
        m += 1
        if m == 13:
            y, m = y + 1, 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", help="weather start month, YYYY-MM")
    args = ap.parse_args()
    start = WX_START
    if args.start:
        y, m = args.start.split("-")
        start = (int(y), int(m))

    (RAW / "bikeshare").mkdir(parents=True, exist_ok=True)
    (RAW / "weather").mkdir(parents=True, exist_ok=True)
    rows, failures = [], []

    # --- Bike Share yearly ZIPs + readme ---
    for year in BIKE_YEARS:
        dest = RAW / "bikeshare" / f"bikeshare-ridership-{year}.zip"
        if dest.exists() and valid_zip(dest):
            print(f"skip   {dest.name} (already valid)")
        else:
            print(f"fetch  {dest.name} ...", flush=True)
            try:
                dest.write_bytes(fetch(BIKE_BASE.format(year=year), timeout=600))
            except Exception as e:  # report, keep going
                failures.append((dest.name, repr(e)))
                print(f"  FAILED: {e}")
                continue
            if not valid_zip(dest):
                failures.append((dest.name, "not a valid zip"))
                print("  FAILED: not a valid zip")
                continue
        rows.append((str(dest), dest.stat().st_size, sha256(dest.read_bytes())))

    rd = RAW / "bikeshare" / "bikeshare-ridership-readme.xlsx"
    if not rd.exists():
        try:
            rd.write_bytes(fetch(README_URL))
        except Exception as e:
            failures.append((rd.name, repr(e)))
    if rd.exists():
        rows.append((str(rd), rd.stat().st_size, sha256(rd.read_bytes())))

    # --- ECCC hourly weather, one CSV per month ---
    today = dt.date.today()
    for y, m in months(start, (today.year, today.month)):
        dest = RAW / "weather" / f"eccc-51459-{y}-{m:02d}.csv"
        is_current = (y, m) == (today.year, today.month)
        if dest.exists() and not is_current:
            rows.append((str(dest), dest.stat().st_size, sha256(dest.read_bytes())))
            continue
        try:
            body = fetch(WX_URL.format(y=y, m=m))
            head = body[:400].decode("utf-8-sig", errors="replace")
            if "Date/Time" not in head:
                raise ValueError("response is not the expected CSV (no 'Date/Time' header)")
            dest.write_bytes(body)
            print(f"ok     {dest.name}  {len(body):,} bytes")
            rows.append((str(dest), len(body), sha256(body)))
        except Exception as e:
            failures.append((dest.name, repr(e)))
            print(f"FAILED {dest.name}: {e}")
        time.sleep(1.0)  # be polite to the ECCC server

    with open(RAW / "manifest.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["path", "bytes", "sha256"])
        w.writerows(rows)

    # --- Quick profile of the first Bike Share CSV in each ZIP ---
    print("\nBike Share contents (header row of each CSV):")
    for z in sorted((RAW / "bikeshare").glob("*.zip")):
        with zipfile.ZipFile(z) as zf:
            names = zf.namelist()
            print(f"\n{z.name}: {len(names)} file(s)")
            for n in names[:3]:
                with zf.open(n) as fh:
                    first = io.TextIOWrapper(fh, encoding="utf-8-sig").readline().strip()
                print(f"  {n}\n    {first}")

    print(f"\nDone. {len(rows)} files in manifest, {len(failures)} failure(s).")
    for name, err in failures:
        print(f"  FAILED {name}: {err}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()

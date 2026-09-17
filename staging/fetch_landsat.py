"""
staging/fetch_landsat.py
OWNER: data acquisition

Fetches Landsat Collection 2 Level-2 scenes covering the Amaravati AOI via
the USGS M2M (Machine-to-Machine) API. Free, requires a free USGS EROS
account (no credit card) -- register at https://ers.cr.usgs.gov/register
and request M2M API access.

Landsat 8 (since Feb 2013) and Landsat 9 (since Sep 2021) give denser
temporal coverage than Sentinel-2 alone for the pre-construction (2015-16)
and freeze (2020-22) windows, and act as a cross-sensor check.

Same date-target-then-nearest-real-scene pattern as fetch_sentinel2.py.
By default reuses TARGET_DATES from fetch_sentinel2 so both sensors are
matched to the same timeline windows -- pass --dates-file to use a separate
list if you want denser Landsat-only backfill (e.g. monthly across
2015-2025) since Landsat has been up long enough for full backfill.
"""
import argparse
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from data.aoi.aoi_utils import aoi_bbox  # noqa: E402
from staging.fetch_sentinel2 import TARGET_DATES  # noqa: E402

M2M_API_URL = "https://m2m.cr.usgs.gov/api/api/json/stable"
DATASET_NAME = "landsat_ot_c2_l2"  # Landsat 8-9 OLI/TIRS Collection 2 Level-2
DEFAULT_SEARCH_WINDOW_DAYS = 15
DEFAULT_MAX_CLOUD_PCT = 20


def load_target_dates(dates_file: str | None):
    if dates_file:
        with open(dates_file) as f:
            return json.load(f)
    return TARGET_DATES


def m2m_login(session, username: str, token: str):
    resp = session.post(f"{M2M_API_URL}/login-token",
                         json={"username": username, "token": token}, timeout=30)
    resp.raise_for_status()
    return resp.json()["data"]  # API key for subsequent calls


def search_scenes_for_date(session, api_key: str, aoi_bounds, target_date: str,
                            window_days: int, max_cloud: float):
    center = datetime.strptime(target_date, "%Y-%m-%d")
    start = (center - timedelta(days=window_days)).strftime("%Y-%m-%d")
    end = (center + timedelta(days=window_days)).strftime("%Y-%m-%d")
    minx, miny, maxx, maxy = aoi_bounds
    payload = {
        "datasetName": DATASET_NAME,
        "sceneFilter": {
            "spatialFilter": {
                "filterType": "mbr",
                "lowerLeft": {"latitude": miny, "longitude": minx},
                "upperRight": {"latitude": maxy, "longitude": maxx},
            },
            "acquisitionFilter": {"start": start, "end": end},
            "cloudCoverFilter": {"min": 0, "max": int(max_cloud), "includeUnknown": False},
        },
        "maxResults": 10,
        "sortDirection": "ASC",
    }
    resp = session.post(f"{M2M_API_URL}/scene-search",
                         json=payload, headers={"X-Auth-Token": api_key}, timeout=60)
    resp.raise_for_status()
    results = resp.json()["data"]["results"]
    if not results:
        return None
    return sorted(results, key=lambda r: r.get("cloudCover", 999))[0]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--aoi", choices=["core", "wide"], default="core")
    p.add_argument("--window-days", type=int, default=DEFAULT_SEARCH_WINDOW_DAYS)
    p.add_argument("--max-cloud", type=float, default=DEFAULT_MAX_CLOUD_PCT)
    p.add_argument("--dates-file", default=None,
                    help="Optional JSON file of {window_name: [dates]} to override TARGET_DATES")
    p.add_argument("--username", default=None, help="USGS EROS username (or set USGS_USERNAME env var)")
    p.add_argument("--token", default=None, help="USGS M2M application token (or set USGS_TOKEN env var)")
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()

    import os
    try:
        import requests
    except ImportError:
        sys.exit("pip install requests before running this script.")

    username = args.username or os.environ.get("USGS_USERNAME")
    token = args.token or os.environ.get("USGS_TOKEN")
    if not args.dry_run and not (username and token):
        sys.exit("Set --username/--token or USGS_USERNAME/USGS_TOKEN env vars "
                  "(free account at https://ers.cr.usgs.gov/register), or pass --dry-run.")

    aoi_bounds = aoi_bbox(args.aoi)
    target_dates = load_target_dates(args.dates_file)
    session = requests.Session()
    api_key = None
    if not args.dry_run:
        api_key = m2m_login(session, username, token)

    manifest_lines = []
    for window_name, dates in target_dates.items():
        for target_date in dates:
            print(f"[{window_name}] searching Landsat near {target_date} ...")
            if args.dry_run:
                manifest_lines.append(f"| {window_name} | {target_date} | DRY-RUN (no search) | - |")
                continue
            try:
                best = search_scenes_for_date(
                    session, api_key, aoi_bounds, target_date, args.window_days, args.max_cloud
                )
            except Exception as e:
                print(f"  ERROR: {e}", file=sys.stderr)
                continue
            if not best:
                manifest_lines.append(f"| {window_name} | {target_date} | NOT FOUND | - |")
                continue
            entity_id = best.get("entityId", "UNKNOWN")
            acq_date = best.get("temporalCoverage", {}).get("startDate", "")
            print(f"  -> {entity_id}")
            manifest_lines.append(f"| {window_name} | {target_date} | {entity_id} | {acq_date} |")

    if api_key:
        session.post(f"{M2M_API_URL}/logout", headers={"X-Auth-Token": api_key}, timeout=10)

    manifest_path = Path(__file__).parent / "download_manifest.md"
    with open(manifest_path, "a") as f:
        f.write(f"\n## Landsat fetch run {datetime.utcnow().isoformat()}Z (aoi={args.aoi})\n\n")
        f.write("| window | target_date | entity_id | acquisition_time |\n|---|---|---|---|\n")
        f.write("\n".join(manifest_lines) + "\n")
    print(f"\nManifest updated: {manifest_path}")


if __name__ == "__main__":
    main()

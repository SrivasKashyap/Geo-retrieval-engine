"""
staging/fetch_sentinel1.py
OWNER: data acquisition

Fetches Sentinel-1 SAR (GRD, IW mode) scenes covering the Amaravati AOI from
the Copernicus Data Space Ecosystem, same catalogue/auth as fetch_sentinel2.py.

SAR is cloud-independent, so it's most useful here as a secondary confirmation
signal for construction change detection (backscatter jumps on new concrete/
built structures) rather than for the primary semantic-retrieval corpus, which
is optical (RemoteCLIP was trained on optical imagery). Optional for the MVP;
wire in only if time allows per COMPUTE POLICY.

Same date-target-then-nearest-real-scene pattern as fetch_sentinel2.py --
reuses TARGET_DATES from that module rather than duplicating the list.
"""
import argparse
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from data.aoi.aoi_utils import aoi_bbox  # noqa: E402
from staging.fetch_sentinel2 import TARGET_DATES, CDSE_CATALOGUE_URL  # noqa: E402

DEFAULT_SEARCH_WINDOW_DAYS = 15


def build_bbox_wkt(aoi: str) -> str:
    minx, miny, maxx, maxy = aoi_bbox(aoi)
    return f"POLYGON(({minx} {miny},{maxx} {miny},{maxx} {maxy},{minx} {maxy},{minx} {miny}))"


def search_scenes_for_date(session, aoi_wkt: str, target_date: str, window_days: int):
    center = datetime.strptime(target_date, "%Y-%m-%d")
    start = (center - timedelta(days=window_days)).strftime("%Y-%m-%dT00:00:00.000Z")
    end = (center + timedelta(days=window_days)).strftime("%Y-%m-%dT23:59:59.999Z")
    filt = (
        f"Collection/Name eq 'SENTINEL-1' and "
        f"OData.CSC.Intersects(area=geography'SRID=4326;{aoi_wkt}') and "
        f"ContentDate/Start gt {start} and ContentDate/Start lt {end} and "
        f"contains(Name,'IW') and contains(Name,'GRD')"
    )
    params = {"$filter": filt, "$orderby": "ContentDate/Start asc", "$top": 20}
    resp = session.get(CDSE_CATALOGUE_URL, params=params, timeout=60)
    resp.raise_for_status()
    results = resp.json().get("value", [])
    return results[0] if results else None


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--aoi", choices=["core", "wide"], default="core")
    p.add_argument("--window-days", type=int, default=DEFAULT_SEARCH_WINDOW_DAYS)
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()

    try:
        import requests
    except ImportError:
        sys.exit("pip install requests before running this script.")

    aoi_wkt = build_bbox_wkt(args.aoi)
    session = requests.Session()
    manifest_lines = []

    for window_name, dates in TARGET_DATES.items():
        for target_date in dates:
            print(f"[{window_name}] searching S1 near {target_date} ...")
            try:
                best = search_scenes_for_date(session, aoi_wkt, target_date, args.window_days)
            except Exception as e:
                print(f"  ERROR: {e}", file=sys.stderr)
                continue
            if not best:
                manifest_lines.append(f"| {window_name} | {target_date} | NOT FOUND | - |")
                continue
            scene_id = best.get("Name", "UNKNOWN")
            acq_date = best.get("ContentDate", {}).get("Start", "")
            print(f"  -> {scene_id}")
            manifest_lines.append(f"| {window_name} | {target_date} | {scene_id} | {acq_date} |")
            if not args.dry_run:
                print("  (download step: OAuth2 token + streamed GET, see README)")

    manifest_path = Path(__file__).parent / "download_manifest.md"
    with open(manifest_path, "a") as f:
        f.write(f"\n## Sentinel-1 fetch run {datetime.utcnow().isoformat()}Z (aoi={args.aoi})\n\n")
        f.write("| window | target_date | scene_id | acquisition_time |\n|---|---|---|---|\n")
        f.write("\n".join(manifest_lines) + "\n")
    print(f"\nManifest updated: {manifest_path}")


if __name__ == "__main__":
    main()

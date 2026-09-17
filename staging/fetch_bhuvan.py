"""
staging/fetch_bhuvan.py
OWNER: data acquisition

Fetches NRSC Bhuvan / Bhoonidhi LULC (Land Use Land Cover) reference layers
for the Amaravati AOI. Used as an auxiliary ground-truth-ish layer for
sanity-checking classical change detection (e.g. does a detected
"clearance" line up with an LULC transition from agriculture to
built-up?), not as a primary imagery source.

Bhuvan does not have a single stable public REST download API the way
CDSE/M2M do -- access is generally via the Bhuvan WMS/WFS services for
visualization, or manual request via Bhoonidhi (https://bhoonidhi.nrsc.gov.in)
for LULC vector/raster product downloads. This script implements the WMS/WFS
path (scriptable, no manual clicks) and documents the Bhoonidhi manual
fallback for products WMS doesn't expose.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from data.aoi.aoi_utils import aoi_bbox  # noqa: E402

# Bhuvan WMS endpoint for LULC layers (NRSC). Layer names must be confirmed
# against the current Bhuvan WMS GetCapabilities response -- they change
# across LULC product versions (e.g. LULC50K, AWiFS-based annual LULC).
BHUVAN_WMS_BASE = "https://bhuvan-vec1.nrsc.gov.in/bhuvan/wms"


def get_capabilities(session):
    params = {"service": "WMS", "version": "1.1.1", "request": "GetCapabilities"}
    resp = session.get(BHUVAN_WMS_BASE, params=params, timeout=30)
    resp.raise_for_status()
    return resp.text


def fetch_lulc_geotiff(session, aoi: str, layer_name: str, out_path: Path,
                        width=2048, height=2048):
    minx, miny, maxx, maxy = aoi_bbox(aoi)
    params = {
        "service": "WMS",
        "version": "1.1.1",
        "request": "GetMap",
        "layers": layer_name,
        "bbox": f"{minx},{miny},{maxx},{maxy}",
        "width": width,
        "height": height,
        "srs": "EPSG:4326",
        "format": "image/geotiff",
    }
    resp = session.get(BHUVAN_WMS_BASE, params=params, timeout=120)
    resp.raise_for_status()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(resp.content)
    return out_path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--aoi", choices=["core", "wide"], default="core")
    p.add_argument("--layer", default=None,
                    help="Bhuvan WMS layer name. If omitted, only prints "
                         "GetCapabilities so you can find the current LULC layer name.")
    p.add_argument("--out", default="data/raw/bhuvan/lulc.tif")
    args = p.parse_args()

    try:
        import requests
    except ImportError:
        sys.exit("pip install requests before running this script.")

    session = requests.Session()

    if not args.layer:
        print("No --layer given. Fetching GetCapabilities so you can pick a layer name:")
        try:
            caps = get_capabilities(session)
            print(caps[:3000])
            print("... (truncated -- search this XML for LULC layer <Name> entries)")
        except Exception as e:
            print(f"Could not reach Bhuvan WMS ({e}). Fall back to manual download via "
                  f"https://bhoonidhi.nrsc.gov.in for the LULC product covering Amaravati, "
                  f"AP, and record it in staging/download_manifest.md by hand.")
        return

    out_path = Path(args.out)
    print(f"Fetching layer '{args.layer}' for aoi={args.aoi} ...")
    try:
        fetch_lulc_geotiff(session, args.aoi, args.layer, out_path)
        print(f"Saved: {out_path}")
    except Exception as e:
        print(f"WMS fetch failed ({e}). Fall back to manual Bhoonidhi download; "
              f"record the product ID/date in staging/download_manifest.md by hand.")


if __name__ == "__main__":
    main()

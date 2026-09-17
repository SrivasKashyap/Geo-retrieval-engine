"""
Shared AOI loader. Every script in this repo that needs the AOI geometry
imports from here instead of hardcoding coordinates.

Usage:
    from data.aoi.aoi_utils import load_aoi, aoi_bbox

    geom = load_aoi("core")          # shapely geometry, WGS84
    minx, miny, maxx, maxy = aoi_bbox("core")
"""
import json
from pathlib import Path

AOI_DIR = Path(__file__).parent

AOI_FILES = {
    "core": AOI_DIR / "amaravati_core.geojson",
    "wide": AOI_DIR / "amaravati_wide.geojson",
}


def load_aoi_geojson(which: str = "core") -> dict:
    """Return the raw GeoJSON dict for the requested AOI ('core' or 'wide')."""
    if which not in AOI_FILES:
        raise ValueError(f"Unknown AOI '{which}', expected one of {list(AOI_FILES)}")
    path = AOI_FILES[which]
    if not path.exists():
        raise FileNotFoundError(
            f"AOI file not found at {path}. This file is the single source of "
            f"truth for AOI geometry across the repo -- do not hardcode coordinates "
            f"elsewhere; fix/restore this file instead."
        )
    with open(path) as f:
        return json.load(f)


def load_aoi(which: str = "core"):
    """Return a shapely geometry for the requested AOI. Requires shapely."""
    from shapely.geometry import shape

    gj = load_aoi_geojson(which)
    return shape(gj["features"][0]["geometry"])


def aoi_bbox(which: str = "core"):
    """Return (minx, miny, maxx, maxy) in WGS84 lon/lat for the requested AOI."""
    geom = load_aoi(which)
    return geom.bounds


def aoi_center(which: str = "core"):
    """Return (lat, lon) center as recorded in the GeoJSON properties."""
    gj = load_aoi_geojson(which)
    props = gj["features"][0]["properties"]
    return props["center_lat"], props["center_lon"]

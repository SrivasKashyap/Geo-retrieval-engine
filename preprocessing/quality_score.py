"""
preprocessing/quality_score.py
OWNER: preprocessing pipeline

Per-tile quality score: cloud %, shadow %, valid-pixel % -- feeds both the
tile metadata written to the DB (api/db/schema.sql:tiles) and
confidence/confidence_score.py (registration-residual + quality combine
into the final analyst-facing confidence number).
"""
import argparse
import json
from dataclasses import dataclass, asdict

import numpy as np

from preprocessing.cloud_mask import SCL_MASK_VALUES, SCL_CLOUD_SHADOW, SCL_SNOW_ICE


@dataclass
class TileQuality:
    tile_id: str
    valid_pct: float
    cloud_pct: float
    shadow_pct: float
    snow_pct: float
    usable: bool  # convenience flag: valid_pct above threshold


def score_from_scl(tile_id: str, scl_band: np.ndarray, min_valid_pct: float = 60.0) -> TileQuality:
    total = scl_band.size
    cloud_pct = 100 * np.isin(scl_band, [8, 9, 10]).sum() / total
    shadow_pct = 100 * (scl_band == SCL_CLOUD_SHADOW).sum() / total
    snow_pct = 100 * (scl_band == SCL_SNOW_ICE).sum() / total
    valid_pct = 100 * (~np.isin(scl_band, list(SCL_MASK_VALUES))).sum() / total
    return TileQuality(
        tile_id=tile_id,
        valid_pct=round(float(valid_pct), 2),
        cloud_pct=round(float(cloud_pct), 2),
        shadow_pct=round(float(shadow_pct), 2),
        snow_pct=round(float(snow_pct), 2),
        usable=bool(valid_pct >= min_valid_pct),
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("tile", help="Path to a tile GeoTIFF containing an SCL band")
    p.add_argument("--scl-band-index", type=int, required=True)
    p.add_argument("--min-valid-pct", type=float, default=60.0)
    p.add_argument("--out", default=None, help="Optional path to write quality JSON")
    args = p.parse_args()

    import rasterio
    from pathlib import Path

    with rasterio.open(args.tile) as src:
        scl = src.read(args.scl_band_index)
        tile_id = Path(args.tile).stem

    q = score_from_scl(tile_id, scl, args.min_valid_pct)
    out = json.dumps(asdict(q), indent=2)
    print(out)
    if args.out:
        Path(args.out).write_text(out)


if __name__ == "__main__":
    main()

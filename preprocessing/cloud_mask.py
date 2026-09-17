"""
preprocessing/cloud_mask.py
OWNER: preprocessing pipeline

Cloud/shadow/snow masking, local CPU only (the "s2cloudless" reference in
the filename/PROVENANCE.md is a lightweight gradient-boosted classifier,
not a deep model -- it runs fine on CPU in milliseconds per tile).

Primary path: Sentinel-2 L2A Scene Classification Layer (SCL) band, which
ships with every L2A product for free and needs no extra model -- values
3 (cloud shadow), 8/9 (cloud medium/high probability), 10 (thin cirrus),
11 (snow/ice) are masked out.

Secondary/fallback path: s2cloudless (sentinel2-cloud-detector package)
for products/sensors without an SCL band (e.g. Landsat uses its own QA_PIXEL
band instead -- handled separately, see mask_landsat_qa below).
"""
import argparse
import numpy as np

SCL_CLOUD_SHADOW = 3
SCL_CLOUD_MEDIUM = 8
SCL_CLOUD_HIGH = 9
SCL_THIN_CIRRUS = 10
SCL_SNOW_ICE = 11

SCL_MASK_VALUES = {SCL_CLOUD_SHADOW, SCL_CLOUD_MEDIUM, SCL_CLOUD_HIGH, SCL_THIN_CIRRUS, SCL_SNOW_ICE}


def mask_from_scl(scl_band: np.ndarray) -> np.ndarray:
    """Return a boolean valid-pixel mask (True = usable) from a Sentinel-2 SCL band."""
    return ~np.isin(scl_band, list(SCL_MASK_VALUES))


def mask_landsat_qa(qa_pixel_band: np.ndarray) -> np.ndarray:
    """Return a boolean valid-pixel mask from a Landsat Collection 2 QA_PIXEL
    band using its bit-packed cloud/shadow/cirrus/snow flags (bits 1-5)."""
    cloud_dilated = (qa_pixel_band & (1 << 1)) != 0
    cirrus = (qa_pixel_band & (1 << 2)) != 0
    cloud = (qa_pixel_band & (1 << 3)) != 0
    cloud_shadow = (qa_pixel_band & (1 << 4)) != 0
    snow = (qa_pixel_band & (1 << 5)) != 0
    bad = cloud_dilated | cirrus | cloud | cloud_shadow | snow
    return ~bad


def mask_with_s2cloudless(band_stack: np.ndarray, threshold: float = 0.4) -> np.ndarray:
    """Fallback cloud mask via s2cloudless when no SCL/QA band is available.
    band_stack: (H, W, 13) TOA reflectance bands 1-12 + 8A as s2cloudless expects.
    Returns boolean valid-pixel mask (True = usable). CPU-only, fast."""
    from s2cloudless import S2PixelCloudDetector

    detector = S2PixelCloudDetector(threshold=threshold, average_over=4, dilation_size=2)
    cloud_prob = detector.get_cloud_probability_maps(band_stack[np.newaxis, ...])[0]
    return cloud_prob < threshold


def apply_mask(tile_path: str, mask: np.ndarray, out_path: str, nodata_value=0):
    """Write a masked copy of tile_path (invalid pixels set to nodata_value) to out_path."""
    import rasterio

    with rasterio.open(tile_path) as src:
        data = src.read()
        meta = src.meta.copy()

    masked = data.copy()
    for b in range(masked.shape[0]):
        masked[b][~mask] = nodata_value

    meta.update(nodata=nodata_value)
    with rasterio.open(out_path, "w", **meta) as dst:
        dst.write(masked)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("tile", help="Path to a reprojected tile GeoTIFF")
    p.add_argument("--scl-band-index", type=int, default=None,
                    help="Band index (1-based) of the SCL band in the tile, if present")
    p.add_argument("--out", default=None)
    args = p.parse_args()

    import rasterio
    with rasterio.open(args.tile) as src:
        if args.scl_band_index:
            scl = src.read(args.scl_band_index)
            mask = mask_from_scl(scl)
        else:
            raise SystemExit(
                "Pass --scl-band-index for the SCL-based path, or call "
                "mask_with_s2cloudless() directly for the fallback path -- "
                "see module docstring."
            )

    out_path = args.out or args.tile.replace(".tif", "_masked.tif")
    apply_mask(args.tile, mask, out_path)
    valid_pct = 100 * mask.mean()
    print(f"Valid pixels: {valid_pct:.1f}% -> {out_path}")


if __name__ == "__main__":
    main()

"""
preprocessing/compute_indices.py
OWNER: preprocessing pipeline

Classical band-math spectral indices per tile -- pure numpy, local CPU,
no model inference. These feed both change_detection/classical_change.py
and confidence/seasonal_baseline.py.

Sentinel-2 L2A 10m/20m band reference (surface reflectance, scaled 0-10000):
  B02=Blue, B03=Green, B04=Red, B08=NIR, B11=SWIR1, B12=SWIR2

NDVI = (NIR - Red) / (NIR + Red)                 -- vegetation
NDWI = (Green - NIR) / (Green + NIR)             -- open water (McFeeters)
NDBI = (SWIR1 - NIR) / (SWIR1 + NIR)             -- built-up / impervious surface
"""
import argparse
import numpy as np

EPS = 1e-6


def ndvi(nir: np.ndarray, red: np.ndarray) -> np.ndarray:
    return (nir - red) / (nir + red + EPS)


def ndwi(green: np.ndarray, nir: np.ndarray) -> np.ndarray:
    return (green - nir) / (green + nir + EPS)


def ndbi(swir1: np.ndarray, nir: np.ndarray) -> np.ndarray:
    return (swir1 - nir) / (swir1 + nir + EPS)


def compute_all_indices(band_dict: dict) -> dict:
    """band_dict: {'blue':..., 'green':..., 'red':..., 'nir':..., 'swir1':..., 'swir2':...}
    (as float arrays, any consistent scale). Returns {'ndvi':..., 'ndwi':..., 'ndbi':...}."""
    return {
        "ndvi": ndvi(band_dict["nir"], band_dict["red"]),
        "ndwi": ndwi(band_dict["green"], band_dict["nir"]),
        "ndbi": ndbi(band_dict["swir1"], band_dict["nir"]),
    }


def write_index_stack(tile_path: str, indices: dict, out_path: str):
    """Write ndvi/ndwi/ndbi as a 3-band float32 GeoTIFF, same geotransform as tile_path."""
    import rasterio

    with rasterio.open(tile_path) as src:
        meta = src.meta.copy()

    meta.update(count=3, dtype="float32", nodata=None)
    with rasterio.open(out_path, "w", **meta) as dst:
        dst.write(indices["ndvi"].astype("float32"), 1)
        dst.write(indices["ndwi"].astype("float32"), 2)
        dst.write(indices["ndbi"].astype("float32"), 3)
        dst.descriptions = ("ndvi", "ndwi", "ndbi")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("tile", help="Path to a reprojected, cloud-masked S2 tile "
                                 "(expects band order matching --band-map)")
    p.add_argument("--band-map", default="2:blue,3:green,4:red,8:nir,11:swir1,12:swir2",
                    help="1-based band index -> role mapping, comma separated")
    p.add_argument("--out", default=None)
    args = p.parse_args()

    import rasterio

    band_map = {}
    for pair in args.band_map.split(","):
        idx, role = pair.split(":")
        band_map[role] = int(idx)

    with rasterio.open(args.tile) as src:
        bands = {role: src.read(idx).astype("float32") for role, idx in band_map.items()}

    indices = compute_all_indices(bands)
    out_path = args.out or args.tile.replace(".tif", "_indices.tif")
    write_index_stack(args.tile, indices, out_path)
    print(f"Wrote NDVI/NDWI/NDBI stack -> {out_path}")


if __name__ == "__main__":
    main()

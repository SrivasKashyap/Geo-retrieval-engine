import rasterio
import numpy as np

def compute_indices(b_blue, b_green, b_red, b_nir, b_swir):
    # Avoid division by zero
    eps = 1e-8
    ndvi = (b_nir - b_red) / (b_nir + b_red + eps)
    ndwi = (b_green - b_nir) / (b_green + b_nir + eps)
    ndbi = (b_swir - b_nir) / (b_swir + b_nir + eps)
    return ndvi, ndwi, ndbi

def calculate_change_vectors(t1_path, t2_path):
    with rasterio.open(t1_path) as src1, rasterio.open(t2_path) as src2:
        # Read bands assuming 10m/20m stacked inputs or TCI
        img1 = src1.read().astype(np.float32)
        img2 = src2.read().astype(np.float32)

        # Simplified spectral magnitude difference across channels
        diff = img2 - img1
        cva_magnitude = np.sqrt(np.sum(diff ** 2, axis=0))

        return {
            "cva_magnitude_mean": float(np.mean(cva_magnitude)),
            "cva_magnitude_max": float(np.max(cva_magnitude)),
            "changed_pixels_pct": float(np.sum(cva_magnitude > 50.0) / cva_magnitude.size) * 100
        }

if __name__ == "__main__":
    print("Classical change detection module initialized.")
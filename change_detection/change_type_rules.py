def classify_change(d_ndvi, d_ndwi, d_ndbi):
    """
    d_ndvi: Delta NDVI (t2 - t1)
    d_ndwi: Delta NDWI (t2 - t1)
    d_ndbi: Delta NDBI (t2 - t1)
    """
    if d_ndbi > 0.15 and d_ndvi < -0.10:
        return "construction_development"
    elif d_ndvi < -0.20 and abs(d_ndbi) <= 0.15:
        return "land_clearing"
    elif d_ndwi > 0.15:
        return "water_expansion"
    elif d_ndwi < -0.15:
        return "water_recession"
    else:
        return "stable_no_significant_change"

if __name__ == "__main__":
    # Test case: NDVI dropped, NDBI spiked (Typical construction site)
    label = classify_change(d_ndvi=-0.25, d_ndwi=-0.05, d_ndbi=0.30)
    print(f"Test Classification Output: {label}")
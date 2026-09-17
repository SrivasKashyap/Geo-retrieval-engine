import numpy as np

def compute_confidence_score(cva_magnitude, d_ndvi, d_ndbi, cloud_pixel_pct=0.0, reg_residual_px=0.2):
    """
    Combines classical CVA magnitude, spectral index deltas, co-registration error,
    and cloud cover into a unified confidence metric [0.0 - 1.0].
    """
    # 1. Base change signal strength
    signal_strength = min(1.0, cva_magnitude / 100.0)
    
    # 2. Spectral validation (NDVI drop + NDBI spike confirms structural ground change)
    is_structural = (d_ndbi > 0.10) and (d_ndvi < -0.10)
    structure_weight = 1.2 if is_structural else 0.8
    
    # 3. Quality penalties
    cloud_penalty = max(0.0, 1.0 - (cloud_pixel_pct / 100.0))
    registration_penalty = max(0.5, 1.0 - (reg_residual_px * 0.2))
    
    # Combined confidence score calculation
    raw_score = signal_strength * structure_weight * cloud_penalty * registration_penalty
    final_confidence = float(np.clip(raw_score, 0.0, 1.0))
    
    return {
        "confidence_score": round(final_confidence, 4),
        "is_high_confidence": final_confidence >= 0.65,
        "classification_qualifier": "CONFIRMED_CHANGE" if final_confidence >= 0.65 else "SEASONAL_NOISE"
    }

if __name__ == "__main__":
    res = compute_confidence_score(cva_magnitude=85.0, d_ndvi=-0.22, d_ndbi=0.28, cloud_pixel_pct=1.2)
    print(f"Confidence Verification: {res}")
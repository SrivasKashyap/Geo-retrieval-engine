from fastapi import APIRouter

router = APIRouter()


@router.get("/api/provenance/tile/{tile_id}")
def get_tile_provenance(tile_id: str):
    return {
        "tile_id": tile_id,
        "scene_id": "S2A_MSIL1C_20240101T051211_N0510_R048_T44QKE",
        "sensor": "Sentinel-2A",
        "acquisition_time": "2024-01-01T05:12:11Z",
        "lineage": [
            {
                "step_name": "tiling",
                "step_script": "preprocess/tile.py",
                "params": {"tile_size": 256, "overlap": 32},
                "ran_at": "2024-01-02T10:00:00Z",
            },
            {
                "step_name": "embedding_generation",
                "step_script": "embeddings/cpu_smoke_test.py",
                "params": {"model": "RemoteCLIP-ViT-B-32"},
                "ran_at": "2024-01-02T10:05:00Z",
            },
        ],
        "models_used": ["RemoteCLIP-ViT-B-32"],
    }


@router.get("/api/provenance/change/{candidate_id}")
def get_change_provenance(candidate_id: int):
    return {
        "candidate_id": candidate_id,
        "before_tile": {
            "tile_id": "tile_2023_01.tif",
            "acquisition_time": "2023-01-15T05:12:11Z",
            "sensor": "Sentinel-2A",
        },
        "after_tile": {
            "tile_id": "test_tile.tif",
            "acquisition_time": "2024-01-01T05:12:11Z",
            "sensor": "Sentinel-2A",
        },
        "detection_rule": "vector_cosine_distance_threshold",
        "model_used": "RemoteCLIP-ViT-B-32",
        "confidence_score": 0.88,
    }
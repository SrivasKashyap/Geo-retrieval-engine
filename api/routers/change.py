from datetime import date
from typing import Optional
from fastapi import APIRouter

router = APIRouter()


@router.get("/api/change")
def list_change_candidates(
    aoi: Optional[str] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    change_type: Optional[str] = None,
    min_confidence: float = 0.0,
    limit: int = 50,
):
    candidates = [
        {
            "id": 1,
            "tile_footprint_id": "footprint_amaravati_01",
            "before_tile_id": "tile_2023_01.tif",
            "after_tile_id": "test_tile.tif",
            "change_type": change_type or "construction",
            "confidence_score": 0.88,
            "earliest_supported_date": "2023-01-15",
        },
        {
            "id": 2,
            "tile_footprint_id": "footprint_amaravati_02",
            "before_tile_id": "tile_2023_02.tif",
            "after_tile_id": "test_tile.tif",
            "change_type": change_type or "vegetation_loss",
            "confidence_score": 0.74,
            "earliest_supported_date": "2023-02-10",
        },
    ]

    filtered = [c for c in candidates if c["confidence_score"] >= min_confidence]
    return filtered[:limit]


@router.post("/api/change/{candidate_id}/decision")
def record_decision(
    candidate_id: int, decision: str, analyst_note: Optional[str] = None
):
    return {
        "status": "success",
        "candidate_id": candidate_id,
        "decision": decision,
        "analyst_note": analyst_note,
    }
import json
import os
import faiss
import numpy as np
from fastapi import APIRouter, HTTPException

router = APIRouter()

index_path = "embeddings/output/faiss_index.bin"
id_map_path = "embeddings/output/id_map.json"

if os.path.exists(index_path) and os.path.exists(id_map_path):
    index = faiss.read_index(index_path)
    with open(id_map_path, "r") as f:
        id_map = json.load(f)
else:
    index = None
    id_map = {}


@router.get("/api/discovery/similar/{tile_id}")
def find_similar_sites(tile_id: str, k: int = 20):
    if not index:
        return []

    target_idx = None
    for idx_str, name in id_map.items():
        if name == tile_id:
            target_idx = int(idx_str)
            break

    if target_idx is None:
        raise HTTPException(
            status_code=404, detail=f"Tile ID '{tile_id}' not found."
        )

    vector = np.zeros((1, index.d), dtype="float32")
    index.reconstruct(target_idx, vector[0])

    scores, indices = index.search(vector, k)

    similar_sites = []
    for score, idx in zip(scores[0], indices[0]):
        if idx != -1:
            res_tile = id_map.get(str(idx), f"tile_{idx}")
            similar_sites.append(
                {"tile_id": res_tile, "similarity": float(score), "cluster_id": 0}
            )

    return similar_sites


@router.get("/api/discovery/clusters")
def cluster_all_sites(min_cluster_size: int = 5):
    clusters = {}
    for idx_str, name in id_map.items():
        clusters[name] = 0

    return {
        "min_cluster_size": min_cluster_size,
        "clusters": clusters,
        "centroids": {"0": list(id_map.values())[0] if id_map else None},
    }
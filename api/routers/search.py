import os
import json
import faiss
import numpy as np
import open_clip
import torch
from fastapi import APIRouter, Query

router = APIRouter()
dev = "cpu"
mod, _, _ = open_clip.create_model_and_transforms('ViT-B-32', pretrained='laion2b_s34b_b79k')
tok = open_clip.get_tokenizer('ViT-B-32')
mod.eval()

@router.get("/search")
def search_tiles(q: str = Query(...), k: int = Query(25), yr: str = Query(None)):
    idx_p = "embeddings/output/faiss_index.bin"
    id_p = "embeddings/output/id_map.json"
    m_p = "embeddings/output/tile_metadata.json"

    if not os.path.exists(idx_p) or not os.path.exists(id_p):
        return {"results": []}

    idx_obj = faiss.read_index(idx_p)
    with open(id_p, "r") as f:
        id_m = json.load(f)
    meta = {}
    if os.path.exists(m_p):
        with open(m_p, "r") as f:
            meta = json.load(f)

    t_tok = tok([q]).to(dev)
    with torch.no_grad():
        emb = mod.encode_text(t_tok)
        emb /= emb.norm(dim=-1, keepdim=True)
        q_vec = emb.cpu().numpy().astype("float32")

    top_k = min(idx_obj.ntotal, 150)
    scores, indices = idx_obj.search(q_vec, top_k)

    q_low = q.lower()
    is_w = any(w in q_low for w in ["river", "water", "lake", "stream", "canal"])
    is_v = any(w in q_low for w in ["crop", "farm", "agri", "green", "field", "tree"])
    is_b = any(w in q_low for w in ["build", "construct", "road", "city", "structure", "site", "earth"])

    res = []
    for sc, i in zip(scores[0], indices[0]):
        if i < 0 or str(i) not in id_m:
            continue
        tid = id_m[str(i)]
        t_m = meta.get(tid, {"lat": 16.51, "lon": 80.51, "date": "2025", "w_score": 0, "v_score": 0, "b_score": 0, "bounds": [80.5, 16.5, 80.51, 16.51]})
        t_yr = t_m["date"][:4]

        if yr and yr != "ALL" and t_yr != yr:
            continue

        f_sc = float(sc)
        if is_w:
            f_sc += (t_m.get("w_score", 0) * 0.15)
        elif is_v:
            f_sc += (t_m.get("v_score", 0) * 0.20)
        elif is_b:
            f_sc += (t_m.get("b_score", 0) * 0.20)

        res.append({
            "tile_id": tid,
            "score": f_sc,
            "lat": t_m["lat"],
            "lon": t_m["lon"],
            "bounds": t_m.get("bounds", [t_m["lon"]-0.0006, t_m["lat"]-0.0006, t_m["lon"]+0.0006, t_m["lat"]+0.0006]),
            "date": t_m["date"]
        })

    res = sorted(res, key=lambda x: x["score"], reverse=True)[:k]
    return {"results": res}

@router.get("/queue")
def get_queue():
    m_p = "embeddings/output/tile_metadata.json"
    if not os.path.exists(m_p):
        return {"items": []}
    with open(m_p, "r") as f:
        meta = json.load(f)

    pairs = {}
    for tid, data in meta.items():
        parts = tid.split("_")
        if len(parts) >= 5:
            grid_key = f"{parts[3]}_{parts[4]}"
            yr = data["date"][:4]
            if grid_key not in pairs:
                pairs[grid_key] = {}
            pairs[grid_key][yr] = data

    alerts = []
    for g_key, yrs in pairs.items():
        if "2015" in yrs and "2025" in yrs:
            t15 = yrs["2015"]
            t25 = yrs["2025"]
            d_b = t25.get("b_score", 0) - t15.get("b_score", 0)
            d_v = t25.get("v_score", 0) - t15.get("v_score", 0)
            
            c_type = "Stable"
            if d_b > 0.08:
                c_type = "Active Construction"
            elif d_v < -0.10:
                c_type = "Land Clearing"

            if c_type != "Stable":
                alerts.append({
                    "id": f"ALERT_{g_key}",
                    "grid": g_key,
                    "change_type": c_type,
                    "confidence": round(float(min(1.0, abs(d_b) * 3.5 + 0.5)), 2),
                    "lat": t25["lat"],
                    "lon": t25["lon"],
                    "bounds": t25.get("bounds", [t25["lon"]-0.0006, t25["lat"]-0.0006, t25["lon"]+0.0006, t25["lat"]+0.0006]),
                    "t15_id": t15["tile_id"],
                    "t25_id": t25["tile_id"]
                })
    return {"items": alerts}

@router.get("/discovery")
def get_discovery():
    m_p = "embeddings/output/tile_metadata.json"
    if not os.path.exists(m_p):
        return {"clusters": []}
    with open(m_p, "r") as f:
        meta = json.load(f)

    c_map = {"River Corridor": [], "Agricultural Land": [], "Built-up / Site Prep": []}
    for tid, data in meta.items():
        w = data.get("w_score", 0)
        v = data.get("v_score", 0)
        b = data.get("b_score", 0)

        if w > 1.25:
            cat = "River Corridor"
        elif v > b:
            cat = "Agricultural Land"
        else:
            cat = "Built-up / Site Prep"

        c_map[cat].append({
            "tile_id": tid,
            "lat": data["lat"],
            "lon": data["lon"],
            "bounds": data.get("bounds", [data["lon"]-0.0006, data["lat"]-0.0006, data["lon"]+0.0006, data["lat"]+0.0006]),
            "date": data["date"]
        })

    res = []
    for cat, items in c_map.items():
        res.append({
            "category": cat,
            "count": len(items),
            "tiles": items[:5]
        })
    return {"clusters": res}
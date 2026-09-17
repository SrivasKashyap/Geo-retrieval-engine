# Architecture

## System diagram

```
                         ┌──────────────────────────┐
                         │   External sources         │
                         │  (Copernicus CDSE, USGS M2M,│
                         │   NRSC Bhuvan/Bhoonidhi)    │
                         └──────────┬───────────────┘
                                    │ staging/*.py (scripted, no manual clicks)
                                    v
                         data/raw/ (gitignored)
                                    │ preprocessing/*.py (local CPU)
                                    │  reproject_tile -> cloud_mask -> compute_indices -> quality_score
                                    v
                         data/processed/tiles/ (gitignored, 256x256px GeoTIFFs)
                                    │
                ┌───────────────────┼───────────────────────┐
                │                   │                       │
                v                   v                       v
   embeddings/                change_detection/       confidence/
   colab_generate_            coregister_arosics.py    seasonal_baseline.py
   embeddings.ipynb  ────┐    classical_change.py  ──> confidence_score.py
   (Colab GPU)            │    (optional) colab_deep_       ^
        │ download          │    change_bit.ipynb (Colab GPU)│
        v                    │    change_type_rules.py        │
   embeddings/output/         │    earliest_observation.py ────┘
   embeddings.npy,             │
   tile_ids.json                v
        │                  change_candidates
        v (local, CPU)          │
   build_faiss_index.py          │
   incremental_add.py             │
        │                          │
        v                          v
   faiss_index.bin ────────> api/ (FastAPI, local)
   text_query_encode.py            │  routers: search, change, discovery, provenance
        (local, tiny)              │  db: schema.sql (Postgres+PostGIS, or SQLite fallback)
                                    v
                         frontend/ (React + MapLibre GL, local)
                          search bar | review queue | discovery panel | provenance drawer
```

## Component list

| Component | Folder | Runs on | Purpose |
|---|---|---|---|
| Data acquisition | `staging/` | Local CPU (network) | Scripted pulls from CDSE/M2M/Bhuvan into `data/raw/` |
| Preprocessing | `preprocessing/` | Local CPU | Reproject, tile, cloud-mask, index, quality-score |
| Embedding generation | `embeddings/colab_*.ipynb` | Colab GPU (T4) | RemoteCLIP image-tower embeddings over all AOI tiles |
| Vector index | `embeddings/build_faiss_index.py`, `incremental_add.py` | Local CPU | FAISS HNSW index build/search/incremental-add |
| Text query encoding | `embeddings/text_query_encode.py` | Local CPU | RemoteCLIP text-tower for one query string |
| Co-registration | `change_detection/coregister_arosics.py` | Local CPU | Sub-pixel alignment before diffing |
| Classical change detection | `change_detection/classical_change.py` | Local CPU | NDVI/NDWI/NDBI delta + CVA |
| Deep change detection (optional) | `change_detection/colab_deep_change_bit.ipynb` | Colab GPU | BIT/ChangeFormer secondary signal |
| Change typing | `change_detection/change_type_rules.py` | Local CPU | Rule layer -> construction/clearance/water/road labels |
| Earliest observation | `change_detection/earliest_observation.py` | Local CPU | Earliest usable-imagery-supported change date |
| False-alarm suppression | `confidence/` | Local CPU | Seasonal envelope + combined confidence score |
| Backend API | `api/` | Local CPU | FastAPI: search, change, discovery, provenance |
| Database | `api/db/` | Local | Postgres+PostGIS, or SQLite/GeoPackage fallback |
| Frontend | `frontend/` | Local (browser) | React + MapLibre GL analyst workbench |

## Why this split

The COMPUTE POLICY (dev laptop: CPU-only, 16GB RAM, no GPU) forces a hard
line between the two GPU-dependent steps (embedding generation, optional
deep change detection) -- both isolated into Colab notebooks producing
small, downloadable artifacts -- and everything else, which is classical
band math, vector search over a *pre-built* index, or plain web/API code,
all of which run comfortably on a 2014-era laptop. This also directly
satisfies SIH constraint 2.2.6/2.2.7: after staging, the demo runs fully
offline, since local components need no network and the only "cloud" step
happened earlier, out of band.

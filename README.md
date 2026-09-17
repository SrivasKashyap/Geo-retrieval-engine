# satsearch-amaravati

Prototype for SIH problem statement **26227** (MoD / Indian Army DGIS):
*Semantic Retrieval and Multi-Temporal Change Analysis of Satellite Imagery.*

Scoped to **one AOI only**: Amaravati, Andhra Pradesh (capital-region
government complex + optional wider masterplan area). See
`data/aoi/amaravati_core.geojson` (and `amaravati_wide.geojson` if used) --
these GeoJSON files are the single source of truth for AOI geometry; no
script hardcodes coordinates separately (`data/aoi/aoi_utils.py` is the
shared loader every script imports).

## Quickstart summary

This system has a **cloud staging phase** (GPU-dependent steps, run once on
free Colab/Kaggle) and a **local phase** (everything else, runs on a
CPU-only laptop, works fully offline once staged). See `ARCHITECTURE.md`
for the system diagram.

```
[Copernicus/USGS/Bhuvan] --staging/*.py--> data/raw/
        |
        v (local, CPU)
preprocessing/*.py --> data/processed/tiles/
        |
        +--> (upload to Colab) --> embeddings/colab_generate_embeddings.ipynb --> embeddings/output/*.npy
        |                                  | (download back)
        |                                  v (local, CPU)
        |                          embeddings/build_faiss_index.py --> faiss_index.bin
        |
        +--> change_detection/*.py (local, CPU) --> confidence/*.py --> change_candidates
                        |
                        v
                 api/ (FastAPI, local) <---> frontend/ (React+MapLibre, local)
```

## (a) One-time cloud staging

1. Confirm the AOI and target acquisition dates (see
   `staging/fetch_sentinel2.py::TARGET_DATES` -- these are search *targets*;
   the script finds the nearest real, lowest-cloud scene to each).
2. Run `python staging/fetch_sentinel2.py`, `fetch_sentinel1.py` (optional),
   `fetch_landsat.py`, `fetch_bhuvan.py` to pull imagery into `data/raw/`
   (gitignored). Every scene pulled is logged to
   `staging/download_manifest.md`.
3. Run `preprocessing/reproject_tile.py`, `cloud_mask.py`,
   `compute_indices.py`, `quality_score.py` locally over the downloaded
   scenes to produce `data/processed/tiles/` (gitignored).
4. Zip `data/processed/tiles/`, upload to **Google Colab**, open
   `embeddings/colab_generate_embeddings.ipynb`, run all cells (needs a
   free T4 GPU runtime). Download the resulting `embeddings.npy` +
   `tile_ids.json` and drop them into `embeddings/output/`.
5. (Optional/stretch) Same pattern for
   `change_detection/colab_deep_change_bit.ipynb` if built --> drop
   `deep_change_scores.npy` + `pair_ids.json` into `change_detection/output/`.
6. Run `python embeddings/build_faiss_index.py` locally (CPU, fast) to turn
   the downloaded embeddings into a searchable FAISS index.

**Files that MUST be dropped in locally after cloud steps, before the local
app works:**
- `embeddings/output/embeddings.npy`, `embeddings/output/tile_ids.json`
  (from step 4) → consumed by `embeddings/build_faiss_index.py`
- `embeddings/output/faiss_index.bin`, `embeddings/output/id_map.json`
  (produced by step 6, locally -- not from Colab) → consumed by
  `api/routers/search.py`, `api/routers/discovery.py`
- (optional) `change_detection/output/deep_change_scores.npy`,
  `pair_ids.json` (from step 5) → consumed by `confidence/confidence_score.py`

## (b) Local setup (CPU-only Windows laptop)

1. **Python + GDAL/rasterio.** On Windows, install GDAL/rasterio via
   **conda-forge**, not pip (avoids building GDAL from source):
   ```
   conda create -n satsearch python=3.11
   conda activate satsearch
   conda install -c conda-forge gdal rasterio
   ```
2. Install the rest per-folder (only install what your assigned module
   needs -- see each folder's `requirements.txt` and `OWNER.md`):
   ```
   pip install -r requirements.txt
   pip install -r staging/requirements.txt
   pip install -r preprocessing/requirements.txt
   pip install -r embeddings/requirements.txt
   pip install -r change_detection/requirements.txt
   pip install -r confidence/requirements.txt
   pip install -r api/requirements.txt
   ```
3. **Database.** Prefer Postgres+PostGIS if Docker is available:
   ```
   docker run -e POSTGRES_PASSWORD=satsearch -e POSTGRES_USER=satsearch \
     -e POSTGRES_DB=satsearch -p 5432:5432 -d postgis/postgis:16-3.4
   ```
   If Docker is too heavy on the dev machine, use the **SQLite fallback**
   (default in `.env.example` -- `DATABASE_URL=sqlite:///./satsearch.db`,
   see the fallback note at the bottom of `api/db/schema.sql`).
4. Copy `.env.example` to `.env` and fill in credentials.
5. Run the backend: `uvicorn api.main:app --reload --port 8000`
6. Run the frontend:
   ```
   cd frontend
   npm install
   npm run dev
   ```
   Open the printed local URL (Vite dev server proxies `/api` to `:8000`,
   see `frontend/vite.config.js`).

## (c) Offline rehearsal

See `docs/offline_rehearsal_checklist.md` for the full steps. Summary: once
all staging (a) is done and artifacts are dropped in locally, disconnect
network entirely and verify search, change review, discovery, and
provenance all still work end-to-end against the local DB + FAISS index +
local tile files -- this satisfies SIH constraint 2.2.6/2.2.7 ("complete
on-premises operation without cloud services... network access disabled
after all approved models... have been staged locally").

## Team / module ownership

One top-level folder per person. See `CONTRIBUTING.md` for the full
handoff map, and each folder's `OWNER.md` for what that module owns and
produces.

## Compute policy (why some things are notebooks, not scripts)

The dev machine is a CPU-only laptop (16GB RAM, no GPU). Anything that is
embedding generation, deep-model inference over the full tile set, or
training/fine-tuning is a Colab/Kaggle notebook (`colab_*.ipynb`), never a
script assumed to run locally. Every such component also has a clearly
labeled CPU fallback for smoke-testing a handful of tiles only (e.g.
`embeddings/cpu_smoke_test.py`) -- never the full run. See each folder's
module docstring for specifics.

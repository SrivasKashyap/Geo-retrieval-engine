# Contributing / Team Ownership

Six people, one top-level folder each. Each folder has an `OWNER.md`
naming the **module**, not a person -- so ownership can be reassigned by
editing one file, without touching code or this document.

| Folder | Module | Produces | Consumed by |
|---|---|---|---|
| `staging/` | Data Acquisition | `data/raw/` (scenes), `staging/download_manifest.md` | `preprocessing/` |
| `preprocessing/` | Preprocessing Pipeline | `data/processed/tiles/` (256x256px GeoTIFFs, masked, indexed) | `embeddings/`, `change_detection/`, `confidence/` |
| `embeddings/` | Retrieval (Embeddings + FAISS) | `embeddings/output/{embeddings.npy, tile_ids.json, faiss_index.bin, id_map.json}` | `api/routers/search.py`, `api/routers/discovery.py` |
| `change_detection/` | Change Analysis | change candidates (rule-classified, before/after pairs) | `confidence/`, `api/routers/change.py` |
| `confidence/` | False-Alarm Suppression | confidence scores attached to change candidates | `api/routers/change.py` (review queue ranking) |
| `api/` | Backend (FastAPI + DB) | REST endpoints over everyone else's artifacts | `frontend/` |
| `frontend/` | Analyst Workbench UI | the demo UI | end user / evaluator |

## Handoff points -- what "done" means for your folder

- **staging -> preprocessing:** scenes land in `data/raw/<sensor>/`, an
  entry exists in `staging/download_manifest.md` with the real scene ID.
- **preprocessing -> embeddings / change_detection / confidence:** tiles
  land in `data/processed/tiles/`, each a 256x256px GeoTIFF with
  geotransform preserved, cloud-masked, with a companion quality JSON
  (or DB row once `api/` is wired) from `quality_score.py`.
- **embeddings -> api:** `embeddings/output/faiss_index.bin` and
  `id_map.json` exist and are up to date (rebuilt or incrementally
  updated) whenever new tiles are added.
- **change_detection -> confidence -> api:** each change candidate has its
  classical (and optionally deep) signal computed, is run through
  `confidence_score.py`, and the result is written to the
  `change_candidates` table (`api/db/schema.sql`).
- **api -> frontend:** every endpoint in `api/routers/` matches the
  response shapes the frontend components already expect (see
  `frontend/src/components/*.jsx`) -- if you change a response shape,
  update the corresponding component in the same PR.

## General

- No hardcoded AOI coordinates anywhere -- always import from
  `data/aoi/aoi_utils.py`.
- Anything that's embedding generation or deep-model inference over the
  full tile set is a `colab_*.ipynb` notebook, never a local script (see
  `README.md`'s Compute Policy section).
- Update `PROVENANCE.md` in the same PR that adds a new model/dataset.
- Every processing step a tile goes through should ideally write a row to
  `processing_lineage` (`api/db/schema.sql`) so `api/routers/provenance.py`
  can trace it -- this is what SIH 2.2.5 evaluates.

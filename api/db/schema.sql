-- api/db/schema.sql
-- OWNER: backend
--
-- Works as-is on PostgreSQL + PostGIS. For the SQLite/GeoPackage fallback
-- (if Docker/Postgres is too heavy on the dev laptop), see the note at the
-- bottom -- geometry columns become WKT TEXT and spatial queries move into
-- Python (shapely) instead of PostGIS functions.

CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE scenes (
    scene_id            TEXT PRIMARY KEY,       -- e.g. S2A_MSIL2A_20180312T...
    sensor               TEXT NOT NULL,           -- 'sentinel-2' | 'sentinel-1' | 'landsat-8' | 'landsat-9'
    acquisition_time     TIMESTAMPTZ NOT NULL,
    cloud_cover_pct       REAL,
    footprint             GEOMETRY(Polygon, 4326) NOT NULL,
    source_manifest_ref   TEXT,                     -- pointer to the download_manifest.md entry
    downloaded_at          TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE tiles (
    tile_id               TEXT PRIMARY KEY,        -- e.g. S2A_..._r00512_c01024
    scene_id                TEXT NOT NULL REFERENCES scenes(scene_id),
    footprint                GEOMETRY(Polygon, 4326) NOT NULL,
    tile_size_px              INTEGER NOT NULL DEFAULT 256,
    crs                       TEXT NOT NULL,           -- e.g. EPSG:32644
    valid_pct                 REAL,                     -- from preprocessing/quality_score.py
    cloud_pct                 REAL,
    shadow_pct                 REAL,
    snow_pct                    REAL,
    usable                       BOOLEAN DEFAULT true,
    local_path                    TEXT NOT NULL,           -- path under data/processed/tiles
    created_at                     TIMESTAMPTZ DEFAULT now()
);
CREATE INDEX idx_tiles_footprint ON tiles USING GIST (footprint);
CREATE INDEX idx_tiles_scene ON tiles (scene_id);

CREATE TABLE embeddings_ref (
    tile_id           TEXT PRIMARY KEY REFERENCES tiles(tile_id),
    faiss_int_id        BIGINT NOT NULL UNIQUE,   -- row id inside embeddings/output/faiss_index.bin
    model_name             TEXT NOT NULL DEFAULT 'RemoteCLIP-ViT-B-32',
    embedding_dim            INTEGER NOT NULL DEFAULT 512,
    generated_at               TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE processing_lineage (
    id                  SERIAL PRIMARY KEY,
    tile_id               TEXT NOT NULL REFERENCES tiles(tile_id),
    step_name               TEXT NOT NULL,          -- e.g. 'reproject', 'cloud_mask', 'coregister', 'embed'
    step_script                TEXT NOT NULL,          -- e.g. 'preprocessing/reproject_tile.py'
    params_json                  JSONB,
    ran_at                          TIMESTAMPTZ DEFAULT now()
);
CREATE INDEX idx_lineage_tile ON processing_lineage (tile_id);

CREATE TABLE models_used (
    model_name           TEXT PRIMARY KEY,          -- e.g. 'RemoteCLIP-ViT-B-32', 's2cloudless', 'AROSICS'
    version                 TEXT,
    license                    TEXT NOT NULL,
    source_url                    TEXT NOT NULL,
    notes                            TEXT
);

CREATE TABLE change_candidates (
    id                    SERIAL PRIMARY KEY,
    tile_footprint_id       TEXT NOT NULL,            -- groups tiles across dates at the same footprint
    before_tile_id             TEXT NOT NULL REFERENCES tiles(tile_id),
    after_tile_id                 TEXT NOT NULL REFERENCES tiles(tile_id),
    change_type                      TEXT NOT NULL,       -- construction|clearance|water_extent_variation|road_development|unclassified
    rule_fired                          TEXT,
    confidence_score                       REAL NOT NULL,      -- from confidence/confidence_score.py
    earliest_supported_date                   DATE,               -- from change_detection/earliest_observation.py
    d_ndvi_mean REAL, d_ndwi_mean REAL, d_ndbi_mean REAL, cva_magnitude_mean REAL,
    region_geom                                     GEOMETRY(Polygon, 4326),
    created_at                                         TIMESTAMPTZ DEFAULT now()
);
CREATE INDEX idx_change_footprint ON change_candidates (tile_footprint_id);
CREATE INDEX idx_change_confidence ON change_candidates (confidence_score DESC);

CREATE TABLE analyst_decisions (
    id                SERIAL PRIMARY KEY,
    change_candidate_id  INTEGER NOT NULL REFERENCES change_candidates(id),
    decision                TEXT NOT NULL CHECK (decision IN ('confirmed', 'rejected', 'needs_review')),
    analyst_note               TEXT,
    decided_at                    TIMESTAMPTZ DEFAULT now()
);
CREATE INDEX idx_decisions_candidate ON analyst_decisions (change_candidate_id);

-- ---------------------------------------------------------------------
-- SQLite / GeoPackage fallback (if Docker/Postgres is too heavy locally):
-- Same table shapes, but:
--   * GEOMETRY(Polygon,4326) columns -> TEXT storing WKT (or GeoPackage's
--     native geometry blob if using GeoPackage via `ogr2ogr`/`fiona`)
--   * SERIAL -> INTEGER PRIMARY KEY AUTOINCREMENT
--   * JSONB -> TEXT (store JSON as a string, parse in Python)
--   * No GIST spatial index; spatial filtering (AOI intersects) happens in
--     Python with shapely after a coarse bbox pre-filter on lat/lon columns
--   See api/db/models.py for the SQLAlchemy models that abstract over both.

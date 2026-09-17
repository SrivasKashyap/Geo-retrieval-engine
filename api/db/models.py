"""
api/db/models.py
OWNER: backend

SQLAlchemy ORM models mirroring schema.sql, written to work against either
PostgreSQL+PostGIS (DATABASE_URL=postgresql://...) or the SQLite fallback
(DATABASE_URL=sqlite:///./satsearch.db) -- see .env.example.

Geometry columns use GeoAlchemy2 when on Postgres; on SQLite, geometry is
stored as WKT TEXT and spatial filtering happens in Python (shapely) rather
than in SQL. get_engine() below picks the right column types based on the
configured DATABASE_URL so route code (api/routers/*.py) doesn't need to
branch on backend.
"""
import os

from sqlalchemy import (Column, String, Float, Integer, Boolean, DateTime,
                          ForeignKey, Text, create_engine)
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.sql import func

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./satsearch.db")
IS_POSTGRES = DATABASE_URL.startswith("postgresql")

Base = declarative_base()

if IS_POSTGRES:
    from geoalchemy2 import Geometry
    GeomColumn = lambda: Column(Geometry("POLYGON", srid=4326))  # noqa: E731
else:
    GeomColumn = lambda: Column(Text)  # WKT string; parse with shapely.wkt.loads  # noqa: E731


class Scene(Base):
    __tablename__ = "scenes"
    scene_id = Column(String, primary_key=True)
    sensor = Column(String, nullable=False)
    acquisition_time = Column(DateTime, nullable=False)
    cloud_cover_pct = Column(Float)
    footprint = GeomColumn()
    source_manifest_ref = Column(Text)
    downloaded_at = Column(DateTime, server_default=func.now())


class Tile(Base):
    __tablename__ = "tiles"
    tile_id = Column(String, primary_key=True)
    scene_id = Column(String, ForeignKey("scenes.scene_id"), nullable=False)
    footprint = GeomColumn()
    tile_size_px = Column(Integer, default=256)
    crs = Column(String, nullable=False)
    valid_pct = Column(Float)
    cloud_pct = Column(Float)
    shadow_pct = Column(Float)
    snow_pct = Column(Float)
    usable = Column(Boolean, default=True)
    local_path = Column(Text, nullable=False)
    created_at = Column(DateTime, server_default=func.now())


class EmbeddingRef(Base):
    __tablename__ = "embeddings_ref"
    tile_id = Column(String, ForeignKey("tiles.tile_id"), primary_key=True)
    faiss_int_id = Column(Integer, unique=True, nullable=False)
    model_name = Column(String, default="RemoteCLIP-ViT-B-32")
    embedding_dim = Column(Integer, default=512)
    generated_at = Column(DateTime, server_default=func.now())


class ProcessingLineage(Base):
    __tablename__ = "processing_lineage"
    id = Column(Integer, primary_key=True)
    tile_id = Column(String, ForeignKey("tiles.tile_id"), nullable=False)
    step_name = Column(String, nullable=False)
    step_script = Column(String, nullable=False)
    params_json = Column(Text)  # JSON-encoded string on both backends for simplicity
    ran_at = Column(DateTime, server_default=func.now())


class ModelUsed(Base):
    __tablename__ = "models_used"
    model_name = Column(String, primary_key=True)
    version = Column(String)
    license = Column(String, nullable=False)
    source_url = Column(String, nullable=False)
    notes = Column(Text)


class ChangeCandidate(Base):
    __tablename__ = "change_candidates"
    id = Column(Integer, primary_key=True)
    tile_footprint_id = Column(String, nullable=False)
    before_tile_id = Column(String, ForeignKey("tiles.tile_id"), nullable=False)
    after_tile_id = Column(String, ForeignKey("tiles.tile_id"), nullable=False)
    change_type = Column(String, nullable=False)
    rule_fired = Column(String)
    confidence_score = Column(Float, nullable=False)
    earliest_supported_date = Column(DateTime)
    d_ndvi_mean = Column(Float)
    d_ndwi_mean = Column(Float)
    d_ndbi_mean = Column(Float)
    cva_magnitude_mean = Column(Float)
    region_geom = GeomColumn()
    created_at = Column(DateTime, server_default=func.now())


class AnalystDecision(Base):
    __tablename__ = "analyst_decisions"
    id = Column(Integer, primary_key=True)
    change_candidate_id = Column(Integer, ForeignKey("change_candidates.id"), nullable=False)
    decision = Column(String, nullable=False)  # 'confirmed' | 'rejected' | 'needs_review'
    analyst_note = Column(Text)
    decided_at = Column(DateTime, server_default=func.now())


def get_engine():
    return create_engine(DATABASE_URL, echo=False)


def get_session_factory():
    engine = get_engine()
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)

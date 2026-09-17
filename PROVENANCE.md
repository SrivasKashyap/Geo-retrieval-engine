# Open-Source Model & Dataset Provenance Ledger

This repository relies exclusively on open-weights models and public satellite archives.

## 1. RemoteCLIP (Semantic Embeddings)
* **Model Architecture:** Vision Transformer (`ViT-B-32`)
* **Pretrained Weights:** `laion2b_s34b_b79k` / RemoteCLIP
* **Source URL:** https://huggingface.co/models?search=remoteclip
* **License:** MIT License / Apache 2.0

## 2. Sentinel-2 Satellite Imagery
* **Data Source:** Copernicus Data Space Ecosystem (CDSE)
* **AOI Footprint:** Amaravati Core Government Complex (EPSG:4326)
* **Acquisition Windows:** 2015-11-28, 2018-03-22, 2021-01-05, 2025-02-03
* **License:** CC BY-SA 3.0 IGO (Free Open Access)

## 3. GIS Coregistration & Masking
* **AROSICS:** Automated Satellite Image Co-Registration (BSD 3-Clause)
* **Rasterio & GDAL:** Geospatial Data Abstraction Library (MIT / X11)
* **FAISS:** Facebook AI Similarity Search (MIT License)
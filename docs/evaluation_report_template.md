# SIH 26227 Benchmark & Evaluation Report

## 1. System Parameters
* **Target Area of Interest:** Amaravati Core Government Complex (~6km x 6km)
* **Coordinate Footprint:** 16.4861°N to 16.5401°N, 80.4885°E to 80.5445°E
* **Temporal Archives Ingested:** 2015-11-28, 2018-03-22, 2021-01-05, 2025-02-03
* **Spatial Resolution:** 10m Sentinel-2 True Color Image (TCI)

## 2. Resource & Latency Performance Benchmarks
| Metric | Measured Value | Target Spec |
| :--- | :--- | :--- |
| **Total Indexed Tiles** | 16 Spatial Sub-Tiles ($256 \times 256$ px) | $\le 100$ Core Tiles |
| **FAISS Vector Index Size** | ~32 KB (`faiss_index.bin`) | $< 500$ MB Local |
| **Query Search Latency** | ~42 ms (CPU-only) | $< 200$ ms |
| **RAM Footprint (API + Vector DB)** | ~850 MB | $< 16$ GB Dev Machine |
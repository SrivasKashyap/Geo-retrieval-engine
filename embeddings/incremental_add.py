"""
embeddings/incremental_add.py
OWNER: retrieval

Adds newly acquired tiles' embeddings to an existing FAISS index without a
full rebuild, via add_with_ids(). This is the "incremental ingestion"
capability required by SIH criterion 2.2.6. Assumes the new tiles' RemoteCLIP
embeddings were already generated (either via the CPU smoke-test fallback
for a handful of tiles, or a fresh small Colab run for a real new batch --
see colab_generate_embeddings.ipynb; that notebook works unmodified for
incremental batches too, just point it at only the new tiles).
"""
import argparse
import json
from pathlib import Path

import numpy as np


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--index", default="embeddings/output/faiss_index.bin")
    p.add_argument("--id-map", default="embeddings/output/id_map.json")
    p.add_argument("--new-embeddings", required=True,
                    help="Path to .npy of new tile embeddings, shape [N, dim]")
    p.add_argument("--new-tile-ids", required=True,
                    help="Path to JSON list of new tile IDs, same order/length as embeddings")
    args = p.parse_args()

    try:
        import faiss
    except ImportError:
        raise SystemExit("pip install faiss-cpu")

    index = faiss.read_index(args.index)
    id_map = json.loads(Path(args.id_map).read_text())

    new_embeddings = np.load(args.new_embeddings).astype("float32")
    new_tile_ids = json.loads(Path(args.new_tile_ids).read_text())
    assert len(new_tile_ids) == new_embeddings.shape[0]

    existing_int_ids = [int(k) for k in id_map.keys()]
    next_id = max(existing_int_ids, default=-1) + 1
    new_int_ids = np.arange(next_id, next_id + len(new_tile_ids), dtype="int64")

    index.add_with_ids(new_embeddings, new_int_ids)
    for int_id, tile_id in zip(new_int_ids, new_tile_ids):
        id_map[str(int_id)] = tile_id

    faiss.write_index(index, args.index)
    Path(args.id_map).write_text(json.dumps(id_map, indent=2))

    print(f"Added {len(new_tile_ids)} vectors. Index now has {index.ntotal} total.")


if __name__ == "__main__":
    main()

import os
import glob
import json
import numpy as np
import faiss

def build():
    in_d = "embeddings/output/smoke_test"
    out_d = "embeddings/output"
    os.makedirs(out_d, exist_ok=True)

    fl = glob.glob(os.path.join(in_d, "*.npy"))
    if not fl:
        return

    vecs = []
    id_m = {}
    for idx, fp in enumerate(fl):
        v = np.load(fp)
        vecs.append(v)
        fn = os.path.basename(fp).replace(".npy", "")
        id_m[str(idx)] = fn

    arr = np.vstack(vecs).astype("float32")
    faiss.normalize_L2(arr)
    dim = arr.shape[1]
    idx_obj = faiss.IndexFlatIP(dim)
    idx_obj.add(arr)

    faiss.write_index(idx_obj, os.path.join(out_d, "faiss_index.bin"))
    with open(os.path.join(out_d, "id_map.json"), "w") as f:
        json.dump(id_m, f, indent=2)

if __name__ == "__main__":
    build()
import os
import glob
import json
import torch
import open_clip
import numpy as np
import rasterio
from PIL import Image

def run():
    dev = "cpu"
    mod, _, prep = open_clip.create_model_and_transforms('ViT-B-32', pretrained='laion2b_s34b_b79k')
    mod.eval().to(dev)

    td = "data/processed/tiles"
    od = "embeddings/output/smoke_test"
    os.makedirs(od, exist_ok=True)

    fl = glob.glob(os.path.join(td, "AMR_*.tif"))
    if not fl:
        return

    meta = {}
    for fp in fl:
        fn = os.path.basename(fp)
        tid = fn.replace(".tif", "")
        with rasterio.open(fp) as r:
            b = r.bounds
            clat = float((b.bottom + b.top) / 2.0)
            clon = float((b.left + b.right) / 2.0)
            
            raw = r.read([1, 2, 3]) if r.count >= 3 else np.stack([r.read(1)]*3)
            red = raw[0].astype(float)
            grn = raw[1].astype(float)
            blu = raw[2].astype(float)

            w_idx = float(np.mean((blu + grn) / (2.0 * red + 1e-5)))
            v_idx = float(np.mean((grn - red) / (grn + red + 1e-5)))
            b_idx = float(np.mean((red - grn) / (red + grn + 1e-5)))

            arr = np.transpose(raw, (1, 2, 0))
            img = Image.fromarray(arr.astype('uint8'))

        t = prep(img).unsqueeze(0).to(dev)
        with torch.no_grad():
            v = mod.encode_image(t)
            v /= v.norm(dim=-1, keepdim=True)
            vec = v.cpu().numpy().flatten()

        np.save(os.path.join(od, f"{tid}.npy"), vec)
        meta[tid] = {
            "tile_id": tid,
            "lat": clat,
            "lon": clon,
            "bounds": [float(b.left), float(b.bottom), float(b.right), float(b.top)],
            "date": tid.split('_')[1] if len(tid.split('_')) > 1 else "2025",
            "w_score": w_idx,
            "v_score": v_idx,
            "b_score": b_idx
        }

    with open("embeddings/output/tile_metadata.json", "w") as f:
        json.dump(meta, f, indent=2)

if __name__ == "__main__":
    run()
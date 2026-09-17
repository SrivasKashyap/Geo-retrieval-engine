import os
import glob
import zipfile
import argparse
import json
import numpy as np
import rasterio
from rasterio.mask import mask
from rasterio.warp import calculate_default_transform, reproject, Resampling
from shapely.geometry import shape

def f_img(p):
    if p.endswith('.zip'):
        d = p.replace('.zip', '')
        if not os.path.exists(d):
            with zipfile.ZipFile(p, 'r') as z:
                z.extractall(os.path.dirname(p))
        p = d
    if os.path.isdir(p):
        fl = glob.glob(os.path.join(p, "**", "*_TCI*.jp2"), recursive=True)
        if not fl:
            fl = glob.glob(os.path.join(p, "**", "*.jp2"), recursive=True)
        if fl:
            return fl[0]
        raise FileNotFoundError(f"No band in {p}")
    return p

def tile(src_p, aoi_p="data/aoi/amaravati_core.geojson", out_d="data/processed/tiles", t_sz=128):
    os.makedirs(out_d, exist_ok=True)
    real_p = f_img(src_p)
    with open(aoi_p, 'r') as f:
        g_data = json.load(f)
    geoms = [shape(x['geometry']) for x in g_data['features']]
    dt = os.path.basename(src_p).split('_')[2][:8] if '_' in os.path.basename(src_p) else "scene"

    with rasterio.open(real_p) as r_src:
        tr, w, h = calculate_default_transform(r_src.crs, 'EPSG:4326', r_src.width, r_src.height, *r_src.bounds)
        kw = r_src.meta.copy()
        kw.update({'crs': 'EPSG:4326', 'transform': tr, 'width': w, 'height': h, 'dtype': 'uint8'})
        mem = np.zeros((r_src.count, h, w), dtype='uint8')
        for i in range(1, r_src.count + 1):
            reproject(source=rasterio.band(r_src, i), destination=mem[i-1], src_transform=r_src.transform, src_crs=r_src.crs, dst_transform=tr, dst_crs='EPSG:4326', resampling=Resampling.nearest)

    tmp_p = os.path.join(out_d, "_temp.tif")
    with rasterio.open(tmp_p, 'w', **kw) as dst:
        dst.write(mem)

    with rasterio.open(tmp_p) as r_tmp:
        out_img, out_tr = mask(r_tmp, geoms, crop=True)
        out_m = r_tmp.meta.copy()
        out_m.update({"height": out_img.shape[1], "width": out_img.shape[2], "transform": out_tr})

    if os.path.exists(tmp_p):
        os.remove(tmp_p)

    cnt = 0
    th, tw = out_img.shape[1], out_img.shape[2]
    r_pts = list(range(0, th - t_sz + 1, t_sz))
    if th % t_sz != 0 and th > t_sz:
        r_pts.append(th - t_sz)
    c_pts = list(range(0, tw - t_sz + 1, t_sz))
    if tw % t_sz != 0 and tw > t_sz:
        c_pts.append(tw - t_sz)

    for r in r_pts:
        for c in c_pts:
            t_data = out_img[:, r:r+t_sz, c:c+t_sz]
            if np.all(t_data == 0):
                continue
            t_tr = rasterio.windows.transform(rasterio.windows.Window(c, r, t_sz, t_sz), out_tr)
            t_meta = out_m.copy()
            t_meta.update({"height": t_sz, "width": t_sz, "transform": t_tr})
            fn = f"AMR_{dt}_tile_r{r}_c{c}.tif"
            with rasterio.open(os.path.join(out_d, fn), 'w', **t_meta) as dst:
                dst.write(t_data)
            cnt += 1
    print(f"Generated {cnt} tiles for {dt}")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("src")
    a = p.parse_args()
    tile(a.src)

if __name__ == "__main__":
    main()
import os
import sys
import time
import requests
from data.aoi.aoi_utils import g_aoi

TARGET_DATES = {
    "baseline_2015": ["2015-11-01", "2015-12-30"],
    "pre_dev_2018": ["2018-01-01", "2018-03-31"],
    "mid_dev_2021": ["2021-01-01", "2021-03-31"],
    "recent_2025": ["2025-01-01", "2025-02-28"]
}

def g_tk(u, p):
    url = "https://identity.dataspace.copernicus.eu/auth/realms/CDSE/protocol/openid-connect/token"
    d = {"client_id": "cdse-public", "grant_type": "password", "username": u, "password": p}
    r = requests.post(url, data=d, timeout=30)
    r.raise_for_status()
    return r.json()["access_token"]

def d_sc(sid, fn, tk, mr=5):
    u = f"https://zipper.dataspace.copernicus.eu/odata/v1/Products({sid})/$value"
    h = {"Authorization": f"Bearer {tk}"}
    od = "data/raw/sentinel2"
    os.makedirs(od, exist_ok=True)
    fp = os.path.join(od, f"{fn}.zip")

    for a in range(mr):
        try:
            with requests.get(u, headers=h, stream=True, timeout=(20, 120)) as r:
                r.raise_for_status()
                with open(fp, "wb") as f:
                    for c in r.iter_content(chunk_size=1024 * 1024):
                        if c:
                            f.write(c)
            return True
        except Exception:
            if os.path.exists(fp):
                os.remove(fp)
            if a == mr - 1:
                return False
            time.sleep(2 ** a)
    return False

def q_sc(b, d1, d2, tk):
    u = "https://catalogue.dataspace.copernicus.eu/odata/v1/Products"
    fl = f"Collection/Name eq 'SENTINEL-2' and Attributes/OData.CSC.StringAttribute/any(att:att/Name eq 'productType' and att/OData.CSC.StringAttribute/Value eq 'S2MSI1C') and ContentDate/Start ge {d1}T00:00:00.000Z and ContentDate/Start le {d2}T23:59:59.999Z and OData.CSC.Intersects(area=geography'SRID=4326;POLYGON(({b[0]} {b[1]},{b[2]} {b[1]},{b[2]} {b[3]},{b[0]} {b[3]},{b[0]} {b[1]}))')"
    p = {"$filter": fl, "$top": 1, "$orderby": "Attributes/OData.CSC.DoubleAttribute/any(att:att/Name eq 'cloudCover' and att/OData.CSC.DoubleAttribute/Value) asc"}
    h = {"Authorization": f"Bearer {tk}"}
    r = requests.get(u, params=p, headers=h, timeout=30)
    r.raise_for_status()
    return r.json().get("value", [])

if __name__ == "__main__":
    usr = os.getenv("CDSE_USER")
    pwd = os.getenv("CDSE_PASS")
    if not usr or not pwd:
        sys.exit(0)

    info = g_aoi()
    bbox = info["bbox"]
    tok = g_tk(usr, pwd)

    for k, w in TARGET_DATES.items():
        items = q_sc(bbox, w[0], w[1], tok)
        for s in items:
            d_sc(s["Id"], s["Name"], tok)

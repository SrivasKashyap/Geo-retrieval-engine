import os
import requests
from dotenv import load_dotenv

load_dotenv()

u = os.getenv("CDSE_USERNAME") or os.getenv("CDSE_USER")
p = os.getenv("CDSE_PASSWORD") or os.getenv("CDSE_PASS")

def get_token():
    if not u or not p:
        raise ValueError("CDSE credentials missing in .env")
    url = "https://identity.dataspace.copernicus.eu/auth/realms/CDSE/protocol/openid-connect/token"
    d = {
        "client_id": "cdse-public",
        "username": u,
        "password": p,
        "grant_type": "password"
    }
    r = requests.post(url, data=d)
    r.raise_for_status()
    return r.json()["access_token"]

def search_scenes(sd, ed):
    url = "https://catalogue.dataspace.copernicus.eu/odata/v1/Products"
    a = "OData.CSC.Intersects(area=geography'SRID=4326;POINT(80.5165 16.5131)')"
    f = f"Collection/Name eq 'SENTINEL-2' and ContentDate/Start ge {sd}T00:00:00.000Z and ContentDate/Start le {ed}T23:59:59.999Z and Attributes/OData.CSC.DoubleAttribute/any(att:att/Name eq 'cloudCover' and att/Value le 10.0) and {a}"
    prm = {"$filter": f, "$top": 1}
    r = requests.get(url, params=prm)
    r.raise_for_status()
    v = r.json().get("value", [])
    return v[0] if v else None

def download_scene(pid, nm, tok):
    url = f"https://zipper.dataspace.copernicus.eu/odata/v1/Products({pid})/$value"
    h = {"Authorization": f"Bearer {tok}"}
    o = "data/raw/sentinel2"
    os.makedirs(o, exist_ok=True)
    fp = os.path.join(o, f"{nm}.zip")
    with requests.get(url, headers=h, stream=True) as r:
        r.raise_for_status()
        with open(fp, "wb") as f:
            for c in r.iter_content(chunk_size=8192):
                f.write(c)

if __name__ == "__main__":
    t = get_token()
    w = [
        ("2015-11-01", "2015-12-31"),
        ("2018-01-01", "2018-03-31"),
        ("2021-01-01", "2021-03-31"),
        ("2024-11-01", "2025-02-15")
    ]
    for sd, ed in w:
        s = search_scenes(sd, ed)
        if s:
            print(f"Downloading {s['Name']}...")
            download_scene(s["Id"], s["Name"], t)
        else:
            print(f"No scene found for {sd} to {ed}")
"""Download WorldCereal reference labels for Australia (pulses, cereals, canola) from the WorldCereal RDM.

Run this where https://ewoc-rdm-api.iiasa.ac.at is reachable (e.g. your own computer; it is blocked in the
cloud session). Public collections need no login. Needs: pip install requests pandas geopandas pyarrow

    python fetch_worldcereal_aus.py            # writes ./worldcereal_aus/...

Collections (found by the Australia discovery notebook, SA/Vic search box):
  2018-2023_aus_clumcom_poly_110  ABARES Catchment Scale Land Use of Australia, commodities
  2021/2022_glo_ewocval_poly_111  WorldCereal global crop validation set
Crop groups use the WorldCereal legend (class_mappings.json, CROPTYPE28):
  1105* dry pulses/legumes, 1101* cereals, 110600003x rapeseed/canola.

Outputs:
  worldcereal_aus/code_counts.csv            counts per collection and EWOC code (all codes)
  worldcereal_aus/aus_labels.parquet         Australian samples in the three crop groups, with geometry
  worldcereal_aus/aus_labels_summary.csv     samples per collection, year and crop group
Upload aus_labels.parquet (or the whole folder) back to the session.
"""
import os
import sys
import time

import pandas as pd
import requests

BASE = "https://ewoc-rdm-api.iiasa.ac.at"
COLLECTIONS = [f"{y}_aus_clumcom_poly_110" for y in range(2018, 2024)] + \
              ["2021_glo_ewocval_poly_111", "2022_glo_ewocval_poly_111"]
AUS_BBOX = (112.0, -44.5, 154.5, -9.0)  # west, south, east, north
OUT = "worldcereal_aus"
S = requests.Session()


def get(url, **kw):
    for k in range(5):
        try:
            r = S.get(url, timeout=120, **kw)
            if r.status_code == 200:
                return r
            print("  HTTP", r.status_code, url, r.text[:200])
        except requests.RequestException as e:
            print("  retry", k + 1, e)
        time.sleep(2 * (k + 1))
    raise RuntimeError(f"failed: {url}")


def group(code):
    c = str(int(code))
    if c.startswith("1105"):
        return "pulse"
    if c.startswith("1101"):
        return "cereal"
    if c.startswith("110600003"):
        return "canola"
    return None


def code_counts():
    rows = []
    for cid in COLLECTIONS:
        try:
            res = get(f"{BASE}/collections/{cid}/items/codestats").json()
            for s in res.get("ewocStats", []):
                rows.append({"collection": cid, "ewoc_code": s["code"], "count": s["count"],
                             "group": group(s["code"])})
        except Exception as e:
            print("codestats failed for", cid, e)
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(OUT, "code_counts.csv"), index=False)
    print(df.groupby(["collection", "group"], dropna=False)["count"].sum().to_string())
    return df


def download(cid):
    """GeoParquet of the whole collection via the download link; falls back to paged items."""
    import geopandas as gpd
    path = os.path.join(OUT, f"{cid}.parquet")
    if not os.path.exists(path):
        try:
            link = get(f"{BASE}/collections/{cid}/download").text.strip().strip('"')
            with open(path, "wb") as f:
                f.write(get(link).content)
        except Exception as e:
            print("  download link failed, paging items instead:", e)
            feats, skip = [], 0
            while True:
                r = get(f"{BASE}/collections/{cid}/items", params={"SkipCount": skip, "MaxResultCount": 1000}).json()
                feats += r.get("features", [])
                skip += r.get("NumberReturned", 0)
                if not r.get("NumberReturned") or skip >= r.get("NumberMatched", 0):
                    break
            gpd.GeoDataFrame.from_features(feats, crs=4326).to_parquet(path)
    return gpd.read_parquet(path)


def main():
    os.makedirs(OUT, exist_ok=True)
    counts = code_counts()
    keep = counts[counts.group.notna()].collection.unique()
    parts = []
    for cid in keep:
        print("downloading", cid)
        g = download(cid)
        g = g.to_crs(4326) if g.crs else g.set_crs(4326)
        x0, y0, x1, y1 = AUS_BBOX
        c = g.geometry.representative_point()
        g = g[(c.x >= x0) & (c.x <= x1) & (c.y >= y0) & (c.y <= y1)].copy()
        g["group"] = g["ewoc_code"].map(group)
        g = g[g.group.notna()]
        g["collection"] = cid
        cols = [c for c in ("sample_id", "ewoc_code", "group", "valid_time", "irrigation_status",
                            "quality_score_ct", "collection", "geometry") if c in g.columns]
        parts.append(g[cols])
        print(f"  {len(g)} Australian samples:", g.group.value_counts().to_dict())
    if not parts:
        print("No pulse, cereal or canola samples found.")
        return
    allg = pd.concat(parts, ignore_index=True)
    allg = allg.set_geometry("geometry")
    allg.to_parquet(os.path.join(OUT, "aus_labels.parquet"))
    allg["year"] = pd.to_datetime(allg["valid_time"], errors="coerce").dt.year if "valid_time" in allg else None
    s = allg.groupby(["collection", "year", "group"]).size().rename("samples").reset_index()
    s.to_csv(os.path.join(OUT, "aus_labels_summary.csv"), index=False)
    print(s.to_string(index=False))
    print("\nDone. Upload", os.path.join(OUT, "aus_labels.parquet"))


if __name__ == "__main__":
    sys.exit(main())

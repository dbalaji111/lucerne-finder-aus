"""Sentinel-2 access from the public AWS archive (sentinel-cogs) without the STAC API."""
import os, re, json, ssl, urllib.request, concurrent.futures as cf, datetime as dt
from functools import lru_cache

os.environ.setdefault("CURL_CA_BUNDLE", "/root/.ccr/ca-bundle.crt")
os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
os.environ.setdefault("GDAL_HTTP_MAX_RETRY", "4")
os.environ.setdefault("GDAL_HTTP_RETRY_DELAY", "1")
os.environ.setdefault("CPL_VSIL_CURL_ALLOWED_EXTENSIONS", ".tif")
os.environ.setdefault("GDAL_HTTP_MULTIRANGE", "YES")
os.environ.setdefault("GDAL_HTTP_MERGE_CONSECUTIVE_RANGES", "YES")

BUCKET = "https://sentinel-cogs.s3.us-west-2.amazonaws.com"
CACHE = os.path.join(os.path.dirname(__file__), "cache")
os.makedirs(CACHE, exist_ok=True)
_ctx = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")


def _get(url, tries=4):
    for k in range(tries):
        try:
            return urllib.request.urlopen(url, context=_ctx, timeout=60).read().decode()
        except Exception:
            if k == tries - 1:
                raise


def list_items(tile, year):
    """All STAC items for an MGRS tile ('54HVE') and year, cached on disk."""
    path = os.path.join(CACHE, f"items_{tile}_{year}.json")
    if os.path.exists(path):
        return json.load(open(path))
    zone, band, sq = tile[:2], tile[2], tile[3:]
    prefixes = []
    for m in range(1, 13):
        x = _get(f"{BUCKET}/?list-type=2&prefix=sentinel-s2-l2a-cogs/{zone}/{band}/{sq}/{year}/{m}/&delimiter=/")
        prefixes += re.findall(r"<Prefix>([^<]*L2A/)</Prefix>", x)

    def item(p):
        name = p.rstrip("/").split("/")[-1]
        try:
            it = json.loads(_get(f"{BUCKET}/{p}{name}.json"))
        except Exception:
            return None
        keep = ("red", "nir", "rededge1", "scl")
        return {"id": it["id"], "bbox": it["bbox"], "properties": {k: it["properties"].get(k) for k in
                ("datetime", "eo:cloud_cover", "proj:epsg", "earthsearch:boa_offset_applied", "s2:nodata_pixel_percentage")},
                "assets": {k: {"href": it["assets"][k]["href"], "raster:bands": it["assets"][k].get("raster:bands")}
                           for k in keep if k in it["assets"]}}

    with cf.ThreadPoolExecutor(16) as ex:
        items = [i for i in ex.map(item, prefixes) if i]
    items.sort(key=lambda i: i["properties"]["datetime"])
    json.dump(items, open(path, "w"))
    return items


def scenes(tile, start, end, max_cloud=60):
    """One item per date (lowest cloud) within [start, end)."""
    out = {}
    for y in range(int(start[:4]), int(end[:4]) + 1):
        for it in list_items(tile, y):
            p = it["properties"]
            if not (start <= p["datetime"][:10] < end) or (p["eo:cloud_cover"] or 0) >= max_cloud:
                continue
            if not all(a in it["assets"] for a in ("red", "nir", "rededge1", "scl")):
                continue  # incomplete item in the archive (seen in 2026)
            d = p["datetime"][:10]
            if d not in out or p["eo:cloud_cover"] < out[d]["properties"]["eo:cloud_cover"]:
                out[d] = it
    return [out[d] for d in sorted(out)]


def scale_offset(item, asset):
    rb = (item["assets"][asset].get("raster:bands") or [{}])[0]
    applied = item["properties"].get("earthsearch:boa_offset_applied") is True
    return rb.get("scale", 1.0) or 1.0, 0.0 if applied else (rb.get("offset", 0.0) or 0.0)

"""Extract per-pixel Sentinel-2 time series (NDVI, NDRE, SCL) for training/evaluation boxes.

Boxes:
  dlf_*  : around each cluster of DLF lucerne paddocks (2025). Pixels inside paddocks (20 m inner buffer)
           are positives; a random sample of pixels > 300 m from any DLF paddock is unlabelled background.
  belt_* : 6 x 6 km boxes in SA cereal-belt districts (2025), unlabelled background with low lucerne share.
  wc21_* : WorldCereal 2021 cereal polygons with 2021 imagery (known non-lucerne, cross-year test).
Output: one compressed .npz per box in data/.
"""
import os, sys, json, time, threading, concurrent.futures as cf
import numpy as np, geopandas as gpd, mgrs, rasterio
from rasterio.windows import from_bounds
from rasterio.enums import Resampling
from rasterio.features import rasterize
from shapely.geometry import box as sbox
from pyproj import Transformer
from scipy.sparse.csgraph import connected_components
import s2lib

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data"); os.makedirs(OUT, exist_ok=True)
RES, MARGIN, BG_DLF, BG_BELT, SEED = 20, 1000, 6000, 12000, 42
_mg = mgrs.MGRS()
_local = threading.local()


def tile_of(lon, lat):
    return _mg.toMGRS(lat, lon, MGRSPrecision=0)


def plan_boxes():
    boxes = []
    dlf = gpd.read_file(os.path.join(HERE, "dlf_paddocks.geojson"))
    dlf["geometry"] = dlf.geometry.make_valid()
    alb = dlf.to_crs(3577)
    d = alb.geometry.apply(lambda a: alb.distance(a)).values
    _, lab = connected_components(d < 2000)
    dlf["cl"] = lab
    for k, grp in dlf.groupby("cl"):
        c = grp.to_crs(4326).union_all().centroid
        boxes.append(dict(name=f"dlf_{k:02d}", kind="dlf", tile=tile_of(c.x, c.y), start="2025-01-01", end="2026-01-01",
                          polys=grp, bounds_ll=grp.total_bounds))
    belt = {  # cereal-belt districts, 2025 (unlabelled, low lucerne share expected)
        "belt_midnorth": (138.42, -34.15), "belt_yorke": (137.67, -34.37), "belt_eyre": (135.73, -34.26),
        "belt_murraybridge": (139.09, -35.11), "belt_roseworthy": (138.75, -34.52)}
    for name, (lon, lat) in belt.items():
        boxes.append(dict(name=name, kind="belt", tile=tile_of(lon, lat), start="2025-01-01", end="2026-01-01",
                          center=(lon, lat), half=3000))
    wc = gpd.read_file(os.path.join(HERE, "..", "mock", "cereals_2021_ref.geojson"))
    for name, (lon, lat) in {"wc21_murraybridge": (139.09, -35.11), "wc21_roseworthy": (138.75, -34.52)}.items():
        boxes.append(dict(name=name, kind="wc21", tile=tile_of(lon, lat), start="2021-01-01", end="2022-01-01",
                          center=(lon, lat), half=6000, polys=wc))
    return boxes


def grid_for(b, epsg):
    to = Transformer.from_crs(4326, epsg, always_xy=True)
    if "center" in b:
        cx, cy = to.transform(*b["center"])
        x0, y0, x1, y1 = cx - b["half"], cy - b["half"], cx + b["half"], cy + b["half"]
    else:
        xs, ys = to.transform([b["bounds_ll"][0], b["bounds_ll"][2], b["bounds_ll"][0], b["bounds_ll"][2]],
                              [b["bounds_ll"][1], b["bounds_ll"][1], b["bounds_ll"][3], b["bounds_ll"][3]])
        x0, x1, y0, y1 = min(xs) - MARGIN, max(xs) + MARGIN, min(ys) - MARGIN, max(ys) + MARGIN
        if x1 - x0 < 3000: m = (3000 - (x1 - x0)) / 2; x0 -= m; x1 += m
        if y1 - y0 < 3000: m = (3000 - (y1 - y0)) / 2; y0 -= m; y1 += m
    x0, y0 = np.floor(x0 / RES) * RES, np.floor(y0 / RES) * RES
    x1, y1 = np.ceil(x1 / RES) * RES, np.ceil(y1 / RES) * RES
    return x0, y0, x1, y1, int((x1 - x0) / RES), int((y1 - y0) / RES)


def select_pixels(b, epsg, grid):
    x0, y0, x1, y1, W, H = grid
    tr = rasterio.transform.from_origin(x0, y1, RES, RES)
    rng = np.random.default_rng(SEED)
    label = np.full(H * W, -1, np.int16); fid = np.full(H * W, -1, np.int16)
    if b["kind"] == "dlf":
        polys = gpd.read_file(os.path.join(HERE, "dlf_paddocks.geojson")).to_crs(epsg)
        polys["geometry"] = polys.geometry.make_valid()
        idx = {f: i for i, f in enumerate(polys.field_id)}
        excl = rasterize([(g.buffer(300), 1) for g in polys.geometry], (H, W), transform=tr, fill=0).ravel()
        inner = rasterize([(g.buffer(-20) if not g.buffer(-20).is_empty else g, idx[f] + 1)
                           for g, f in zip(polys.geometry, polys.field_id) if g.intersects(sbox(x0, y0, x1, y1))],
                          (H, W), transform=tr, fill=0).ravel()
        pos = np.flatnonzero(inner > 0); label[pos] = 1; fid[pos] = inner[pos] - 1
        bg = np.flatnonzero(excl == 0)
        bg = rng.choice(bg, min(BG_DLF, len(bg)), replace=False); label[bg] = 0
    elif b["kind"] == "belt":
        bg = rng.choice(H * W, min(BG_BELT, H * W), replace=False); label[bg] = 0
    else:  # wc21: known cereal polygons (label 2) + background sample
        polys = b["polys"].to_crs(epsg)
        inside = polys[polys.intersects(sbox(x0, y0, x1, y1))].reset_index(drop=True)
        m = rasterize([(g, i + 1) for i, g in enumerate(inside.geometry)], (H, W), transform=tr, fill=0,
                      all_touched=False).ravel()
        cer = np.flatnonzero(m > 0); label[cer] = 2; fid[cer] = 1000 + m[cer] - 1
        bg = np.flatnonzero(m == 0); bg = rng.choice(bg, min(4000, len(bg)), replace=False); label[bg] = 0
        b["wc_ids"] = inside.field_id.tolist()
    sel = np.flatnonzero(label >= 0)
    rows, cols = sel // W, sel % W
    xs, ys = x0 + (cols + 0.5) * RES, y1 - (rows + 0.5) * RES
    lon, lat = Transformer.from_crs(epsg, 4326, always_xy=True).transform(xs, ys)
    return sel, label[sel], fid[sel], np.asarray(lon), np.asarray(lat)


def worldcover(lon, lat):
    """ESA WorldCover 2021 class at each point."""
    out = np.zeros(len(lon), np.uint8)
    for (tla, tlo) in {(int(np.floor(la / 3) * 3), int(np.floor(lo / 3) * 3)) for la, lo in zip(lat, lon)}:
        name = f"{'S' if tla < 0 else 'N'}{abs(tla):02d}{'W' if tlo < 0 else 'E'}{abs(tlo):03d}"
        url = f"/vsicurl/https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{name}_Map.tif"
        m = (np.floor(lat / 3) * 3 == tla) & (np.floor(lon / 3) * 3 == tlo)
        with rasterio.open(url) as ds:
            w = from_bounds(lon[m].min() - .001, lat[m].min() - .001, lon[m].max() + .001, lat[m].max() + .001, ds.transform)
            w = w.round_offsets().round_lengths()
            a = ds.read(1, window=w)
            r, c = rasterio.transform.rowcol(ds.window_transform(w), lon[m], lat[m])
            out[m] = a[np.clip(r, 0, a.shape[0] - 1), np.clip(c, 0, a.shape[1] - 1)]
    return out


def read_scene(item, grid, sel):
    x0, y0, x1, y1, W, H = grid
    res = {}
    for asset, rs in (("red", Resampling.bilinear), ("nir", Resampling.bilinear),
                      ("rededge1", Resampling.bilinear), ("scl", Resampling.nearest)):
        for k in range(3):
            try:
                with rasterio.open("/vsicurl/" + item["assets"][asset]["href"]) as ds:
                    w = from_bounds(x0, y0, x1, y1, ds.transform)
                    a = ds.read(1, window=w, out_shape=(H, W), resampling=rs, boundless=True, fill_value=0)
                res[asset] = a.ravel()[sel]
                break
            except Exception as e:
                if k == 2: raise
                time.sleep(2)
    nod = (res["red"] == 0) | (res["nir"] == 0) | (res["scl"] == 0)
    if nod.mean() > 0.95:
        return None
    s, o = s2lib.scale_offset(item, "red")
    red, nir = res["red"] * s + o, res["nir"] * s + o
    s, o = s2lib.scale_offset(item, "rededge1")
    re1 = res["rededge1"] * s + o
    valid = np.isin(res["scl"], [4, 5, 6]) & ~nod & (red >= 0) & (nir >= 0) & (re1 >= 0) & (nir + red > 0)
    with np.errstate(invalid="ignore", divide="ignore"):
        ndvi = np.where(valid, (nir - red) / (nir + red), np.nan)
        ndre = np.where(valid & (nir + re1 > 0), (nir - re1) / (nir + re1), np.nan)
    ndvi[(ndvi > 1) | (ndvi < -1)] = np.nan
    return ndvi.astype(np.float16), ndre.astype(np.float16), res["scl"].astype(np.uint8)


def run_box(b):
    path = os.path.join(OUT, f"{b['name']}.npz")
    if os.path.exists(path):
        return f"{b['name']}: cached"
    items = s2lib.scenes(b["tile"], b["start"], b["end"], max_cloud=60)
    epsg = items[0]["properties"]["proj:epsg"]
    grid = grid_for(b, epsg)
    sel, label, fid, lon, lat = select_pixels(b, epsg, grid)
    wc = worldcover(lon, lat)
    t0 = time.time()
    with cf.ThreadPoolExecutor(24) as ex:
        res = list(ex.map(lambda it: read_scene(it, grid, sel), items))
    keep = [i for i, r in enumerate(res) if r is not None]
    ndvi = np.stack([res[i][0] for i in keep], 1); ndre = np.stack([res[i][1] for i in keep], 1)
    scl = np.stack([res[i][2] for i in keep], 1)
    dates = np.array([items[i]["properties"]["datetime"][:10] for i in keep])
    np.savez_compressed(path, ndvi=ndvi, ndre=ndre, scl=scl, dates=dates, label=label, fid=fid, lon=lon, lat=lat,
                        wc=wc, tile=b["tile"], kind=b["kind"], start=b["start"], end=b["end"], grid=np.array(grid[:4]),
                        wc_ids=np.array(b.get("wc_ids", [])))
    return (f"{b['name']}: tile {b['tile']} {grid[4]}x{grid[5]} px, {len(keep)}/{len(items)} scenes, "
            f"{(label == 1).sum()} pos, {(label == 0).sum()} bg, {(label == 2).sum()} cereal, {time.time() - t0:.0f}s")


if __name__ == "__main__":
    boxes = plan_boxes()
    only = sys.argv[1:]
    for b in boxes:
        if only and not any(b["name"].startswith(o) for o in only):
            continue
        try:
            print(run_box(b), flush=True)
        except Exception as e:
            print(f"{b['name']}: FAILED {type(e).__name__}: {e}", flush=True)

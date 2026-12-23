"""Multi-band Sentinel-2 time series for Australia's main export-crop districts (no labels).

Season window: 2025-07-01 to 2027-01-01, which covers the 2025/26 summer crops (sorghum, cotton,
rice, sugarcane) and the 2026 winter crops (wheat, barley, oats, canola, pulses).

Per box (6 x 6 km, placed on the densest ESA WorldCover cropland window near a district seed point):
up to 8,000 random 20 m pixels; for every scene with < 60 % cloud, surface reflectance x 10000 (uint16)
for blue, green, red, rededge1, nir and swir16, plus the scene classification (SCL).

Usage:  python crops/s2multi.py [box-prefix ...]      (writes crops/data/s2/<box>.npz, git-ignored)
"""
import os, re, sys, json, time, concurrent.futures as cf
import numpy as np, rasterio
from rasterio.windows import from_bounds
from rasterio.enums import Resampling

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "model"))
import s2lib, extract  # noqa: E402

OUT = os.path.join(HERE, "data", "s2"); os.makedirs(OUT, exist_ok=True)
CACHE = os.path.join(HERE, "data", "items"); os.makedirs(CACHE, exist_ok=True)
START, END = "2025-07-01", "2027-01-01"
BANDS = ("blue", "green", "red", "rededge1", "nir", "swir16")
N_PIX, HALF = 8000, 3000

# District seed points (lon, lat). The box is moved to the densest WorldCover cropland 6 km window
# within +/- 0.2 deg. Names say which crops the district is known for, not what the pixels are.
SEEDS = {
    # winter cereals, canola, pulses (southern and western grain belt)
    "lentil_sa_yorke_maitland": (137.67, -34.37),
    "lentil_sa_midnorth_blyth": (138.00, -33.85),
    "lentil_vic_wimmera_horsham": (142.20, -36.60),
    "lentil_vic_wimmera_nhill": (141.65, -36.33),
    "barley_sa_eyre_cummins": (135.80, -34.10),
    "canola_nsw_riverina_temora": (147.55, -34.60),
    "canola_wa_esperance": (122.10, -33.55),
    "barley_wa_kellerberrin": (117.30, -31.60),  # Merredin tile 50JNK is missing from the AWS archive
    "lupin_wa_mingenew": (115.40, -29.20),
    # northern grains: chickpea in winter, sorghum and cotton in summer
    "chickpea_nsw_moree": (149.85, -29.47),
    "chickpea_nsw_narrabri": (149.60, -30.30),
    "chickpea_nsw_liverpool_plains": (150.10, -31.15),
    "chickpea_qld_darling_downs": (151.406, -27.219),
    "cotton_nsw_wee_waa": (149.45, -30.22),
    "cotton_qld_emerald": (148.20, -23.50),
    # irrigated rice and sugarcane
    "rice_nsw_coleambally": (145.90, -34.80),
    "rice_nsw_murrami": (146.25, -34.42),
    "sugarcane_qld_burdekin": (147.30, -19.60),
    "sugarcane_qld_bundaberg": (152.30, -24.90),
}


def list_items(tile, year):
    """Like s2lib.list_items, but keeps all six bands (separate cache)."""
    path = os.path.join(CACHE, f"items_{tile}_{year}.json")
    if os.path.exists(path):
        return json.load(open(path))
    zone, band, sq = tile[:2], tile[2], tile[3:]
    prefixes = []
    for m in range(1, 13):
        x = s2lib._get(f"{s2lib.BUCKET}/?list-type=2&prefix=sentinel-s2-l2a-cogs/{zone}/{band}/{sq}/{year}/{m}/&delimiter=/")
        prefixes += re.findall(r"<Prefix>([^<]*L2A/)</Prefix>", x)

    def item(p):
        name = p.rstrip("/").split("/")[-1]
        try:
            it = json.loads(s2lib._get(f"{s2lib.BUCKET}/{p}{name}.json"))
        except Exception:
            return None
        return {"id": it["id"], "properties": {k: it["properties"].get(k) for k in
                ("datetime", "eo:cloud_cover", "proj:epsg", "earthsearch:boa_offset_applied")},
                "assets": {k: {"href": it["assets"][k]["href"], "raster:bands": it["assets"][k].get("raster:bands")}
                           for k in BANDS + ("scl",) if k in it["assets"]}}

    with cf.ThreadPoolExecutor(16) as ex:
        items = [i for i in ex.map(item, prefixes) if i]
    items.sort(key=lambda i: i["properties"]["datetime"])
    json.dump(items, open(path, "w"))
    return items


def scenes(tile, max_cloud=60):
    out = {}
    for y in range(int(START[:4]), int(END[:4]) + 1):
        for it in list_items(tile, y):
            p = it["properties"]; d = p["datetime"][:10]
            if not (START <= d < END) or (p["eo:cloud_cover"] or 0) >= max_cloud:
                continue
            if not all(a in it["assets"] for a in BANDS + ("scl",)):
                continue
            if d not in out or p["eo:cloud_cover"] < out[d]["properties"]["eo:cloud_cover"]:
                out[d] = it
    return [out[d] for d in sorted(out)]


def densest_window(lon, lat, search=0.2, win_km=6):
    """Centre of the 6 km window with the highest WorldCover cropland share near (lon, lat)."""
    tla, tlo = int(np.floor(lat / 3) * 3), int(np.floor(lon / 3) * 3)
    name = f"{'S' if tla < 0 else 'N'}{abs(tla):02d}{'W' if tlo < 0 else 'E'}{abs(tlo):03d}"
    url = f"/vsicurl/https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{name}_Map.tif"
    x0, x1 = max(lon - search, tlo), min(lon + search, tlo + 3)
    y0, y1 = max(lat - search, tla), min(lat + search, tla + 3)
    n = 400  # ~100 m cells
    with rasterio.open(url) as ds:
        a = ds.read(1, window=from_bounds(x0, y0, x1, y1, ds.transform), out_shape=(n, n),
                    resampling=Resampling.nearest)
    crop = (a == 40).astype(np.float32)
    k = max(3, int(round(win_km / 111 / ((x1 - x0) / n))))
    c = np.pad(crop.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    s = c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]
    r, q = np.unravel_index(np.argmax(s), s.shape)
    return (x0 + (q + k / 2) * (x1 - x0) / n, y1 - (r + k / 2) * (y1 - y0) / n), float(s[r, q] / k ** 2)


def summer_green_window(lon, lat, search_km=25, win_km=6):
    """Centre of the 6 km window with the most green (NDVI > 0.6) land in a clear Jan-Mar 2026 scene.

    Used for irrigated summer crops (rice, cotton): WorldCover cropland density favours dryland.
    """
    from pyproj import Transformer
    tile = extract.tile_of(lon, lat)
    cand = [it for y in (2026,) for it in list_items(tile, y)
            if "2026-01-15" <= it["properties"]["datetime"][:10] < "2026-03-15"
            and all(a in it["assets"] for a in ("red", "nir", "scl"))]
    cand = sorted(cand, key=lambda i: i["properties"]["eo:cloud_cover"])[:4]
    epsg = cand[0]["properties"]["proj:epsg"]
    cx, cy = Transformer.from_crs(4326, epsg, always_xy=True).transform(lon, lat)
    r = search_km * 1000; n = int(2 * r / 100)
    green = np.zeros((n, n), np.float32)
    for it in cand:  # green in any of the four clearest scenes
        arr = {}
        for a in ("red", "nir", "scl"):
            with rasterio.open("/vsicurl/" + it["assets"][a]["href"]) as ds:
                w = from_bounds(cx - r, cy - r, cx + r, cy + r, ds.transform)
                arr[a] = ds.read(1, window=w, out_shape=(n, n), boundless=True, fill_value=0,
                                 resampling=Resampling.nearest).astype(np.float32)
        with np.errstate(all="ignore"):
            ndvi = (arr["nir"] - arr["red"]) / (arr["nir"] + arr["red"])
        green = np.maximum(green, ((ndvi > 0.6) & np.isin(arr["scl"], [4, 5])).astype(np.float32))
    when = ",".join(i["properties"]["datetime"][:10] for i in cand)
    # keep WorldCover cropland only (summer-green forest and wet-season woodland are not crops)
    gx = cx - r + (np.arange(n) + 0.5) * 100; gy = cy + r - (np.arange(n) + 0.5) * 100
    X, Y = np.meshgrid(gx, gy)
    glon, glat = Transformer.from_crs(epsg, 4326, always_xy=True).transform(X.ravel(), Y.ravel())
    green *= (extract.worldcover(np.asarray(glon), np.asarray(glat)) == 40).reshape(n, n)
    k = int(win_km * 10)
    c = np.pad(green.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    sm = c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]
    q, p_ = np.unravel_index(np.argmax(sm), sm.shape)
    x, y = cx - r + (p_ + k / 2) * 100, cy + r - (q + k / 2) * 100
    lo, la = Transformer.from_crs(epsg, 4326, always_xy=True).transform(x, y)
    return (lo, la), float(sm[q, p_] / k ** 2), when


def read_scene(item, grid, sel):
    x0, y0, x1, y1, W, H = grid
    res = {}
    for asset in BANDS + ("scl",):
        rs = Resampling.nearest if asset == "scl" else Resampling.average
        for k in range(3):
            try:
                with rasterio.open("/vsicurl/" + item["assets"][asset]["href"]) as ds:
                    w = from_bounds(x0, y0, x1, y1, ds.transform)
                    a = ds.read(1, window=w, out_shape=(H, W), resampling=rs, boundless=True, fill_value=0)
                res[asset] = a.ravel()[sel]
                break
            except Exception:
                if k == 2:
                    raise
                time.sleep(2)
    if (res["scl"] == 0).mean() > 0.95:
        return None
    refl = []
    for b in BANDS:
        s, o = s2lib.scale_offset(item, b)
        v = res[b] * s + o
        refl.append(np.clip(np.round(v * 10000), 0, 65535).astype(np.uint16))
    return np.stack(refl, 1), res["scl"].astype(np.uint8)


def run_box(name, seed):
    path = os.path.join(OUT, f"{name}.npz")
    if os.path.exists(path):
        return f"{name}: cached"
    if name.startswith(("rice", "cotton")):
        (lon, lat), green, when = summer_green_window(*seed)
        print(f"{name}: placed on summer-green window ({green:.0%} green on {when})", flush=True)
    (lon, lat), share = ((lon, lat), None) if name.startswith(("rice", "cotton")) else densest_window(*seed)
    if share is None:
        share = float(np.mean(extract.worldcover(np.array([lon]), np.array([lat])) == 40))
    tile = extract.tile_of(lon, lat)
    items = scenes(tile)
    epsg = items[0]["properties"]["proj:epsg"]
    b = dict(name=name, kind="belt", center=(lon, lat), half=HALF)
    grid = extract.grid_for(b, epsg)
    extract.BG_BELT = N_PIX
    sel, _, _, plon, plat = extract.select_pixels(b, epsg, grid)
    wc = extract.worldcover(plon, plat)
    t0 = time.time()
    with cf.ThreadPoolExecutor(16) as ex:
        res = list(ex.map(lambda it: read_scene(it, grid, sel), items))
    keep = [i for i, r in enumerate(res) if r is not None]
    refl = np.stack([res[i][0] for i in keep], 1)          # (pixels, scenes, bands)
    scl = np.stack([res[i][1] for i in keep], 1)
    dates = np.array([items[i]["properties"]["datetime"][:10] for i in keep])
    np.savez_compressed(path, refl=refl, scl=scl, dates=dates, bands=np.array(BANDS), lon=plon, lat=plat,
                        wc=wc, tile=tile, center=np.array([lon, lat]), seed=np.array(seed),
                        crop_share_wc=share)
    return (f"{name}: tile {tile} centre ({lon:.3f}, {lat:.3f}) WorldCover cropland {share:.0%}, "
            f"{len(keep)}/{len(items)} scenes, {time.time() - t0:.0f}s")


def _run(nm):
    try:
        return run_box(nm, SEEDS[nm])
    except Exception as e:
        return f"{nm}: FAILED {type(e).__name__}: {e}"


if __name__ == "__main__":
    only = sys.argv[1:]
    names = [n for n in SEEDS if not only or any(n.startswith(o) for o in only)]
    with cf.ProcessPoolExecutor(3) as ex:
        for msg in ex.map(_run, names):
            print(msg, flush=True)

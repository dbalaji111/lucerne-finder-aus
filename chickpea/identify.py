"""Chickpea identifier for one paddock: fetches Sentinel-2 live from AWS and scores it.

Usage:
  python chickpea/identify.py LON LAT [--year 2026] [--radius 150] [--out DIR]

Reads every 20 m pixel within `radius` metres of the point for Apr-Dec of `year`, computes the
chickpea features and the v0 chickpea-candidate score (see chickpea_lib.py), prints a summary and
writes a figure (NDVI / canopy-water curves and the score parts) plus a JSON file.

v0 is a knowledge-based score, not a trained classifier: treat the answer as "looks like chickpea
by these rules", not as a confirmed crop type.
"""
import argparse, json, os, sys, time, concurrent.futures as cf
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "crops")); sys.path.insert(0, os.path.join(HERE, "..", "model"))
import s2multi, extract  # noqa: E402
import chickpea_lib as cl  # noqa: E402


def fetch(lon, lat, year, radius=150, max_cloud=60):
    """Reflectance (pixels, scenes, 6) x10000, SCL, dates, pixel lon/lat for a disc around a point."""
    tile = extract.tile_of(lon, lat)
    items = {}
    for it in s2multi.list_items(tile, year):
        p = it["properties"]; d = p["datetime"][:10]
        if not (f"{year}-04-01" <= d < f"{year + 1}-01-01") or (p["eo:cloud_cover"] or 0) >= max_cloud:
            continue
        if not all(a in it["assets"] for a in cl.BANDS + ("scl",)):
            continue
        if d not in items or p["eo:cloud_cover"] < items[d]["properties"]["eo:cloud_cover"]:
            items[d] = it
    items = [items[d] for d in sorted(items)]
    if not items:
        raise SystemExit(f"no Sentinel-2 scenes for tile {tile} in {year}")
    epsg = items[0]["properties"]["proj:epsg"]
    b = dict(name="pt", kind="belt", center=(lon, lat), half=radius)
    grid = extract.grid_for(b, epsg)
    x0, y0, x1, y1, W, H = grid
    rows, cols = np.divmod(np.arange(W * H), W)
    xs, ys = x0 + (cols + .5) * extract.RES, y1 - (rows + .5) * extract.RES
    from pyproj import Transformer
    cx, cy = Transformer.from_crs(4326, epsg, always_xy=True).transform(lon, lat)
    sel = np.flatnonzero((xs - cx) ** 2 + (ys - cy) ** 2 <= radius ** 2)
    plon, plat = Transformer.from_crs(epsg, 4326, always_xy=True).transform(xs[sel], ys[sel])
    with cf.ThreadPoolExecutor(16) as ex:
        res = list(ex.map(lambda it: s2multi.read_scene(it, grid, sel), items))
    keep = [i for i, r in enumerate(res) if r is not None]
    refl = np.stack([res[i][0] for i in keep], 1); scl = np.stack([res[i][1] for i in keep], 1)
    dates = np.array([items[i]["properties"]["datetime"][:10] for i in keep], dtype="datetime64[D]")
    return refl, scl, dates, np.asarray(plon), np.asarray(plat), tile


def identify(lon, lat, year=2026, radius=150, out=None):
    t0 = time.time()
    refl, scl, dates, plon, plat, tile = fetch(lon, lat, year, radius)
    F, curves = cl.features(refl, scl, dates, year, plon, plat)
    S = cl.score_v0(F)
    med = lambda c: float(np.nanmedian(c))
    summary = dict(
        lon=lon, lat=lat, year=year, tile=tile, pixels=len(F), scenes=len(dates), seconds=round(time.time() - t0),
        chickpea_region=bool(F.chickpea_region.iloc[0]), region=str(F.region_name.iloc[0]) or "outside main chickpea regions",
        winter_crop_share=round(float(S.winter_crop.mean()), 2), canola_like_share=round(float((~S.not_canola).mean()), 2),
        median_peak_ndvi=round(med(F.peak_ndvi), 3), median_lswi_at_peak=round(med(F.lswi_at_peak), 3),
        median_greenup_day_after_1_apr=int(np.median(F.greenup_day[F.greenup_day >= 0])) if (F.greenup_day >= 0).any() else None,
        median_score=round(med(S.score), 3), chickpea_candidate_share=round(float(S.chickpea_candidate.mean()), 2),
    )
    summary["verdict"] = ("chickpea-like (v0 rules)" if summary["chickpea_candidate_share"] >= 0.5 else
                          "not chickpea-like (v0 rules)")
    if out:
        os.makedirs(out, exist_ok=True)
        tag = f"{lon:.4f}_{lat:.4f}_{year}"
        json.dump(summary, open(os.path.join(out, f"identify_{tag}.json"), "w"), indent=2)
        _plot(curves, S, F, year, summary, os.path.join(out, f"identify_{tag}.png"))
    return summary, F, S, curves


def _plot(curves, S, F, year, summary, path):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    d = (cl.season_bins(year) + np.timedelta64(5, "D")).astype("datetime64[D]").astype(object)
    fig, ax = plt.subplots(1, 3, figsize=(16, 4))
    for k, c in [("ndvi", "tab:green"), ("lswi", "tab:blue"), ("ndre", "tab:purple")]:
        q = np.nanpercentile(curves[k], [25, 50, 75], 0)
        ax[0].plot(d, q[1], color=c, label=k); ax[0].fill_between(d, q[0], q[2], color=c, alpha=.2)
    ax[0].axhline(cl.V0["peak_open"][0], color="k", ls=":", lw=1); ax[0].legend(); ax[0].set_title("Paddock curves (median, IQR)")
    ax[0].tick_params(axis="x", rotation=45)
    parts = S[["canopy", "water", "timing", "region_prior"]].mean()
    ax[1].bar(parts.index, parts.values, color=["tab:green", "tab:blue", "tab:orange", "grey"]); ax[1].set_ylim(0, 1)
    ax[1].set_title("v0 score parts (mean over pixels)")
    ax[2].hist(S.score, bins=20, range=(0, 1)); ax[2].axvline(cl.V0["threshold"], color="r", ls="--")
    ax[2].set_title(f"score per pixel: {summary['chickpea_candidate_share']:.0%} above threshold")
    fig.suptitle(f"({summary['lon']:.4f}, {summary['lat']:.4f}) {year}: {summary['verdict']}")
    fig.tight_layout(); fig.savefig(path, dpi=100); plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lon", type=float); ap.add_argument("lat", type=float)
    ap.add_argument("--year", type=int, default=2026); ap.add_argument("--radius", type=float, default=150)
    ap.add_argument("--out", default=os.path.join(HERE, "outputs"))
    a = ap.parse_args()
    s, *_ = identify(a.lon, a.lat, a.year, a.radius, a.out)
    print(json.dumps(s, indent=2))

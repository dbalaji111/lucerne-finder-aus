"""Chickpea identifier prototype: features, a knowledge-based score (v0) and a trainable model.

Works on any season year Y (winter crop Apr-Dec of Y) and on any array of Sentinel-2 surface reflectance
shaped (pixels, scenes, bands) with bands BANDS and an SCL cloud mask, so the same code serves the sample
boxes (crops/data/s2), the live paddock identifier (identify.py) and, later, labelled training points.

v0 is NOT trained on chickpea labels (none are available yet). It encodes published agronomy:
  - chickpea is a winter crop (peak May-Nov) and does not flower yellow (that is canola);
  - in the northern grains region it is mostly sown on wide rows and later than wheat, so its canopy
    stays more open: lower peak NDVI, lower canopy water (LSWI), later green-up;
  - it is grown mainly in northern NSW, the Darling Downs and Central Queensland (regional prior).
Expected false positives: thin or drought-stressed cereals, other open-canopy crops (faba, lupin),
and soil effects. Expected false negatives: dense irrigated or narrow-row chickpea.
"""
import os

import numpy as np
import pandas as pd

BANDS = ("blue", "green", "red", "rededge1", "nir", "swir16")
CLEAR = (4, 5, 6)

# Main chickpea regions (lon_min, lat_min, lon_max, lat_max), from pulses/regions.py
CHICKPEA_REGIONS = {
    "nsw_north_west": (148.5, -31.8, 150.8, -28.8),
    "qld_darling_downs": (150.0, -28.6, 152.0, -26.8),
    "qld_central_highlands": (147.5, -24.2, 149.5, -22.5),
}
OUTSIDE_PRIOR = 0.15     # chickpea is grown elsewhere (Vic, SA) but in small areas

# v0 parameters (membership ramps). Change here, not in the code below.
V0 = dict(
    canola_yellow=0.11,              # crops/02: green + red - 2*blue while NDVI > 0.55, Jul-Sep
    peak_ok=(0.50, 0.60),            # below 0.5 not a crop; ramps up to 0.6
    peak_open=(0.80, 0.90),          # full score at <= 0.80, zero at >= 0.90 (closed cereal canopy)
    lswi_open=(0.30, 0.45),          # canopy water at peak: full at <= 0.30, zero at >= 0.45
    greenup_late=(70, 110),          # days after 1 Apr when NDVI first reaches 0.4: zero <= 70, full >= 110
    weights=dict(canopy=0.5, water=0.3, timing=0.2),
    threshold=0.5,
)


def season_bins(year):
    return np.arange(np.datetime64(f"{year}-04-01"), np.datetime64(f"{year + 1}-01-01"), np.timedelta64(10, "D"))


def in_region(lon, lat):
    lon, lat = np.asarray(lon), np.asarray(lat)
    hit = np.zeros(lon.shape, bool); name = np.full(lon.shape, "", object)
    for k, (x0, y0, x1, y1) in CHICKPEA_REGIONS.items():
        m = (lon >= x0) & (lon <= x1) & (lat >= y0) & (lat <= y1)
        hit |= m; name[m] = k
    return hit, name


def _composite(v, dates, bins, fill=True):
    out = np.full((v.shape[0], len(bins)), np.nan, np.float32)
    step = np.timedelta64(10, "D")
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        for j, b in enumerate(bins):
            m = (dates >= b) & (dates < b + step)
            if m.any():
                out[:, j] = np.nanmedian(v[:, m], axis=1)
    ok = np.isfinite(out).mean(1) >= 0.4
    if fill:
        x = np.arange(len(bins))
        for i in np.flatnonzero(ok):
            f = np.isfinite(out[i]); out[i] = np.interp(x, x[f], out[i, f])
    return out, ok


def features(refl, scl, dates, year, lon, lat):
    """Per-pixel features for winter season `year`.

    refl: (pixels, scenes, 6) reflectance 0-1 (float) or x10000 (uint16); scl: (pixels, scenes); dates: datetime64.
    Returns (DataFrame of features, dict of 10-day curves).
    """
    r = refl.astype(np.float32)
    if np.nanmax(r) > 2:
        r = r / 10000
    dates = np.asarray(dates).astype("datetime64[D]")
    keep = (dates >= np.datetime64(f"{year}-04-01")) & (dates < np.datetime64(f"{year + 1}-01-01"))
    r, scl, dates = r[:, keep], scl[:, keep], dates[keep]
    clear = np.isin(scl, CLEAR) & (r.min(2) > 0)
    r[~clear] = np.nan
    B = {b: r[:, :, i] for i, b in enumerate(BANDS)}
    with np.errstate(all="ignore"):
        idx = {"ndvi": (B["nir"] - B["red"]) / (B["nir"] + B["red"]),
               "ndre": (B["nir"] - B["rededge1"]) / (B["nir"] + B["rededge1"]),
               "lswi": (B["nir"] - B["swir16"]) / (B["nir"] + B["swir16"])}
    bins = season_bins(year)
    curves = {}
    for k, v in idx.items():
        curves[k], ok = _composite(v, dates, bins)
        if k == "ndvi":
            ok_px = ok
    nd = curves["ndvi"]
    W = np.flatnonzero((bins >= np.datetime64(f"{year}-05-15")) & (bins < np.datetime64(f"{year}-11-15")))
    pk = W[0] + np.nan_to_num(nd[:, W], nan=-1).argmax(1)
    a = np.arange(len(nd))
    up = np.full(len(nd), -1); down = np.full(len(nd), -1)
    for k, p in enumerate(pk):
        b = np.flatnonzero(nd[k, :p + 1] < 0.4); up[k] = b[-1] + 1 if len(b) else -1
        f = np.flatnonzero(nd[k, p:] < 0.4); down[k] = p + f[0] if len(f) else -1
    # canola yellowness (scene level, Jul-Sep, green canopy only)
    fw = (dates >= np.datetime64(f"{year}-07-01")) & (dates < np.datetime64(f"{year}-10-01"))
    yel = np.where(idx["ndvi"][:, fw] > 0.55, (B["green"] + B["red"] - 2 * B["blue"])[:, fw], np.nan)
    with np.errstate(all="ignore"):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            yellow = np.nanmax(yel, 1) if fw.any() else np.full(len(nd), np.nan)
    reg, reg_name = in_region(lon, lat)
    F = pd.DataFrame({
        "lon": lon, "lat": lat, "enough_clear": ok_px, "n_clear": clear.sum(1),
        "peak_ndvi": nd[a, pk], "peak_day": (pk * 10).astype(int),
        "greenup_day": np.where(up >= 0, up * 10, -999), "senesce_day": np.where(down >= 0, down * 10, -999),
        "ndre_at_peak": curves["ndre"][a, pk], "lswi_at_peak": curves["lswi"][a, pk],
        "yellowness": yellow, "chickpea_region": reg, "region_name": reg_name,
    })
    F["green_days"] = np.where((F.greenup_day >= 0) & (F.senesce_day >= 0), F.senesce_day - F.greenup_day, -999)
    return F, curves


def _ramp(x, lo, hi, rising=True):
    """0 at lo, 1 at hi (rising) or 1 at lo, 0 at hi (falling); clipped."""
    t = np.clip((np.asarray(x, float) - lo) / (hi - lo), 0, 1)
    return t if rising else 1 - t


def score_v0(F, p=V0):
    """Knowledge-based chickpea-candidate score in [0, 1] with its parts, and a yes/no flag."""
    S = pd.DataFrame(index=F.index)
    S["winter_crop"] = F.enough_clear & (F.peak_ndvi >= p["peak_ok"][0]) & (F.greenup_day >= 0) & (F.senesce_day >= 0)
    S["not_canola"] = ~(F.yellowness >= p["canola_yellow"])
    S["canopy"] = _ramp(F.peak_ndvi, *p["peak_ok"]) * _ramp(F.peak_ndvi, *p["peak_open"], rising=False)
    S["water"] = _ramp(F.lswi_at_peak, *p["lswi_open"], rising=False)
    S["timing"] = _ramp(F.greenup_day, *p["greenup_late"])
    S["region_prior"] = np.where(F.chickpea_region, 1.0, OUTSIDE_PRIOR)
    w = p["weights"]
    S["evidence"] = w["canopy"] * S.canopy + w["water"] * S.water + w["timing"] * S.timing
    S["score"] = (S.winter_crop & S.not_canola) * S.region_prior * S.evidence
    S["chickpea_candidate"] = S.score >= p["threshold"]
    return S


# ---------------- trainable model (for when labels exist) ----------------

FEATURES = ["peak_ndvi", "peak_day", "greenup_day", "senesce_day", "green_days", "ndre_at_peak", "lswi_at_peak", "yellowness"]


def design_matrix(F, curves):
    """Scalar features + the three 10-day curves, as one numeric matrix."""
    parts = [F[FEATURES].fillna(-1).values] + [curves[k] for k in ("ndvi", "ndre", "lswi")]
    return np.nan_to_num(np.hstack(parts), nan=-1)


def train(X, y, groups, seed=0):
    """Random forest with leave-one-group-out validation (group = area or paddock cluster).

    Returns (model fitted on all data, DataFrame of per-group scores)."""
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.metrics import f1_score, precision_score, recall_score
    from sklearn.model_selection import LeaveOneGroupOut
    rows = []
    for tr, te in LeaveOneGroupOut().split(X, y, groups):
        if len(set(y[tr])) < 2:
            continue
        m = RandomForestClassifier(300, min_samples_leaf=5, n_jobs=-1, random_state=seed, class_weight="balanced").fit(X[tr], y[tr])
        pr = m.predict(X[te])
        rows.append(dict(held_out=groups[te][0], n=len(te), chickpea_share=float(y[te].mean()),
                         precision=precision_score(y[te], pr, zero_division=0), recall=recall_score(y[te], pr, zero_division=0),
                         f1=f1_score(y[te], pr, zero_division=0)))
    model = RandomForestClassifier(300, min_samples_leaf=5, n_jobs=-1, random_state=seed, class_weight="balanced").fit(X, y)
    return model, pd.DataFrame(rows)


def load_labels(path=os.path.join(os.path.dirname(os.path.abspath(__file__)), "labels")):
    """Chickpea labels: CSV/parquet files with lon, lat, year, chickpea (1/0). None if there are none yet."""
    import glob
    fs = glob.glob(os.path.join(path, "*.csv")) + glob.glob(os.path.join(path, "*.parquet"))
    if not fs:
        return None
    return pd.concat([pd.read_parquet(f) if f.endswith(".parquet") else pd.read_csv(f) for f in fs], ignore_index=True)

"""Shared helpers for the crop notebooks (crops/notebooks/*.ipynb).

Loads the multi-band boxes written by crops/s2multi.py, computes spectral indices, builds 10-day
median composites with linear gap filling, and passes per-pixel results from one notebook to the
next through small CSV "layers" in crops/outputs/.

No crop labels are used. Every class produced here is a rule- or cluster-based candidate.
"""
import glob
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "s2")
OUT = os.path.join(HERE, "outputs")
LABELS = os.path.join(HERE, "data", "labels")
os.makedirs(OUT, exist_ok=True)

BIN0, BIN1 = np.datetime64("2025-07-01"), np.datetime64("2027-01-01")
STEP = np.timedelta64(10, "D")
BINS = np.arange(BIN0, BIN1, STEP)          # 10-day bins, Jul 2025 to Dec 2026
CLEAR = (4, 5, 6)                            # SCL vegetation, bare soil, water

# Windows used by several notebooks (inclusive start, exclusive end)
SUMMER = ("2025-11-15", "2026-05-01")        # 2025/26 summer crops at their peak
WINTER = ("2026-05-15", "2026-11-15")        # 2026 winter crops at their peak

REGION = {  # broad production region of each box, used to group results
    "sa": "South (SA, Vic)", "vic": "South (SA, Vic)", "wa": "West (WA)",
    "nsw": "North (NSW, Qld)", "qld": "North (NSW, Qld)"}


def boxes():
    return sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(DATA, "*.npz")))


def region_of(name):
    st = name.split("_")[1]
    if name.startswith(("rice", "canola_nsw_riverina")):
        return "Riverina (NSW)"
    if name.startswith("sugarcane"):
        return "Coastal Qld"
    return REGION[st]


class Box:
    """One 6 x 6 km sample box. Reflectance is (pixels, scenes, bands), float32, NaN where not clear."""

    def __init__(self, name):
        d = np.load(os.path.join(DATA, f"{name}.npz"))
        self.name, self.region = name, region_of(name)
        self.bands = list(d["bands"])
        self.dates = d["dates"].astype("datetime64[D]")
        r = d["refl"].astype(np.float32) / 10000
        clear = np.isin(d["scl"], CLEAR) & (r.min(2) > 0)
        r[~clear] = np.nan
        self.refl, self.clear = r, clear
        self.lon, self.lat, self.wc = d["lon"], d["lat"], d["wc"]
        self.center, self.tile = d["center"], str(d["tile"])
        self.crop = self.wc == 40                      # WorldCover 2021 cropland

    def band(self, b):
        return self.refl[:, :, self.bands.index(b)]

    def index(self, kind):
        B = self.band
        with np.errstate(all="ignore"):
            if kind == "ndvi":
                return (B("nir") - B("red")) / (B("nir") + B("red"))
            if kind == "ndre":
                return (B("nir") - B("rededge1")) / (B("nir") + B("rededge1"))
            if kind == "ndyi":   # yellowness of flowering canola (d'Andrimont et al. 2020)
                return (B("green") - B("blue")) / (B("green") + B("blue"))
            if kind == "mndwi":  # open water
                return (B("green") - B("swir16")) / (B("green") + B("swir16"))
            if kind == "lswi":   # water in soil and canopy
                return (B("nir") - B("swir16")) / (B("nir") + B("swir16"))
            if kind == "evi":
                return 2.5 * (B("nir") - B("red")) / (B("nir") + 6 * B("red") - 7.5 * B("blue") + 1)
        raise ValueError(kind)

    def composite(self, kind, fill=True, min_clear=0.4):
        """10-day medians over BINS. Returns (array, ok) where ok marks pixels with enough clear bins."""
        v = self.index(kind)
        out = np.full((v.shape[0], len(BINS)), np.nan, np.float32)
        for j, b in enumerate(BINS):
            m = (self.dates >= b) & (self.dates < b + STEP)
            if m.any():
                with np.errstate(all="ignore"):
                    import warnings
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore", RuntimeWarning)
                        out[:, j] = np.nanmedian(v[:, m], axis=1)
        ok = np.isfinite(out).mean(1) >= min_clear
        if fill:
            x = np.arange(len(BINS))
            for i in np.flatnonzero(ok):
                f = np.isfinite(out[i])
                out[i] = np.interp(x, x[f], out[i, f])
        return out, ok


def window(start, end):
    """Boolean mask over BINS for a date window."""
    return (BINS >= np.datetime64(start)) & (BINS < np.datetime64(end))


def bin_dates():
    return (BINS + np.timedelta64(5, "D")).astype("datetime64[D]").astype(object)


# ---------- layers: per-pixel results shared between notebooks ----------

def save_layer(step, df):
    df.to_csv(os.path.join(OUT, f"layer_{step}.csv.gz"), index=False)


def load_layer(step):
    return pd.read_csv(os.path.join(OUT, f"layer_{step}.csv.gz"))


def labels():
    """Crop labels if any have been added (crops/data/labels/*.csv or *.parquet with lon, lat, crop, year).

    Labels must come with imagery of the SAME season: crops rotate every year, so 2018-2023 WorldCereal
    labels need their own extraction (point s2multi.py at those years), not the 2025/26 boxes here.
    """
    fs = glob.glob(os.path.join(LABELS, "*.csv")) + glob.glob(os.path.join(LABELS, "*.parquet"))
    if not fs:
        return None
    return pd.concat([pd.read_parquet(f) if f.endswith(".parquet") else pd.read_csv(f) for f in fs])


def otsu(x, bins=128):
    """Threshold that best splits a 1-D sample into two groups (Otsu's method)."""
    x = x[np.isfinite(x)]
    h, e = np.histogram(x, bins)
    c = (e[:-1] + e[1:]) / 2
    w0 = np.cumsum(h); w1 = w0[-1] - w0
    m0 = np.cumsum(h * c) / np.maximum(w0, 1)
    m1 = (np.sum(h * c) - np.cumsum(h * c)) / np.maximum(w1, 1)
    return float(c[np.argmax(w0 * w1 * (m0 - m1) ** 2)])


# ---------- cached composites, so each notebook does not rebuild them ----------
_CACHE = os.path.join(HERE, "data", "cache")


def curve(name, kind="ndvi", fill=True):
    """Cached Box(name).composite(kind). Returns (array, ok)."""
    os.makedirs(_CACHE, exist_ok=True)
    p = os.path.join(_CACHE, f"{name}_{kind}_{int(fill)}.npz")
    src = os.path.join(DATA, f"{name}.npz")
    if os.path.exists(p) and os.path.getmtime(p) > os.path.getmtime(src):
        d = np.load(p)
        return d["a"], d["ok"]
    a, ok = Box(name).composite(kind, fill=fill, min_clear=0.4 if fill else 0)
    np.savez_compressed(p, a=a, ok=ok)
    return a, ok


def meta(name):
    """Pixel table (no reflectance) for a box: lon, lat, WorldCover class, cropland flag."""
    d = np.load(os.path.join(DATA, f"{name}.npz"))
    return pd.DataFrame({"box": name, "region": region_of(name), "pix": np.arange(len(d["lon"])),
                         "lon": d["lon"], "lat": d["lat"], "wc": d["wc"], "cropland": d["wc"] == 40})


def first_cross(c, thr, start, end, rising=True):
    """Index of first bin in [start, end) where curve crosses thr (rising) / last bin above thr (falling)."""
    w = np.flatnonzero(window(start, end))
    seg = c[:, w] >= thr
    if rising:
        i = np.where(seg.any(1), seg.argmax(1), -1)
    else:
        i = np.where(seg.any(1), seg.shape[1] - 1 - seg[:, ::-1].argmax(1), -1)
    return np.where(i >= 0, w[0] + i, -1)


def bin_day(i):
    """Bin index -> datetime64[D] at bin centre (NaT for -1)."""
    i = np.asarray(i)
    out = (BINS[np.clip(i, 0, len(BINS) - 1)] + np.timedelta64(5, "D")).astype("datetime64[D]")
    return np.where(i >= 0, out, np.datetime64("NaT"))


def season_edges(c, pk, thr=0.4):
    """Walk back and forward from each pixel's peak bin `pk`: (first bin of the run >= thr, first bin after the peak < thr).
    -1 where the curve never crosses thr on that side."""
    up = np.full(len(c), -1); down = np.full(len(c), -1)
    for k, p in enumerate(pk):
        row = c[k]
        b = np.flatnonzero(row[:p + 1] < thr)
        up[k] = b[-1] + 1 if len(b) else -1
        f = np.flatnonzero(row[p:] < thr)
        down[k] = p + f[0] if len(f) else -1
    return up, down

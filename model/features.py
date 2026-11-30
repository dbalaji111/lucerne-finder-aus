"""Per-pixel time-series features. This is the reference implementation; the browser app
(paddock_crop_finder.html, function featureVector) must reproduce it exactly (checked by a parity test).

Inputs per pixel: NDVI and NDRE for each scene (NaN = not clear), SCL water flag per scene,
scene dates, and the 12-month window [start, end). Months are calendar months (southern hemisphere);
for the northern hemisphere they are shifted by 6 months.
"""
import datetime as dt
import numpy as np

DAY = 86400
GREEN_MONTHS = (12, 1, 2, 3)
CUT_MONTHS = (9, 10, 11, 12, 1, 2, 3, 4)
CUT_DROP, CUT_REGROW, CUT_MIN = 0.12, 0.06, 0.45
MIN_OBS = 8

NAMES = ([f"ndvi_m{m:02d}" for m in range(1, 13)] + [f"ndre_m{m:02d}" for m in range(1, 13)] +
         ["ndvi_p10", "ndvi_p50", "ndvi_p90", "ndvi_amp", "ndre_p50", "ndre_p90",
          "green_share", "n_cuts", "max_drop", "peak_sin", "peak_cos",
          "d_aug_jul", "d_sep_aug", "d_oct_sep", "d_nov_oct", "d_dec_nov", "water_frac"])


def _ts(s):
    return dt.datetime.fromisoformat(s[:10]).replace(tzinfo=dt.timezone.utc).timestamp()


def dekads(start, end):
    """[(start_ts, end_ts, mid_ts)] 10-day bins from window start (last bin may be shorter)."""
    s, e, out = _ts(start), _ts(end), []
    while s < e:
        n = min(s + 10 * DAY, e)
        out.append((s, n, (s + n) / 2)); s = n
    return out


def month_of(ts, shift=0):
    return (dt.datetime.fromtimestamp(ts, dt.timezone.utc).month - 1 + shift) % 12 + 1


def _quant(sorted_vals, counts, q):
    """Nearest-rank quantile identical to the JS version: index = round(q*(n-1)), halves rounded up."""
    idx = np.floor(q * (counts - 1) + 0.5).astype(int)
    idx = np.clip(idx, 0, np.maximum(counts - 1, 0))
    return np.take_along_axis(sorted_vals, idx[:, None], 1)[:, 0]


def _dekad_series(v, scene_dek, nd):
    """Median per dekad, then linear gap filling (edges: nearest valid). v: (n_pix, n_scenes)."""
    P = v.shape[0]
    D = np.full((P, nd), np.nan, np.float64)
    for k in range(nd):
        cols = np.flatnonzero(scene_dek == k)
        if len(cols):
            with np.errstate(all="ignore"):
                import warnings
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    D[:, k] = np.nanmedian(v[:, cols], axis=1)
    valid = np.isfinite(D)
    idx = np.arange(nd)
    prev = np.where(valid, idx, -1); prev = np.maximum.accumulate(prev, axis=1)
    nxt = np.where(valid, idx, nd); nxt = np.minimum.accumulate(nxt[:, ::-1], axis=1)[:, ::-1]
    has_p, has_n = prev >= 0, nxt < nd
    pv = np.take_along_axis(D, np.clip(prev, 0, nd - 1), 1)
    nv = np.take_along_axis(D, np.clip(nxt, 0, nd - 1), 1)
    w = np.where(has_p & has_n & (nxt != prev), (idx - prev) / np.maximum(nxt - prev, 1), 0.0)
    fill = np.where(has_p & has_n, pv + (nv - pv) * w, np.where(has_p, pv, nv))
    return np.where(valid, D, fill)


def compute(ndvi, ndre, water, dates, start, end, lat=-35.0):
    """Return (X, n_obs). ndvi/ndre: (n_pix, n_scenes) float; water: bool (n_pix, n_scenes); dates: ISO strings."""
    shift = 6 if lat > 0 else 0
    ndvi = np.asarray(ndvi, np.float64); ndre = np.asarray(ndre, np.float64)
    dek = dekads(start, end); nd = len(dek)
    t = np.array([_ts(d) + 12 * 3600 for d in dates])     # scene time ~ midday UTC is irrelevant: binned by day
    t0 = dek[0][0]
    scene_dek = np.clip(((t - t0) // (10 * DAY)).astype(int), 0, nd - 1)
    scene_mon = np.array([month_of(x, shift) for x in t])
    dek_mon = np.array([month_of(d[2], shift) for d in dek])

    n_obs = np.isfinite(ndvi).sum(1)
    Dv = _dekad_series(ndvi, scene_dek, nd)
    Dr = _dekad_series(ndre, scene_dek, nd)
    P = ndvi.shape[0]
    F = {}
    for m in range(1, 13):
        cols = dek_mon == m
        F[f"ndvi_m{m:02d}"] = Dv[:, cols].mean(1)
        F[f"ndre_m{m:02d}"] = Dr[:, cols].mean(1)
    sv = np.sort(np.where(np.isfinite(ndvi), ndvi, np.inf), 1)
    F["ndvi_p10"] = _quant(sv, n_obs, .1); F["ndvi_p50"] = _quant(sv, n_obs, .5); F["ndvi_p90"] = _quant(sv, n_obs, .9)
    F["ndvi_amp"] = F["ndvi_p90"] - F["ndvi_p10"]
    nre = np.isfinite(ndre).sum(1)
    sr = np.sort(np.where(np.isfinite(ndre), ndre, np.inf), 1)
    F["ndre_p50"] = _quant(sr, nre, .5); F["ndre_p90"] = _quant(sr, nre, .9)
    gm = np.isin(scene_mon, GREEN_MONTHS)
    gobs = np.isfinite(ndvi[:, gm]).sum(1)
    F["green_share"] = np.where(gobs > 0, (ndvi[:, gm] > 0.5).sum(1) / np.maximum(gobs, 1), 0.0)
    cuts = np.zeros(P)
    for i in range(2, nd - 2):
        if dek_mon[i] not in CUT_MONTHS:
            continue
        cur = Dv[:, i]; peak = np.maximum(Dv[:, i - 1], Dv[:, i - 2]); after = np.maximum(Dv[:, i + 1], Dv[:, i + 2])
        cuts += ((cur <= Dv[:, i - 1]) & (cur < Dv[:, i + 1]) & (peak - cur >= CUT_DROP) &
                 (peak >= CUT_MIN) & (after - cur >= CUT_REGROW))
    F["n_cuts"] = cuts
    F["max_drop"] = np.max(Dv[:, :-1] - Dv[:, 1:], axis=1)
    pk = np.argmax(Dv, axis=1)
    ang = 2 * np.pi * (dek_mon[pk] - 0.5) / 12
    F["peak_sin"], F["peak_cos"] = np.sin(ang), np.cos(ang)
    for a, b, name in ((8, 7, "d_aug_jul"), (9, 8, "d_sep_aug"), (10, 9, "d_oct_sep"), (11, 10, "d_nov_oct"), (12, 11, "d_dec_nov")):
        F[name] = F[f"ndvi_m{a:02d}"] - F[f"ndvi_m{b:02d}"]
    vw = np.asarray(water) & np.isfinite(ndvi)
    F["water_frac"] = vw.sum(1) / np.maximum(n_obs, 1)
    X = np.stack([F[n] for n in NAMES], 1)
    X[n_obs < MIN_OBS] = np.nan
    return X.astype(np.float32), n_obs

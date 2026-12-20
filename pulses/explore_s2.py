"""First look at 2026 winter-crop NDVI curves in pulse districts (no labels yet).

For WorldCover cropland pixels in each box: 10-day median NDVI from April to December, gaps filled
linearly, then k-means (k=5) per state group. Writes a figure of cluster-mean curves and a CSV of
cluster shares. Clusters are candidate crop groups to check against labels later, not crop types.

Usage: python pulses/explore_s2.py <out_dir>
"""
import glob
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.cluster import KMeans  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
START, END = np.datetime64("2026-04-01"), np.datetime64("2026-12-21")
BINS = np.arange(START, END, np.timedelta64(10, "D"))


def curves(path):
    d = np.load(path)
    crop = d["wc"] == 40
    ndvi = d["ndvi"][crop].astype(np.float32)
    t = d["dates"].astype("datetime64[D]")
    out = np.full((ndvi.shape[0], len(BINS)), np.nan, np.float32)
    for j, b in enumerate(BINS):
        m = (t >= b) & (t < b + np.timedelta64(10, "D"))
        if m.any():
            with np.errstate(all="ignore"):
                out[:, j] = np.nanmedian(ndvi[:, m], axis=1)
    ok = np.isfinite(out).sum(1) >= 0.45 * len(BINS)  # winter cloud leaves gaps of up to ~7 weeks
    out = out[ok]
    x = np.arange(len(BINS))
    for i in range(len(out)):  # linear gap fill
        f = np.isfinite(out[i])
        out[i] = np.interp(x, x[f], out[i, f])
    return out


def main(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    groups = {}
    for p in sorted(glob.glob(os.path.join(HERE, "data", "s2", "*.npz"))):
        name = os.path.basename(p)[:-4]
        g = "_".join(name.split("_")[:2])  # e.g. lentil_sa, chickpea_nsw
        c = curves(p)
        groups.setdefault(g, []).append((name, c))
    rows = []
    fig, axes = plt.subplots(1, len(groups), figsize=(5 * len(groups), 4), sharey=True, squeeze=False)
    for ax, (g, parts) in zip(axes[0], sorted(groups.items())):
        X = np.vstack([c for _, c in parts])
        km = KMeans(5, n_init=10, random_state=0).fit(X)
        order = np.argsort(km.cluster_centers_.max(1))[::-1]
        start = 0
        for name, c in parts:
            lab = km.labels_[start:start + len(c)]; start += len(c)
            for k in range(5):
                rows.append({"group": g, "box": name, "cluster": int(np.where(order == k)[0][0]) + 1,
                             "share": round(float((lab == k).mean()), 3)})
        for rank, k in enumerate(order, 1):
            share = (km.labels_ == k).mean()
            ax.plot(BINS.astype("datetime64[D]").astype(object), km.cluster_centers_[k], lw=2,
                    label=f"cluster {rank} ({share:.0%})")
        ax.set_title(f"{g}: {len(X):,} cropland pixels")
        ax.set_ylabel("NDVI"); ax.legend(fontsize=8); ax.grid(alpha=.3)
        ax.tick_params(axis="x", rotation=45)
    fig.suptitle("2026 cropland NDVI curves, k-means clusters (unlabelled)")
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "s2_2026_clusters.png"), dpi=110)
    pd.DataFrame(rows).to_csv(os.path.join(out_dir, "s2_2026_cluster_shares.csv"), index=False)
    print("saved to", out_dir)



def winter_crop_share(out_csv):
    """Share of cropland pixels with a winter crop: peak NDVI >= 0.5 between June and October."""
    rows = []
    jun_oct = (BINS >= np.datetime64("2026-06-01")) & (BINS < np.datetime64("2026-11-01"))
    for p in sorted(glob.glob(os.path.join(HERE, "data", "s2", "*.npz"))):
        c = curves(p)
        peak = c[:, jun_oct].max(1)
        rows.append({"box": os.path.basename(p)[:-4], "cropland_pixels": len(c),
                     "winter_crop_share": round(float((peak >= 0.5).mean()), 3),
                     "median_peak_ndvi": round(float(np.median(peak)), 3)})
    pd.DataFrame(rows).to_csv(out_csv, index=False)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "outputs"))
    print(winter_crop_share(os.path.join(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "outputs"), "s2_2026_winter_crop_share.csv")).to_string(index=False))

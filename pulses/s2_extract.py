"""Sentinel-2 NDVI/NDRE time series for cropland samples in pulse-growing districts.

Reuses the lucerne pipeline (model/s2lib.py, model/extract.py). For each 6 x 6 km box it samples up to
12,000 pixels at 20 m, keeps every clear scene of the season and records the ESA WorldCover 2021 class
(40 = cropland). No crop labels yet: these series are for exploring crop-type separation and, once
labels exist, for training.

Usage: python pulses/s2_extract.py [box-name-prefix ...]
Output: pulses/data/s2/<box>.npz (git-ignored)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "model"))
import extract  # noqa: E402

extract.OUT = os.path.join(HERE, "data", "s2")
os.makedirs(extract.OUT, exist_ok=True)

SEASON = ("2026-01-01", "2027-01-01")  # imagery up to the latest scene available
# Box centres are in crop-dense parts of each district (chosen by hand; no ground truth).
BOXES = {
    "lentil_sa_yorke_maitland": (137.67, -34.37),
    "lentil_sa_midnorth_blyth": (138.00, -33.85),
    "lentil_vic_wimmera_horsham": (142.20, -36.60),
    "lentil_vic_wimmera_nhill": (141.65, -36.33),
    "chickpea_nsw_moree": (149.85, -29.47),
    "chickpea_nsw_narrabri": (149.60, -30.30),
    "chickpea_nsw_liverpool_plains": (150.10, -31.15),
    "chickpea_qld_darling_downs": (151.406, -27.219),  # densest WorldCover cropland window; hand-picked boxes were grassland or trees
}


def plan():
    return [dict(name=n, kind="belt", tile=extract.tile_of(lon, lat), start=SEASON[0], end=SEASON[1],
                 center=(lon, lat), half=3000) for n, (lon, lat) in BOXES.items()]


if __name__ == "__main__":
    only = sys.argv[1:]
    for b in plan():
        if only and not any(b["name"].startswith(o) for o in only):
            continue
        try:
            print(extract.run_box(b), flush=True)
        except Exception as e:
            print(f"{b['name']}: FAILED {type(e).__name__}: {e}", flush=True)

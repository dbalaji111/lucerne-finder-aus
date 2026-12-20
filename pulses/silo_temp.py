"""Monthly frost and heat indicators per pulse region from SILO daily temperature.

Source: SILO, Queensland Government, CC BY 4.0 (AWS open data, one ~420 MB file per year and variable).
For each region, month and year: mean daily max/min temperature (area mean), and the mean number of
days per grid cell with min <= 0 C, min <= 2 C (frost risk at canopy level), max >= 30 C, max >= 35 C.

Usage: python pulses/silo_temp.py 2000 2026 <cache_dir>
Writes pulses/data/silo_monthly_temp_by_region.csv
"""
import os
import sys
import urllib.request

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, os.path.dirname(__file__))
from regions import REGIONS  # noqa: E402

URL = "https://s3-ap-southeast-2.amazonaws.com/silo-open-data/Official/annual/{v}/{y}.{v}.nc"
OUT = os.path.join(os.path.dirname(__file__), "data", "silo_monthly_temp_by_region.csv")
THRESH = {"min_temp": [("frost0_days", "le", 0.0), ("frost2_days", "le", 2.0)],
          "max_temp": [("heat30_days", "ge", 30.0), ("heat35_days", "ge", 35.0)]}


def box(da, b):
    x0, y0, x1, y1 = b
    lat = da["lat"].values
    return da.sel(lon=slice(x0, x1), lat=slice(y0, y1) if lat[0] < lat[-1] else slice(y1, y0))


def one(path, var, year):
    ds = xr.open_dataset(path)
    rows = []
    for name, b in REGIONS.items():
        s = box(ds[var], b).load()
        valid = s.notnull()
        month = s["time"].dt.month
        mean = s.mean(dim=("lat", "lon"), skipna=True).groupby(month).mean()
        r = {m: {"region": name, "year": year, "month": int(m), f"mean_{var}": round(float(v), 2)}
             for m, v in zip(mean["month"].values, mean.values)}
        for col, op, t in THRESH[var]:
            hit = (s <= t) if op == "le" else (s >= t)
            # days per grid cell = hits summed over the month / number of valid cells
            n = hit.where(valid).groupby(month).sum(dim=("time", "lat", "lon"))
            cells = valid.isel(time=0).sum().item()
            for m, v in zip(n["month"].values, n.values):
                r[int(m)][col] = round(float(v) / max(cells, 1), 2)
        rows += list(r.values())
    ds.close()
    return rows


def main(y0, y1, cache):
    os.makedirs(cache, exist_ok=True)
    parts = {}
    for y in range(y0, y1 + 1):
        for var in ("min_temp", "max_temp"):
            p = os.path.join(cache, f"{y}.{var}.nc")
            urllib.request.urlretrieve(URL.format(v=var, y=y), p)
            parts.setdefault(var, []).extend(one(p, var, y))
            os.remove(p)
        print(y, "done", flush=True)
        # write progress so a stopped run keeps its results
        a = pd.DataFrame(parts["min_temp"]); b = pd.DataFrame(parts["max_temp"])
        df = a.merge(b, on=["region", "year", "month"], how="outer").sort_values(["region", "year", "month"])
        df.to_csv(OUT, index=False)
    print("wrote", OUT)


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3])

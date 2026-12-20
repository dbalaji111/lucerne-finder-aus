"""Monthly rainfall per pulse region from SILO gridded data (AWS open data).

Source: SILO, Queensland Government, CC BY 4.0.
https://s3-ap-southeast-2.amazonaws.com/silo-open-data/Official/annual/monthly_rain/<year>.monthly_rain.nc

Usage: python pulses/silo_rain.py 1990 2026 <cache_dir>
Writes pulses/data/silo_monthly_rain_by_region.csv (region, year, month, rain_mm = area mean).
"""
import os
import sys
import urllib.request

import pandas as pd
import xarray as xr

sys.path.insert(0, os.path.dirname(__file__))
from regions import REGIONS  # noqa: E402

URL = "https://s3-ap-southeast-2.amazonaws.com/silo-open-data/Official/annual/monthly_rain/{y}.monthly_rain.nc"
OUT = os.path.join(os.path.dirname(__file__), "data", "silo_monthly_rain_by_region.csv")


def region_means(path):
    ds = xr.open_dataset(path)
    rows = []
    for name, (x0, y0, x1, y1) in REGIONS.items():
        lat = ds["lat"]
        sel = ds["monthly_rain"].sel(lon=slice(x0, x1), lat=slice(y0, y1) if lat[0] < lat[-1] else slice(y1, y0))
        m = sel.mean(dim=("lat", "lon"), skipna=True)
        for t, v in zip(pd.to_datetime(m["time"].values), m.values):
            rows.append({"region": name, "year": t.year, "month": t.month, "rain_mm": round(float(v), 1)})
    ds.close()
    return rows


def main(y_start, y_end, cache):
    os.makedirs(cache, exist_ok=True)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    rows = []
    for y in range(y_start, y_end + 1):
        p = os.path.join(cache, f"{y}.monthly_rain.nc")
        if not os.path.exists(p):
            urllib.request.urlretrieve(URL.format(y=y), p)
        rows += region_means(p)
        os.remove(p)  # keep disk use low
        print(y, "done", flush=True)
    df = pd.DataFrame(rows).sort_values(["region", "year", "month"])
    df.to_csv(OUT, index=False)
    print("wrote", OUT, len(df), "rows")


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3])

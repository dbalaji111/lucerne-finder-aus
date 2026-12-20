"""Season weather indicators per pulse region and year (winter-crop season), from the SILO CSVs.

Columns: sowing rain (Apr-Jun), in-crop rain (Jul-Oct), season rain (Apr-Oct), summer fallow rain
(previous Nov to Mar, stored soil water, important for northern chickpea), frost days (min <= 2 C,
Aug-Sep, flowering), heat days (max >= 30 C, Sep-Oct, flowering and pod fill).
Writes pulses/data/season_weather_by_region.csv
"""
import os
import pandas as pd

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
rain = pd.read_csv(os.path.join(D, "silo_monthly_rain_by_region.csv"))
temp = pd.read_csv(os.path.join(D, "silo_monthly_temp_by_region.csv"))


def rsum(df, months, shift_year=0):
    s = df[df.month.isin(months)].copy()
    s["season"] = s.year + shift_year
    return s.groupby(["region", "season"]).rain_mm.sum()


out = pd.DataFrame({
    "sowing_rain_mm": rsum(rain, [4, 5, 6]),
    "incrop_rain_mm": rsum(rain, [7, 8, 9, 10]),
    "season_rain_mm": rsum(rain, range(4, 11)),
    "fallow_rain_mm": rsum(rain, [11, 12], 1).add(rsum(rain, [1, 2, 3]), fill_value=None),
})
t = temp.rename(columns={"year": "season"})
out["frost2_days_aug_sep"] = t[t.month.isin([8, 9])].groupby(["region", "season"]).frost2_days.sum()
out["heat30_days_sep_oct"] = t[t.month.isin([9, 10])].groupby(["region", "season"]).heat30_days.sum()
out = out.reset_index().rename(columns={"season": "year"}).round(1)
out = out[out.year.between(1991, 2026)]
out.to_csv(os.path.join(D, "season_weather_by_region.csv"), index=False)
print(out[out.year == 2026].to_string(index=False))
print("\n2000-2025 mean:")
print(out[out.year.between(2000, 2025)].groupby("region").mean(numeric_only=True).drop(columns="year").round(0).to_string())

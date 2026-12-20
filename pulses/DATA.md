# Pulse supply project: data inventory

Status as of 20 Dec 2026. "Have" means the data is downloaded and processed in this repository.

| Dataset | What it gives | Source and licence | Status | File |
|---|---|---|---|---|
| SILO monthly rainfall, 1990–Nov 2026 | Area-mean rain per month for 6 pulse regions | SILO (Qld Govt), CC BY 4.0, AWS open data | **Have** | `data/silo_monthly_rain_by_region.csv` |
| SILO daily temperature, 2000–2026 | Monthly frost days (min ≤ 0 °C, ≤ 2 °C), heat days (max ≥ 30, ≥ 35 °C), mean max/min | SILO, CC BY 4.0, AWS open data | **Have** | `data/silo_monthly_temp_by_region.csv` |
| Sentinel-2 L2A, 2026 season | 20 m NDVI and NDRE time series, 12,000 pixels per 6 × 6 km box, 8 boxes (4 lentil, 4 chickpea districts) | Copernicus, free and open, AWS `sentinel-cogs` | **Have** (first look in `outputs/`) | `data/s2/*.npz` (not committed; rebuild with `s2_extract.py`) |
| Season weather indicators, 1991–2026 | Sowing, in-crop, season and summer-fallow rain; frost days Aug–Sep; heat days Sep–Oct | Derived from SILO | **Have** | `data/season_weather_by_region.csv` |
| ESA WorldCover 2021 | Cropland class per sampled pixel | ESA, CC BY 4.0, AWS | **Have** (inside each `.npz`) | — |
| ABARES Australian Crop Report history | Area, yield, production by state and crop since the 1990s | ABARES, CC BY 4.0 | **Blocked**: www.agriculture.gov.au not allowed in this environment | — |
| ABS crop area by SA2, and SA2/SA4 boundaries | Regional area for calibration; real region outlines to replace the boxes | ABS, CC BY 4.0 | **Blocked**: www.abs.gov.au, api.data.abs.gov.au | — |
| ESA WorldCereal 2021 maps | Winter-cereal mask, so non-cereal crops (pulses, canola) can be separated | ESA, CC BY 4.0, Zenodo | **Blocked**: zenodo.org | — |
| WorldCereal reference data (RDM): ABARES CLUM commodity polygons 2018–2023, ewocval 2021–22 | Crop-type labels (pulse / cereal / canola) for training | IIASA RDM API | **Blocked**: ewoc-rdm-api.iiasa.ac.at. No GitHub copy exists (checked Dec 2026: code search for the collection ids, WorldCereal repos, ewoc_rdm_demo_api, test parquet has only Africa). Run `pulses/fetch_worldcereal_aus.py` on a machine with normal internet | — |
| Pulse paddock labels | Ground truth to train a pulse classifier | Industry partners, DPIRD, Pulse Australia | **Missing**: no public source found | — |
| Pulse prices (chickpea, lentil cash) | Target for the price link | ABARES weekly/quarterly, Grain Central, GTA | **Blocked/paid** | — |
| India monsoon and Canada weather | Overseas demand and competitor supply | ERA5 (AWS open data) is reachable; IMD is not | **Not started** | — |

## Regions

`regions.py` defines six lon/lat boxes around the main chickpea (northern NSW, Darling Downs, Central Highlands),
lentil (SA Yorke/Mid North, Vic Wimmera/Mallee) and lupin (WA northern wheatbelt) districts. They are rough stand-ins
until ABS boundaries can be downloaded; they include some non-crop land.

## Rebuild

```bash
python pulses/silo_rain.py 1990 2026 <cache_dir>
python pulses/silo_temp.py 2000 2026 <cache_dir>
python pulses/season_weather.py
python pulses/s2_extract.py
python pulses/explore_s2.py pulses/outputs
```

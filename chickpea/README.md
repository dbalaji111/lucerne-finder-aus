# Chickpea identifier: prototype

Finds *chickpea-like* paddocks in Sentinel-2 imagery, with no chickpea labels yet. See `chickpea_prototype.ipynb`.

| File | What it does |
|---|---|
| `chickpea_lib.py` | Features (peak NDVI, green-up and senescence timing, canopy water, red-edge, canola yellowness), the knowledge-based **v0 score**, and a random-forest trainer tested by leaving out one area at a time |
| `identify.py` | Paddock identifier: `python chickpea/identify.py LON LAT [--year 2026]` fetches the season from AWS (~20 s) and writes a JSON verdict and a figure to `outputs/` |
| `make_notebook.py` | Builds and runs `chickpea_prototype.ipynb` |
| `labels/` | Put `lon, lat, year, chickpea` CSVs here to train and validate (not present yet) |

**v0 rules**
- **Gates:** a winter crop, and not canola.
- **Evidence:** open canopy (peak NDVI ≤ 0.80), low canopy water (LSWI ≤ 0.30) and late green-up, weighted 0.5 / 0.3 / 0.2.
- **Region:** the result is multiplied by a regional prior (1.0 in north-west NSW, the Darling Downs and Central Qld; 0.15 elsewhere).
- All parameters are in `chickpea_lib.V0`.

**Status: unvalidated.**
- The imagery rules also fire on thin cereals and lupins (about 45% of winter crops in the WA boxes) and on paddock edges.
- Inside the chickpea regions, the region prior does much of the identifying.
- Labels are the next step. See section 7 of the notebook.

# Export-crop classification from Sentinel-2 (first pass, no labels)

One notebook per crop or crop group for Australia's main export crops. Each notebook uses a rule or clustering
step that needs no labels. **Every class is an unvalidated candidate**: no accuracy can be stated until
labelled paddocks from the same season are added (`crops/data/labels/`, see `cropkit.labels()`).

| Notebook | Crops | Signal used |
|---|---|---|
| `00_data_overview` | all | 20 boxes, Jul 2025 – Dec 2026, 6 bands + cloud mask |
| `01_season_split` | all | winter / summer / double / year-round from NDVI peak timing |
| `02_canola` | canola | yellow flowering: green + red − 2·blue while canopy is green, Jul–Sep |
| `03_rice` | rice | open water (MNDWI > 0) before green-up, Oct–Jan |
| `04_cotton_sorghum` | cotton, sorghum | peak NDVI and days above 0.4 (irrigated cotton: ≥ 0.85, ≥ 100 days) |
| `05_sugarcane` | sugarcane | green most of the year, harvest dip and regrowth |
| `06_cereals_vs_pulses` | wheat, barley, oats, pulses | phenology and red-edge features, k-means per region (unnamed groups) |
| `07_wheat_barley_oats` | oats/hay, barley | hay cut (one-step NDVI drop), early ripening (not a barley map) |
| `08_pulse_types` | chickpea, lentil, faba, field pea, lupin | regional priors + cluster timing; labels needed |
| `09_combined_map` | all | winter and summer candidate classes per pixel, share tables, maps |

## Rebuild

```bash
python crops/s2multi.py          # ~15 min, writes crops/data/s2/*.npz (git-ignored)
python crops/make_notebooks.py   # writes the notebooks
python crops/run_notebooks.py    # executes them in order; figures and tables go to crops/outputs/
```

## Rules tried and dropped (documented in the notebooks)
- NDYI yellowness index for canola: 0.45–0.75 for every green crop here.
- Plain green + red brightness for canola: bright limestone soil between rows looked like flowers. October maxima were cereals ripening.
- LSWI + 0.05 ≥ EVI flooding rule for rice: it also fires on dry stubble.
- Early green-up for cotton: irrigated cotton at Wee Waa reaches NDVI 0.4 only in December.
- Two-group fit of senescence dates for barley: it found two groups in almost every box.
- Hay cut from single scenes: noisy scenes flagged up to 90% of a box.
- Box placement on WorldCover density for rice and cotton: it chose dryland, and then forest. Irrigated boxes now sit on cropland that was green in Jan–Mar 2026.

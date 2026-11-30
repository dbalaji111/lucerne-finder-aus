# Lucerne Finder

**Live dashboard:** open `index.html` through GitHub Pages (link in the repository description).

Lucerne Finder is a browser app. Enter coordinates, and it reads 12 months of Sentinel-2 imagery for that area, finds the paddocks, and scores each one for lucerne. It needs no installation or server. Imagery comes straight from the public Sentinel-2 archive on AWS (Element84 Earth Search).

## How to use
1. **Choose the area.** Enter `lat, lon`, or press **Pick** and click the map. Set the half-width (0.5–5 km).
2. **Choose the period.** Pick a 12-month window: the latest 12 months or a calendar year.
3. **Choose the paddocks:** auto-detected from imagery, OpenStreetMap farmland, or your own GeoJSON.
4. **Press Find crops** and wait 30–80 s. Magenta = lucerne. Click a paddock to see its NDVI history.

## Model
Gradient-boosted trees (scikit-learn `HistGradientBoostingClassifier`, 300 trees).
- **Training data:** 2025 Sentinel-2 time series for 104 industry-supplied lucerne paddocks in South Australia, plus unlabelled land around them and in cereal-belt districts.
- **Method:** positive–unlabelled learning on 41 calendar-based features.
- **Validation:** spatial cross-validation on 10 km blocks.
- **Label cleaning:** a two-round process set aside 22 paddocks whose 2025 curves did not look like lucerne.

| Test (held-out 10 km areas) | Model | Hand-made rules |
|---|---|---|
| Confident lucerne paddocks found | **89%** (95% CI 84–94%) | 60% |
| All 104 lucerne paddocks found | 70% | 51% |
| Cereal-belt cropland called lucerne | **0.4%** | 0% |
| Trees called lucerne | **2.6%** | 23% |
| WorldCereal 2021 cereal fields called lucerne | **0 of 15** | 0 of 15 |

Trained and validated in South Australia for 2025; treat other regions and years as indicative.

## Repository
| Path | What it is |
|---|---|
| `index.html` | The app, with the trained model embedded |
| `model/lucerne_model.json` | The trained model |
| `model/s2lib.py`, `model/extract.py` | Sentinel-2 extraction from the AWS archive |
| `model/features.py` | The 41 features (reference implementation; the app mirrors it exactly) |
| `model/train.py` | Training, validation, threshold choice and export |

The industry paddock boundaries used for training are confidential and **not** included.

Imagery: Copernicus Sentinel-2 (ESA). Land cover: ESA WorldCover 2021. Map tiles: Esri, © OpenStreetMap contributors.

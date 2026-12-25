"""Writes and runs chickpea/chickpea_prototype.ipynb.  Usage: python chickpea/make_notebook.py"""
import os
import nbformat as nbf
from nbclient import NotebookClient

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "chickpea_prototype.ipynb")

cells = [
("md", """# Chickpea identifier: prototype

**What this is.** A working prototype that finds *chickpea-like* paddocks in Sentinel-2 imagery. It has three parts:

1. **v0 score.** A knowledge-based chickpea-candidate score, built from published agronomy and fully explained below. It is **not trained on chickpea labels**, because none are available yet. It flags pixels that look like chickpea by those rules.
2. **Paddock identifier.** `identify.py` takes a longitude and latitude, fetches that paddock's season from the public AWS Sentinel-2 archive, and returns the score with a figure. It takes about 20 seconds per paddock.
3. **Trainable classifier.** A random forest on the same features plus the 10-day time series, tested by leaving out one area at a time. It is ready to train as soon as labelled chickpea and non-chickpea paddocks are added to `chickpea/labels/`.

**What it is not, yet.** It is not a validated chickpea map. Without labels there is no accuracy figure, and this notebook does not invent one. Section 5 shows plainly how much of the answer comes from the region rather than from the imagery.

**Data.** The 2026 winter season (April–December). Sample pixels come from the 19 crop boxes (`crops/s2multi.py`), and live pixels come from the identifier."""),
("code", """import sys, warnings
sys.path.insert(0, '../crops'); sys.path.insert(0, '.'); warnings.simplefilter('ignore')
import numpy as np, pandas as pd, matplotlib.pyplot as plt
import cropkit as ck, chickpea_lib as cl
pd.set_option('display.width', 160)
plt.rcParams.update({'figure.dpi': 100, 'axes.grid': True, 'grid.alpha': .3})
OUT = 'outputs'; import os; os.makedirs(OUT, exist_ok=True)"""),
("md", """## 1. The v0 rules and where they come from

| Part | Rule | Why (agronomy) | Weight |
|---|---|---|---|
| Gate: winter crop | peak NDVI ≥ 0.5 between 15 May and 15 Nov, with a clear green-up and senescence | Chickpea is a winter crop, sown in May–June and harvested in October–November | must pass |
| Gate: not canola | yellowness (green + red − 2 × blue, while NDVI > 0.55, Jul–Sep) < 0.11 | Canola flowers yellow; chickpea flowers are small, white to purple, and don't show (see crops notebook 02) | must pass |
| Canopy | full score at peak NDVI ≤ 0.80, falling to zero at ≥ 0.90; lower edge ramps from 0.5 to 0.6 | Northern chickpea is mostly sown on wide rows and its canopy stays more open than wheat or barley | 0.5 |
| Canopy water | full score at LSWI ≤ 0.30, falling to zero at ≥ 0.45 (at peak) | A more open canopy shows more soil, which lowers the shortwave-infrared water signal | 0.3 |
| Timing | zero if NDVI reaches 0.4 within 70 days of 1 Apr, full at ≥ 110 days | Chickpea is usually sown later than wheat and grows slowly early in the season | 0.2 |
| Region prior | 1.0 inside the main chickpea regions (north-west NSW, Darling Downs, Central Qld); 0.15 elsewhere | Most of Australia's chickpea is grown there | multiplies |

Score = gates × region prior × (0.5 × canopy + 0.3 × water + 0.2 × timing). A pixel is a **chickpea candidate** when the score is ≥ 0.5. All thresholds live in `chickpea_lib.V0`, so they are easy to change.

**Known weak points.**
- **Thin or drought-stressed cereals** also have open canopies. The 2026 northern season started with a dry fallow (`pulses/DATA.md`).
- **Other open-canopy crops** (faba bean, lupin) look similar.
- **Dense irrigated or narrow-row chickpea** fails the canopy rule.
- **Soil.** Dark northern clays and pale southern soils change the colour signals."""),
("code", """rows, PIX = [], {}
for n in ck.boxes():
    d = np.load(f'{ck.DATA}/{n}.npz'); crop = d['wc'] == 40
    F, C = cl.features(d['refl'][crop], d['scl'][crop], d['dates'], 2026, d['lon'][crop], d['lat'][crop])
    S = cl.score_v0(F); F['box'] = n; PIX[n] = (F, S, C)
    w = S.winter_crop & S.not_canola
    rows.append(dict(box=n, in_chickpea_region=bool(F.chickpea_region.iloc[0]), cropland_px=len(F),
                     winter_noncanola_share=w.mean(), candidate_share_of_cropland=S.chickpea_candidate.mean(),
                     candidate_share_of_winter=S.chickpea_candidate[w].mean() if w.any() else 0,
                     evidence_only_share_of_winter=(S.evidence[w] >= .5).mean() if w.any() else 0))
T = pd.DataFrame(rows).set_index('box').sort_values('candidate_share_of_cropland', ascending=False)
T.round(2)"""),
("md", """## 2. Results in the sample boxes

`candidate_share_of_winter` is the share of winter, non-canola crop pixels that the v0 score flags. In order:
- **Central Queensland (Emerald)** is highest. Chickpea is the main winter crop there.
- **Moree and the Liverpool Plains** come next.
- **Narrabri, Wee Waa and the Darling Downs** are lower: more of their winter crop has dense, early canopies.

These shares have **not been checked** against 2026 area statistics. ABARES and ABS sites are blocked from this session."""),
("code", """fig, ax = plt.subplots(figsize=(9, 6))
t = T.sort_values('candidate_share_of_cropland')
ax.barh(t.index, t.candidate_share_of_cropland, color=np.where(t.in_chickpea_region, 'tab:green', 'lightgrey'))
ax.set_xlabel('chickpea-candidate share of cropland pixels (v0)'); ax.set_title('v0 chickpea candidates by box (green = main chickpea region)')
fig.savefig(f'{OUT}/v0_shares.png', bbox_inches='tight')"""),
("md", "**What the candidates look like.** Median NDVI and canopy-water curves in the four northern NSW and Darling Downs boxes, for candidates and for other winter crops. Candidates should green up later and peak lower."),
("code", """d = (cl.season_bins(2026) + np.timedelta64(5, 'D')).astype('datetime64[D]').astype(object)
fig, axes = plt.subplots(2, 4, figsize=(19, 7), sharex=True)
for j, n in enumerate(['chickpea_nsw_moree', 'chickpea_nsw_liverpool_plains', 'chickpea_nsw_narrabri', 'chickpea_qld_darling_downs']):
    F, S, C = PIX[n]; w = S.winter_crop & S.not_canola
    for lab, m, col in [('chickpea candidate', S.chickpea_candidate, 'tab:green'), ('other winter crop', w & ~S.chickpea_candidate, 'tab:brown')]:
        for i, k in enumerate(['ndvi', 'lswi']):
            if m.sum() < 20: continue
            q = np.percentile(C[k][m.values], [25, 50, 75], 0)
            axes[i, j].plot(d, q[1], color=col, label=f'{lab} ({m.sum()})'); axes[i, j].fill_between(d, q[0], q[2], color=col, alpha=.2)
    axes[0, j].set_title(n, fontsize=9); axes[0, j].legend(fontsize=7)
for i, k in enumerate(['NDVI', 'LSWI (canopy water)']): axes[i, 0].set_ylabel(k)
for ax in axes[1]: ax.tick_params(axis='x', rotation=45)
fig.tight_layout(); fig.savefig(f'{OUT}/v0_curves.png', bbox_inches='tight')"""),
("md", "**The canopy signal in Moree.** Peak NDVI of winter crops has two humps: an open-canopy group around 0.75 and a closed-canopy group around 0.92. The v0 canopy rule sits between them."),
("code", """fig, axes = plt.subplots(1, 3, figsize=(16, 3.8))
for ax, n in zip(axes, ['chickpea_nsw_moree', 'cotton_qld_emerald', 'barley_wa_kellerberrin']):
    F, S, _ = PIX[n]; w = S.winter_crop & S.not_canola
    ax.hist(F.peak_ndvi[w], bins=50, range=(.5, 1)); ax.axvspan(*cl.V0['peak_open'], color='r', alpha=.1)
    ax.set_title(n, fontsize=9); ax.set_xlabel('peak NDVI, winter non-canola pixels')
fig.savefig(f'{OUT}/v0_peak_hist.png', bbox_inches='tight')"""),
("code", """fig, axes = plt.subplots(2, 3, figsize=(15, 10))
for ax, n in zip(axes.flat, ['chickpea_nsw_moree', 'chickpea_nsw_liverpool_plains', 'chickpea_nsw_narrabri', 'chickpea_qld_darling_downs', 'cotton_qld_emerald', 'cotton_nsw_wee_waa']):
    F, S, _ = PIX[n]
    ax.scatter(F.lon, F.lat, s=1.5, c='lightgrey')
    m = S.winter_crop & S.not_canola; ax.scatter(F.lon[m], F.lat[m], s=1.5, c='tan', label='other winter crop')
    m = S.chickpea_candidate; ax.scatter(F.lon[m], F.lat[m], s=1.5, c='tab:green', label='chickpea candidate')
    ax.set_title(n, fontsize=9); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
axes[0, 0].legend(markerscale=6, fontsize=8)
fig.suptitle('v0 chickpea candidates (sampled 20 m pixels, 6 km boxes)'); fig.savefig(f'{OUT}/v0_maps.png', bbox_inches='tight')"""),
("md", """Candidates form compact, paddock-shaped blocks rather than salt-and-pepper noise. That fits a crop-level signal. It is not proof of chickpea.

## 3. How sensitive is the answer to the thresholds?

The candidate share in each northern box when the threshold, or the upper edge of the canopy rule, is moved. A big swing means the number shouldn't be quoted without labels."""),
("code", """north = [n for n in T.index if T.loc[n, 'in_chickpea_region']]
res = []
for thr in [.4, .5, .6]:
    for hi in [(.75, .85), (.80, .90), (.85, .95)]:
        p = dict(cl.V0, threshold=thr, peak_open=hi)
        for n in north:
            F, _, _ = PIX[n]; S = cl.score_v0(F, p); w = S.winter_crop & S.not_canola
            res.append(dict(box=n, threshold=thr, canopy_edge=f'{hi[0]}-{hi[1]}', share_of_winter=S.chickpea_candidate[w].mean()))
R = pd.DataFrame(res).pivot_table(index='box', columns=['threshold', 'canopy_edge'], values='share_of_winter').round(2); R"""),
("md", """## 4. Paddock identifier (live)

`identify.py` fetches every 20 m pixel within 150 m of a point for April to December. Below it runs on two Moree points: one inside an open-canopy block and one inside a dense, early cereal-like block. From a terminal:

```bash
python chickpea/identify.py 149.93706 -29.61266
```"""),
("code", """import identify
for lon, lat in [(149.93706, -29.61266), (149.95051, -29.64915)]:
    s, F1, S1, C1 = identify.identify(lon, lat, 2026, 150, OUT)
    print({k: s[k] for k in ['lon', 'lat', 'pixels', 'scenes', 'median_peak_ndvi', 'median_lswi_at_peak', 'median_greenup_day_after_1_apr', 'chickpea_candidate_share', 'verdict']})"""),
("code", """from IPython.display import Image, display
for f in ['identify_149.9371_-29.6127_2026.png', 'identify_149.9505_-29.6491_2026.png']: display(Image(f'{OUT}/{f}'))"""),
("md", """## 5. Specificity check: how much comes from the region?

The region prior caps every pixel outside the chickpea regions at 0.15, so those boxes score zero **by design**. The fairer test is the *evidence-only* score (canopy, water and timing, without the region).
- In the **WA boxes** (Kellerberrin, Mingenew), where little chickpea is grown, about 45% of winter crops still pass the evidence-only score. That is more than at Narrabri or the Darling Downs. Thin cereals and lupins have open canopies too.
- So the imagery rules pick **open-canopy, late winter crops**. The region turns that into "chickpea".
- In the northern region that is a reasonable bet: chickpea is the main winter pulse there, and faba bean is far less common. But dryland wheat or barley in a dry year will still be confused with chickpea."""),
("code", "T[['in_chickpea_region', 'candidate_share_of_winter', 'evidence_only_share_of_winter']].round(2).sort_values('evidence_only_share_of_winter', ascending=False)"),
("md", """**Spectral colour was checked and left out.** At matched NDVI, northern open-canopy pixels differ from WA open-canopy pixels in red-edge and visible ratios. But the northern black clays and WA sands differ just as much, so soil and crop can't be pulled apart without labels. Colour features go into the trainable model (section 6), where labels can decide whether they help.

## 6. Trainable classifier (ready for labels)

When labels exist, `chickpea/labels/*.csv` should hold `lon, lat, year, chickpea` (1 or 0). Each label point is fetched with the identifier's `fetch()` for its own year: crops rotate, so labels need imagery from the same season. The model is trained on the scalar features plus the NDVI, NDRE and LSWI 10-day curves, and tested by leaving out one area at a time.

**Pipeline smoke test.** Below, the classifier is trained on the v0 flags themselves. That shows the code runs end to end. It says **nothing** about accuracy: the model is only copying the rules."""),
("code", """labels = cl.load_labels()
print('labels found:', None if labels is None else len(labels))
Xs, ys, gs = [], [], []
for n in north:
    F, S, C = PIX[n]; keep = (S.winter_crop & S.not_canola).values
    Xs.append(cl.design_matrix(F[keep], {k: v[keep] for k, v in C.items()})); ys.append(S.chickpea_candidate.values[keep].astype(int)); gs += [n] * keep.sum()
X, y, g = np.vstack(Xs), np.concatenate(ys), np.array(gs)
model, cv = cl.train(X, y, g)
print('SMOKE TEST ONLY: model trained on v0 flags, so these numbers show the pipeline runs, not chickpea accuracy')
cv.round(2)"""),
("md", """## 7. Limitations and next steps

**Limitations.**
- **No accuracy yet.** v0 is a hypothesis expressed as rules. Every share in this notebook is unvalidated.
- **Region does much of the work.** The evidence-only score also fires on thin cereals and lupins in WA.
- **One season.** The thresholds were read off 2026 data from a dry-start northern season, and may shift in a wet year.
- **Paddock edges.** In the Wee Waa and Narrabri maps (section 2), many candidates are thin strips along the edges of cereal paddocks. A 20 m edge pixel mixes crop with fence lines, headlands or roads, so it looks like an open canopy. Scoring whole paddocks, or dropping a 40 m edge strip, should remove most of these. That needs paddock boundaries, which v0 does not use. `identify.py` scores a 150 m disc, which helps when the point is inside a paddock.

**Next steps, in order of value.**
1. **Labels.**
   - Chickpea and non-chickpea paddocks from the northern region, ideally 300+ paddocks over 2–3 seasons.
   - Sources: the WorldCereal and ABARES polygons via `pulses/fetch_worldcereal_aus.py` (pulse codes `1105*`), grower or agronomist records, GRDC trial sites, or a roadside survey in September–October, when chickpea is easy to recognise.
2. **Training and testing.**
   - Train `cl.train()` on them, testing by leaving out one area and one year.
   - Compare the trained model against v0. If v0 holds up, it is a useful fallback for regions without labels.
3. **Scaling up.**
   - Process the northern region wall to wall (Earth Engine, Digital Earth Australia or openEO).
   - Compare chickpea area with ABARES estimates, then link it to `pulses/season_weather_by_region.csv` for supply forecasting."""),
]

nb = nbf.v4.new_notebook()
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nb.cells = [nbf.v4.new_markdown_cell(c) if t == "md" else nbf.v4.new_code_cell(c) for t, c in cells]
NotebookClient(nb, timeout=1800, kernel_name="python3", resources={"metadata": {"path": HERE}}).execute()
nbf.write(nb, P)
print("written and executed:", P)

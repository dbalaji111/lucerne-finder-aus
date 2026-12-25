"""Writes the crop notebooks in crops/notebooks/. Run, then execute with:  python crops/run_notebooks.py"""
import os
import nbformat as nbf

HERE = os.path.dirname(os.path.abspath(__file__))
NB = os.path.join(HERE, "notebooks"); os.makedirs(NB, exist_ok=True)

SETUP = """import sys, warnings
sys.path.insert(0, '..')
warnings.simplefilter('ignore')
import numpy as np, pandas as pd, matplotlib.pyplot as plt
import cropkit as ck
pd.set_option('display.width', 160); pd.set_option('display.max_columns', 30)
plt.rcParams.update({'figure.dpi': 100, 'axes.grid': True, 'grid.alpha': .3})
BOXES = ck.boxes(); DATES = ck.bin_dates()
print(len(BOXES), 'boxes')"""

NO_LABELS = """## Validation

No crop labels are used here, so there is **no accuracy figure**. The cell below reports one as soon as labelled points exist in `crops/data/labels/` (columns `lon, lat, crop, year`), but only for labels from the same season as the imagery; crops rotate every year."""

VALIDATE = """lab = ck.labels()
print('No labels yet: classes above are unvalidated candidates.' if lab is None else lab.groupby(['year', 'crop']).size())"""


def nb(name, cells):
    n = nbf.v4.new_notebook()
    n.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    n.cells = [nbf.v4.new_markdown_cell(c[1]) if c[0] == "md" else nbf.v4.new_code_cell(c[1]) for c in cells]
    nbf.write(n, os.path.join(NB, name))


# ---------------------------------------------------------------- 00
nb("00_data_overview.ipynb", [
    ("md", """# 00 · Data overview: Sentinel-2 boxes in Australia's export-crop districts

**Goal.** Describe the imagery the other notebooks use.

- **Boxes.** 20 boxes of 6 x 6 km, each in a district known for one or more export crops: wheat, barley, canola, oats, pulses (chickpea, lentil, faba bean, field pea, lupin), sorghum, cotton, rice and sugarcane. The box name says what the *district* is known for, not what the pixels are.
- **Placement.** Each box sits on the densest ESA WorldCover 2021 cropland window within about 20 km of a seed point. The irrigated summer boxes (rice, cotton) sit instead on the cropland window that was greenest in Jan–Mar 2026.
- **Pixels.** Up to 8,000 random 20 m pixels per box.
- **Scenes.** Every Sentinel-2 L2A scene with less than 60% cloud from **1 Jul 2025 to 31 Dec 2026**. That covers the 2025/26 summer crops and the 2026 winter crops.
- **Bands.** Blue, green, red, red-edge 1, NIR, SWIR 1.6 µm, plus the scene classification layer (SCL), which marks clear pixels.
- **Source.** The public AWS archive (`sentinel-cogs`), extracted with `crops/s2multi.py`.

**No crop labels are used anywhere in this series.** Results are rule- or cluster-based candidates."""),
    ("code", SETUP),
    ("code", """rows = []
for n in BOXES:
    d = np.load(f'{ck.DATA}/{n}.npz')
    clear = np.isin(d['scl'], ck.CLEAR)
    rows.append(dict(box=n, region=ck.region_of(n), lon=round(float(d['center'][0]), 3), lat=round(float(d['center'][1]), 3),
                     tile=str(d['tile']), pixels=len(d['lon']), cropland_share=round(float((d['wc'] == 40).mean()), 2),
                     scenes=len(d['dates']), median_clear_obs=int(np.median(clear.sum(1)))))
ov = pd.DataFrame(rows); ov"""),
    ("md", "Box locations (lon/lat). Colours show the broad production region."),
    ("code", """fig, ax = plt.subplots(figsize=(8, 6.5))
for r, g in ov.groupby('region'):
    ax.scatter(g.lon, g.lat, s=60, label=r)
for _, r in ov.iterrows():
    ax.annotate(r.box.split('_', 2)[2], (r.lon, r.lat), fontsize=7, xytext=(3, 3), textcoords='offset points')
ax.set_xlim(112, 155); ax.set_ylim(-40, -10); ax.set_aspect('equal'); ax.legend(fontsize=8, loc='upper left')
ax.set_title('Sample boxes'); ax.set_xlabel('longitude'); ax.set_ylabel('latitude')
fig.savefig(f'{ck.OUT}/00_boxes.png', bbox_inches='tight')"""),
    ("md", "Clear observations per pixel and month (median over pixels). Winter cloud in the south and summer cloud in coastal Queensland leave gaps. The notebooks use 10-day composites with linear gap filling, and they drop pixels with fewer than 40% of bins clear."),
    ("code", """months = pd.period_range('2025-07', '2026-12', freq='M')
H = []
for n in BOXES:
    d = np.load(f'{ck.DATA}/{n}.npz'); clear = np.isin(d['scl'], ck.CLEAR)
    m = pd.to_datetime(d['dates']).to_period('M')
    H.append([np.median(clear[:, m == p].sum(1)) if (m == p).any() else 0 for p in months])
H = np.array(H)
fig, ax = plt.subplots(figsize=(11, 6))
im = ax.imshow(H, aspect='auto', cmap='viridis')
ax.set_yticks(range(len(BOXES))); ax.set_yticklabels(BOXES, fontsize=7)
ax.set_xticks(range(len(months))); ax.set_xticklabels([str(p) for p in months], rotation=90, fontsize=7)
plt.colorbar(im, label='clear observations'); ax.set_title('Clear observations per pixel per month'); ax.grid(False)
fig.savefig(f'{ck.OUT}/00_clear_obs.png', bbox_inches='tight')"""),
    ("md", "Median NDVI of WorldCover cropland pixels in each box. This is a first look at the two seasons."),
    ("code", """fig, axes = plt.subplots(4, 5, figsize=(18, 11), sharex=True, sharey=True)
for ax, n in zip(axes.flat, BOXES):
    c, ok = ck.curve(n); m = ck.meta(n).cropland.values & ok
    q = np.percentile(c[m], [10, 50, 90], axis=0)
    ax.fill_between(DATES, q[0], q[2], alpha=.3); ax.plot(DATES, q[1], lw=1.5)
    ax.set_title(n, fontsize=8); ax.tick_params(axis='x', rotation=45, labelsize=7)
for ax in axes.flat[len(BOXES):]: ax.axis('off')
fig.suptitle('Cropland NDVI, 10th / 50th / 90th percentile, Jul 2025 to Dec 2026'); fig.tight_layout()
fig.savefig(f'{ck.OUT}/00_ndvi_by_box.png', bbox_inches='tight')"""),
])

# ---------------------------------------------------------------- 01
nb("01_season_split.ipynb", [
    ("md", """# 01 · Cropland, and winter vs summer vs year-round crops

**Goal.** Put each cropland pixel into one growing-season group. Every later notebook starts from these groups.

| Group | Rule (10-day NDVI composites) | Which export crops |
|---|---|---|
| **year-round** | NDVI ≥ 0.5 in at least 60% of bins from Jul 2025 to Dec 2026 | sugarcane (also irrigated pasture, orchards) |
| **summer** | peak NDVI ≥ 0.5 between 20 Dec 2025 and 20 Apr 2026 | sorghum, cotton, rice (also maize, mungbean) |
| **winter** | peak NDVI ≥ 0.5 between 15 May and 15 Nov 2026 | wheat, barley, oats, canola, pulses |
| **winter + summer** | both of the above | double-cropped paddocks (northern grains) |
| **low / fallow** | none of the above | fallow, failed crops, sparse pasture |

The rules are checked in this order, and a pixel takes the first group that fits. Only pixels inside WorldCover 2021 cropland with at least 40% of bins clear are used.

**Why it works.** Australian winter and summer crops peak about six months apart, so the timing of the peak is a reliable signal even without labels. The thresholds are the usual round numbers from the phenology literature. They are not tuned to labels."""),
    ("code", SETUP),
    ("code", """W = ck.window('2026-05-15', '2026-11-15'); S = ck.window('2025-12-20', '2026-04-20'); Y = ck.window('2025-07-01', '2027-01-01')
parts = []
for n in BOXES:
    c, ok = ck.curve(n); m = ck.meta(n)
    m['ok'] = ok
    m['winter_peak'] = c[:, W].max(1); m['summer_peak'] = c[:, S].max(1); m['green_frac'] = (c[:, Y] >= .5).mean(1)
    m['winter_peak_date'] = ck.bin_day(np.flatnonzero(W)[c[:, W].argmax(1)])
    win, sm = m.winter_peak >= .5, m.summer_peak >= .5
    m['season'] = np.select([m.green_frac >= .6, win & sm, win, sm], ['year-round', 'winter + summer', 'winter', 'summer'], 'low / fallow')
    m.loc[~(m.cropland & m.ok), 'season'] = 'not analysed'
    parts.append(m)
L = pd.concat(parts, ignore_index=True)
ck.save_layer('01_season', L)
order = ['winter', 'winter + summer', 'summer', 'year-round', 'low / fallow']
share = (L[L.season != 'not analysed'].groupby('box').season.value_counts(normalize=True).unstack().reindex(columns=order).fillna(0).round(2))
share['pixels'] = L[L.season != 'not analysed'].groupby('box').size(); share"""),
    ("code", """ax = share[order].plot.barh(stacked=True, figsize=(9, 7), width=.8, colormap='tab10')
ax.set_xlabel('share of analysed cropland pixels'); ax.legend(fontsize=8, bbox_to_anchor=(1, 1)); ax.set_title('Growing-season group by box')
ax.figure.savefig(f'{ck.OUT}/01_season_shares.png', bbox_inches='tight')"""),
    ("md", "Median NDVI curve of each group, all boxes pooled. If the split is sensible, each group should look like its season."),
    ("code", """curves = {n: ck.curve(n)[0] for n in BOXES}
fig, ax = plt.subplots(figsize=(10, 4.5))
for g in order:
    sel = L[L.season == g]
    if len(sel) < 50: continue
    X = np.vstack([curves[b][grp.pix.values] for b, grp in sel.groupby('box')])
    ax.plot(DATES, np.median(X, 0), lw=2, label=f'{g} ({len(sel):,} px)')
ax.axvspan(np.datetime64('2025-12-20'), np.datetime64('2026-04-20'), color='orange', alpha=.08, label='summer window')
ax.axvspan(np.datetime64('2026-05-15'), np.datetime64('2026-11-15'), color='blue', alpha=.06, label='winter window')
ax.set_ylabel('NDVI'); ax.legend(fontsize=8); ax.set_title('Median NDVI by season group')
fig.savefig(f'{ck.OUT}/01_season_curves.png', bbox_inches='tight')"""),
    ("md", """**Reading the result.**
- The southern and western boxes are almost all winter crop in 2026, which fits a wet season (see `pulses/DATA.md`).
- The northern NSW and Darling Downs boxes split between winter and summer cropping, as expected for the northern grains region.
- The sugarcane boxes are the only ones with a large year-round group.
- Mixed pixels at paddock edges and irrigated pasture can fall into any group."""),
    ("md", NO_LABELS), ("code", VALIDATE),
])

# ---------------------------------------------------------------- 02
nb("02_canola.ipynb", [
    ("md", """# 02 · Canola: yellow flowering

**Goal.** Find canola among the 2026 winter-crop pixels (from notebook 01).

**Signal.** Canola flowers bright yellow for 3–5 weeks, usually August to September. Yellow petals reflect strongly in the green and red bands while the canopy underneath is still green. Cereals and pulses don't do this: when they turn yellow at maturity their NDVI has already fallen.

**Feature: yellowness.** Yellowness = *green + red − 2 × blue* surface reflectance. The feature is its maximum over clear scenes from 1 Jul to 30 Sep 2026, counting only scenes where NDVI > 0.55 (so the canopy is still green).
- **Why subtract blue.** Petals reflect green and red but little blue. Bright limestone soil showing between crop rows reflects all three. Without the blue term, about 40% of the Eyre Peninsula and Yorke Peninsula boxes looked canola-like.
- **Why stop at 30 September.** In October, cereals turning yellow at maturity can still have NDVI above 0.55. In a first try they made most of the October "flowering" hits.

**Why not the published yellowness index (NDYI)?** In these boxes it is 0.45–0.75 for *every* green crop, because blue reflectance is very low after atmospheric correction. It is shown below only for comparison.

**Threshold.** A fixed **0.11**. This is where the histograms of the canola districts (Temora, Esperance, Kellerberrin) show a second peak. It is close to Otsu's split, which is also shown for each box. Moree and Darling Downs (little canola) have almost no pixels above it."""),
    ("code", SETUP),
    ("code", """L = ck.load_layer('01_season'); winter = L[L.season.isin(['winter', 'winter + summer'])]
D0, D1 = np.datetime64('2026-07-01'), np.datetime64('2026-10-01'); THR = 0.11
parts = []
for n, g in winter.groupby('box'):
    b = ck.Box(n); i = g.pix.values
    t = b.dates; w = (t >= D0) & (t < D1)
    nd = b.index('ndvi')[i][:, w]; vis = (b.band('green') + b.band('red') - 2 * b.band('blue'))[i][:, w]; ndyi = b.index('ndyi')[i][:, w]
    bright = np.where(nd > .55, vis, np.nan)
    j = np.nanargmax(np.nan_to_num(bright, nan=-1), 1)
    g = g[['box', 'region', 'pix', 'lon', 'lat']].copy()
    g['flower_bright'] = np.nanmax(bright, 1); g['ndyi_max'] = np.nanmax(ndyi, 1)
    g['flower_date'] = t[w][j]; g['n_scenes'] = w.sum()
    parts.append(g)
C = pd.concat(parts, ignore_index=True)
C['canola_like'] = C.flower_bright >= THR
summ = C.groupby('box').agg(region=('region', 'first'), winter_px=('pix', 'size'), scenes=('n_scenes', 'first'),
                            canola_like_share=('canola_like', 'mean'), median_bright=('flower_bright', 'median'))
summ['otsu_split'] = C.groupby('box').flower_bright.apply(lambda v: ck.otsu(v.values))
summ.round(3).sort_values('canola_like_share', ascending=False)"""),
    ("code", """fig, axes = plt.subplots(1, 2, figsize=(14, 4.5))
for n in ['chickpea_nsw_moree', 'canola_wa_esperance', 'canola_nsw_riverina_temora', 'lentil_vic_wimmera_horsham']:
    v = C[C.box == n]
    axes[0].hist(v.flower_bright, bins=80, range=(0, .25), histtype='step', density=True, lw=1.5, label=n)
    axes[1].hist(v.ndyi_max, bins=80, range=(0, 1), histtype='step', density=True, lw=1.5, label=n)
axes[0].axvline(THR, color='k', ls='--'); axes[0].set_title('max green + red - 2 blue while NDVI > 0.55, Jul-Sep (used)'); axes[0].legend(fontsize=7)
axes[1].set_title('max NDYI (not used: no separation)')
fig.savefig(f'{ck.OUT}/02_canola_feature.png', bbox_inches='tight')"""),
    ("md", "**Timing check.** If the canola-like pixels really are flowering canola, their most yellow date should fall in August–September, or July–August in WA."),
    ("code", """fig, ax = plt.subplots(figsize=(9, 3.5))
for lab, v in [('canola-like', C[C.canola_like]), ('other winter crop', C[~C.canola_like])]:
    ax.hist(pd.to_datetime(v.flower_date), bins=24, alpha=.6, label=f'{lab} ({len(v):,})')
ax.legend(); ax.set_title('Date of most yellow green-canopy scene'); fig.savefig(f'{ck.OUT}/02_canola_dates.png', bbox_inches='tight')"""),
    ("md", "Median blue, green, red and NDVI curves of canola-like vs other winter-crop pixels in the Temora box. Flowering shows as a bump in green and red, but not blue, around peak NDVI."),
    ("code", """b = ck.Box('canola_nsw_riverina_temora'); v = C[C.box == b.name]
fig, axes = plt.subplots(1, 4, figsize=(18, 3.5))
for lab, i in [('canola-like', v[v.canola_like].pix.values), ('other', v[~v.canola_like].pix.values)]:
    for ax, k in zip(axes, ['blue', 'green', 'red', 'ndvi']):
        x = b.index(k) if k == 'ndvi' else b.band(k)
        ax.plot(b.dates.astype(object), np.nanmedian(x[i], 0), '.-', label=lab, ms=3); ax.set_title(k)
for ax in axes: ax.set_xlim(np.datetime64('2026-04-01'), np.datetime64('2026-12-31')); ax.tick_params(axis='x', rotation=45)
axes[0].legend(); fig.savefig(f'{ck.OUT}/02_canola_curves.png', bbox_inches='tight')"""),
    ("code", "ck.save_layer('02_canola', C[['box', 'pix', 'flower_bright', 'flower_date', 'canola_like']])"),
    ("md", """**Limitations.**
- If clouds cover the whole flowering period, the flowers are missed. Southern boxes have 10–19 clear scenes from July to October.
- Other bright-flowering crops can look the same: mustard, and to a lesser degree faba bean and lupin.
- The threshold of 0.11 was read off the histograms, not fitted to labels.
- Hazy scenes the cloud mask misses can raise all three visible bands. The blue term reduces this but does not remove it."""),
    ("md", NO_LABELS), ("code", VALIDATE),
])

# ---------------------------------------------------------------- 03
nb("03_rice.ipynb", [
    ("md", """# 03 · Rice: flooded paddocks before green-up

**Goal.** Find 2025/26 rice in the Riverina irrigation boxes (Coleambally and Murrami).

**Signal.** Rice is usually grown in permanently flooded bays. Before the canopy closes (Oct 2025 to Jan 2026), a flooded bay shows **open water**: MNDWI = (green − SWIR) / (green + SWIR) > 0 while NDVI is still low (< 0.4).

**Rule.** Rice-like = summer crop (notebook 01) with peak summer NDVI ≥ 0.6, *and* open water on at least one clear scene from 1 Oct 2025 to 31 Jan 2026.

**What was tried and dropped.** The common Asian rice rule (LSWI + 0.05 ≥ EVI) also fires on dry winter-crop stubble in November. In these boxes about 20% of winter-crop pixels triggered it, so it is not used. Peak canopy water (LSWI) is the same for irrigated cotton and for rice.

**Known gap.** Drill-sown rice (*delayed permanent water*) is flooded only once the crop is up. Its water sits under a canopy, so this rule can miss it."""),
    ("code", SETUP),
    ("code", """L = ck.load_layer('01_season')
D0, D1 = np.datetime64('2025-10-01'), np.datetime64('2026-02-01'); S = ck.window('2025-12-20', '2026-04-20')
parts = []
for n, g in L[L.season.isin(['summer', 'winter + summer'])].groupby('box'):
    b = ck.Box(n); i = g.pix.values; t = b.dates; w = (t >= D0) & (t < D1)
    mndwi = b.index('mndwi')[i][:, w]; nd = b.index('ndvi')[i][:, w]
    openw = np.nanmax(np.where(nd < .4, mndwi, np.nan), 1)
    g = g[['box', 'region', 'pix', 'lon', 'lat', 'summer_peak']].copy(); g['open_water_mndwi'] = openw
    g['rice_like'] = (g.summer_peak >= .6) & (openw > 0)
    parts.append(g)
R = pd.concat(parts, ignore_index=True)
tab = R.groupby('box').agg(region=('region', 'first'), summer_px=('pix', 'size'), rice_like=('rice_like', 'sum'), rice_share=('rice_like', 'mean'))
tab.round(3).sort_values('rice_share', ascending=False)"""),
    ("md", "Rice-like pixels should appear only in the Riverina. If the rule fires elsewhere, those hits are false positives, and the table above shows how many."),
    ("code", """b = ck.Box('rice_nsw_murrami'); v = R[R.box == b.name]
fig, axes = plt.subplots(1, 2, figsize=(13, 3.8))
for lab, i in [('rice-like', v[v.rice_like].pix.values), ('other summer crop', v[~v.rice_like].pix.values)]:
    if len(i) == 0: continue
    for ax, k in zip(axes, ['ndvi', 'mndwi']):
        ax.plot(b.dates.astype(object), np.nanmedian(b.index(k)[i], 0), '.-', ms=3, label=f'{lab} ({len(i)})'); ax.set_title(k)
for ax in axes: ax.set_xlim(np.datetime64('2025-08-01'), np.datetime64('2026-06-30')); ax.tick_params(axis='x', rotation=45)
axes[1].axhline(0, color='k', lw=.8); axes[0].legend(); fig.savefig(f'{ck.OUT}/03_rice_curves.png', bbox_inches='tight')"""),
    ("code", """fig, axes = plt.subplots(1, 2, figsize=(11, 5))
for ax, n in zip(axes, ['rice_nsw_murrami', 'rice_nsw_coleambally']):
    a = L[(L.box == n) & (L.season != 'not analysed')]; r = R[(R.box == n) & R.rice_like]
    ax.scatter(a.lon, a.lat, s=1, c='lightgrey', label='cropland'); ax.scatter(r.lon, r.lat, s=2, c='tab:blue', label='rice-like')
    ax.set_title(n); ax.set_aspect('equal'); ax.legend(markerscale=6, fontsize=8)
fig.savefig(f'{ck.OUT}/03_rice_map.png', bbox_inches='tight')"""),
    ("code", "ck.save_layer('03_rice', R[['box', 'pix', 'open_water_mndwi', 'rice_like']])"),
    ("md", """**Reading the result.**
- In Murrami, the rice-like pixels form compact blocks, consistent with flooded bays.
- Coleambally has many summer crops but almost no open water before green-up. Either they are cotton or maize (Coleambally grows a lot of both), or they are drill-sown rice that this rule cannot see. A per-paddock check against SunRice or irrigation-area records would settle it."""),
    ("md", NO_LABELS), ("code", VALIDATE),
])

# ---------------------------------------------------------------- 04
nb("04_cotton_sorghum.ipynb", [
    ("md", """# 04 · Summer crops: cotton-like vs sorghum-like

**Goal.** Split 2025/26 summer crops (notebook 01, excluding rice-like pixels from notebook 03) into the two main export summer crops.

**Signal: canopy and crop calendar.**
- **Irrigated cotton** builds a very dense canopy (NDVI about 0.9) that stays above 0.4 for at least about 100 days. It is defoliated and picked from March to May.
- **Grain sorghum**, mostly dryland in these districts, peaks lower and has a shorter green period (often about 70–90 days above 0.4).
- A first try that used green-up date (cotton sown earlier) failed. In the Wee Waa box, the centre of the NSW cotton industry, the canopy reaches NDVI 0.4 only in December. So green-up date is no longer used.

**Features per pixel** (NDVI, 10-day composites):
- summer peak NDVI and its date;
- green-up: start of the run of NDVI ≥ 0.4 that contains the summer peak;
- end: the first bin after the peak that falls below 0.4;
- season length.

**Rule.** It is applied only to the northern (NSW, Qld) and Riverina boxes. In the south and west, summer-green pixels are mostly pasture, lucerne or weeds, and are labelled *other summer green*.
- Cotton-like: peak ≥ 0.85, length ≥ 100 days, and end between 1 Mar and 31 May 2026.
- Sorghum-like: any other summer crop with peak ≥ 0.6.
- Weak summer crop: the rest.

**Caveats.**
- Irrigated maize and irrigated sorghum also make dense, long canopies, so they look cotton-like.
- Dryland cotton looks sorghum-like.
- Mungbean (a summer pulse) falls in the sorghum-like or weak groups.
- This is the least certain of the summer splits."""),
    ("code", SETUP),
    ("code", """L = ck.load_layer('01_season'); R = ck.load_layer('03_rice').set_index(['box', 'pix'])
S = L[L.season.isin(['summer', 'winter + summer'])].copy()
S = S[~S.set_index(['box', 'pix']).index.isin(R[R.rice_like].index)]
parts = []
for n, g in S.groupby('box'):
    c, _ = ck.curve(n); c = c[g.pix.values]
    Sw = np.flatnonzero(ck.window('2025-12-20', '2026-04-20')); pk = Sw[0] + c[:, Sw].argmax(1)
    up, end = ck.season_edges(c, pk)
    g = g[['box', 'region', 'pix', 'lon', 'lat', 'summer_peak']].copy()
    g['greenup'] = ck.bin_day(up); g['end'] = ck.bin_day(end); g['length_d'] = (g.end - g.greenup).dt.days
    parts.append(g)
F = pd.concat(parts, ignore_index=True)
north = F.region.isin(['North (NSW, Qld)', 'Riverina (NSW)'])
cot = (F.summer_peak >= .85) & (F.length_d >= 100) & F.end.between('2026-03-01', '2026-05-31')
F['group'] = np.select([~north, cot, F.summer_peak >= .6], ['other summer green', 'cotton-like', 'sorghum-like'], 'weak summer crop')
F.groupby('box').group.value_counts(normalize=True).unstack().fillna(0).round(2).join(F.groupby('box').size().rename('summer_px'))"""),
    ("code", """fig, axes = plt.subplots(1, 3, figsize=(17, 4.5))
for ax, n in zip(axes, ['cotton_nsw_wee_waa', 'cotton_qld_emerald', 'chickpea_qld_darling_downs']):
    v = F[F.box == n]
    for gname, gg in v.groupby('group'):
        ax.scatter(gg.length_d + np.random.uniform(-4, 4, len(gg)), gg.summer_peak, s=2, alpha=.4, label=f'{gname} ({len(gg)})')
    ax.set_title(n); ax.set_xlabel('days NDVI >= 0.4'); ax.set_ylabel('summer peak NDVI'); ax.tick_params(axis='x', rotation=45); ax.legend(markerscale=5, fontsize=7)
fig.suptitle('Season length vs peak NDVI, summer crops 2025/26 (lengths jittered for display)'); fig.savefig(f'{ck.OUT}/04_summer_scatter.png', bbox_inches='tight')"""),
    ("code", """fig, ax = plt.subplots(figsize=(10, 4))
for gname in ['cotton-like', 'sorghum-like', 'weak summer crop']:
    v = F[(F.group == gname) & north]
    if len(v) < 50: continue
    X = np.vstack([ck.curve(b)[0][gg.pix.values] for b, gg in v.groupby('box')])
    ax.plot(DATES, np.median(X, 0), lw=2, label=f'{gname} ({len(v):,})')
ax.set_xlim(np.datetime64('2025-08-01'), np.datetime64('2026-07-31')); ax.legend(); ax.set_ylabel('NDVI'); ax.set_title('Median NDVI by summer group')
fig.savefig(f'{ck.OUT}/04_summer_curves.png', bbox_inches='tight')"""),
    ("code", "ck.save_layer('04_summer', F[['box', 'pix', 'greenup', 'end', 'length_d', 'group']])"),
    ("md", NO_LABELS), ("code", VALIDATE),
])

# ---------------------------------------------------------------- 05
nb("05_sugarcane.ipynb", [
    ("md", """# 05 · Sugarcane: green almost all year, with a harvest dip

**Goal.** Find sugarcane in the Burdekin and Bundaberg boxes.

**Signal.**
- Cane is a 12–18 month crop. A ratoon regrows straight after harvest, so the canopy is green for most of the year.
- Harvest runs from June to December. It drops NDVI sharply for a few weeks, then the crop recovers.

**Rule.** Cane-like means all of:
- in the year-round group from notebook 01 (NDVI ≥ 0.5 in at least 60% of bins);
- **or** a harvest dip: NDVI falls below 0.35 between June and December, in 2025 or 2026, and is back above 0.5 within 120 days.
- Both parts apply only to cropland pixels with at least 40% clear bins.

The same rule is run on every box. Hits outside coastal Queensland show how often it fires on other land, such as irrigated pasture or lucerne.

**Caveat.** Paddocks that are fallow or being replanted in 2026 (about 1 paddock in 5 in a normal cane cycle) do not look like cane."""),
    ("code", SETUP),
    ("code", """L = ck.load_layer('01_season')
def harvest_dip(c, start, end):
    w = np.flatnonzero(ck.window(start, end)); low = c[:, w] < .35
    hit = np.zeros(len(c), bool)
    for k, j in enumerate(w):
        after = c[:, j + 1:j + 13]  # 12 bins = 120 days
        hit |= low[:, k] & (after >= .5).any(1) & (c[:, max(0, j - 6):j] >= .5).any(1)
    return hit
parts = []
for n, g in L[L.season != 'not analysed'].groupby('box'):
    c, _ = ck.curve(n); c = c[g.pix.values]
    g = g[['box', 'region', 'pix', 'lon', 'lat', 'green_frac', 'season']].copy()
    g['dip'] = harvest_dip(c, '2025-07-01', '2026-01-01') | harvest_dip(c, '2026-06-01', '2026-12-15')
    g['cane_like'] = (g.season == 'year-round') | (g.dip & (g.green_frac >= .4))
    parts.append(g)
K = pd.concat(parts, ignore_index=True)
K.groupby('box').agg(region=('region', 'first'), cropland_px=('pix', 'size'), year_round=('season', lambda s: (s == 'year-round').mean()),
                     harvest_dip=('dip', 'mean'), cane_like=('cane_like', 'mean')).round(2).sort_values('cane_like', ascending=False)"""),
    ("code", """fig, axes = plt.subplots(1, 2, figsize=(14, 4))
for ax, n in zip(axes, ['sugarcane_qld_burdekin', 'sugarcane_qld_bundaberg']):
    c, _ = ck.curve(n); v = K[K.box == n]
    for lab, i in [('cane-like', v[v.cane_like].pix.values), ('other cropland', v[~v.cane_like].pix.values)]:
        q = np.percentile(c[i], [25, 50, 75], 0); ax.plot(DATES, q[1], lw=2, label=f'{lab} ({len(i)})'); ax.fill_between(DATES, q[0], q[2], alpha=.2)
    ax.set_title(n); ax.legend(fontsize=8); ax.set_ylabel('NDVI')
fig.savefig(f'{ck.OUT}/05_cane_curves.png', bbox_inches='tight')"""),
    ("code", "ck.save_layer('05_cane', K[['box', 'pix', 'dip', 'cane_like']])"),
    ("md", NO_LABELS), ("code", VALIDATE),
])

# ---------------------------------------------------------------- 06
nb("06_cereals_vs_pulses.ipynb", [
    ("md", """# 06 · Winter crops: cereal vs pulse candidate groups

**Goal.** Split 2026 winter crops into groups that could be cereals or pulses. Canola-like pixels (notebook 02) and cane-like pixels (notebook 05) are excluded first. So are pixels whose green-up came before 1 April: these are the tails of summer crops, not winter crops.

**What differs, in principle.**
- **Canopy.** Pulses (lentil, field pea, chickpea, faba bean, lupin) have a more open, often lower canopy than wheat or barley. Lentil and chickpea in particular reach lower NDVI.
- **Leaf chemistry.** Pulses have different leaf structure and chlorophyll, which shows in the red-edge band (NDRE).
- **Timing.** Lentil and field pea usually mature earlier than wheat in the south, and lupin later. In the north, chickpea is sown later than wheat.

**Why only candidate groups.** These differences overlap with wheat-variety, sowing-date and paddock-condition effects. Without labels there is no defensible way to name a cluster "pulse". So this notebook does two things:
1. It computes the features.
2. It clusters each production region separately (k-means, k = 4, on standardised features). It does not name the clusters.

Notebook 08 compares the clusters with what is known about each region's pulse mix.

**Features.**
- peak NDVI;
- peak date;
- green-up date: start of the run of NDVI ≥ 0.4 that contains the winter peak (15 May to 15 Nov 2026);
- senescence date: first bin after that peak with NDVI < 0.4. Anchoring on the peak stops the next summer crop (sown Oct–Nov 2026 in the north) from being counted as the same season;
- NDRE at the NDVI peak;
- how fast NDVI drops after the peak (days from peak to 0.4)."""),
    ("code", SETUP),
    ("code", """from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
L = ck.load_layer('01_season'); Cn = ck.load_layer('02_canola').set_index(['box', 'pix'])
Wn = L[L.season.isin(['winter', 'winter + summer'])].copy()
K = ck.load_layer('05_cane').set_index(['box', 'pix'])
idx = Wn.set_index(['box', 'pix']).index
Wn = Wn[~idx.isin(Cn[Cn.canola_like].index) & ~idx.isin(K[K.cane_like].index)]
W = ck.window('2026-05-15', '2026-11-15'); w0 = np.flatnonzero(ck.window('2026-04-01', '2027-01-01'))[0]
parts = []
for n, g in Wn.groupby('box'):
    c, _ = ck.curve(n); r, _ = ck.curve(n, 'ndre'); i = g.pix.values; c, r = c[i], r[i]
    pk = np.flatnonzero(W)[0] + c[:, W].argmax(1)
    up, down = ck.season_edges(c, pk)
    g = g[['box', 'region', 'pix', 'lon', 'lat']].copy()
    g['peak'] = c[np.arange(len(c)), pk]; g['peak_doy'] = (pk - w0) * 10
    g['greenup_doy'] = np.where(up >= 0, (up - w0) * 10, -999); g['senesce_doy'] = np.where(down >= 0, (down - w0) * 10, -999)
    g['ndre_at_peak'] = r[np.arange(len(r)), pk]; g['drop_days'] = g.senesce_doy - g.peak_doy
    parts.append(g)
X = pd.concat(parts, ignore_index=True)
FEAT = ['peak', 'peak_doy', 'greenup_doy', 'senesce_doy', 'ndre_at_peak', 'drop_days']
X = X[(X.greenup_doy >= 0) & (X.senesce_doy > -999)].copy()  # green-up after 1 Apr: drops tails of summer crops
X['cluster'] = -1
for reg, g in X.groupby('region'):
    km = KMeans(4, n_init=10, random_state=0).fit(StandardScaler().fit_transform(g[FEAT]))
    order = np.argsort(np.argsort(km.cluster_centers_[:, 0]))[::-1]  # rank clusters by peak NDVI (cluster 0 = highest)
    X.loc[g.index, 'cluster'] = order[km.labels_]
print('days counted from 1 Apr 2026 (negative = before 1 Apr)')
X.groupby(['region', 'cluster'])[FEAT].median().round(2).join(X.groupby(['region', 'cluster']).size().rename('pixels'))"""),
    ("code", """regs = sorted(X.region.unique())
fig, axes = plt.subplots(1, len(regs), figsize=(5 * len(regs), 4), sharey=True)
for ax, reg in zip(np.atleast_1d(axes), regs):
    v = X[X.region == reg]
    for k, g in v.groupby('cluster'):
        M = np.vstack([ck.curve(b)[0][gg.pix.values] for b, gg in g.groupby('box')])
        ax.plot(DATES, np.median(M, 0), lw=2, label=f'cluster {k} ({len(g) / len(v):.0%})')
    ax.set_xlim(np.datetime64('2026-03-15'), np.datetime64('2026-12-31')); ax.set_title(reg); ax.legend(fontsize=8); ax.tick_params(axis='x', rotation=45)
fig.suptitle('Winter crops excluding canola-like: candidate groups (unnamed)'); fig.savefig(f'{ck.OUT}/06_winter_clusters.png', bbox_inches='tight')"""),
    ("code", "ck.save_layer('06_winter', X[['box', 'region', 'pix'] + FEAT + ['cluster']])\nX.groupby(['box', 'cluster']).size().unstack().fillna(0).astype(int)"),
    ("md", """**How to read it.** Low-peak, earlier-senescing clusters are the obvious *pulse candidates* in the south. In the north, chickpea is more likely to be a late-green-up cluster. These are hypotheses to test, not results. The labelled WorldCereal and ABARES polygons (`pulses/fetch_worldcereal_aus.py`) are what turn this into a classifier."""),
    ("md", NO_LABELS), ("code", VALIDATE),
])

# ---------------------------------------------------------------- 07
nb("07_wheat_barley_oats.ipynb", [
    ("md", """# 07 · Cereals: wheat, barley and oats (the hard split)

**Goal.** Within winter crops that are not canola-like, look for the two cereal signals that Sentinel-2 can see without labels.

1. **Hay cut (oaten and cereal hay).** Much of Australia's oats, and some wheat and barley, is cut green for hay from September to October. In the 10-day composites, NDVI falls from ≥ 0.65 to < 0.35 in a single step and stays low. Natural ripening takes 3–4 weeks. Both composites must be cloud-free: a first try that used single scenes flagged up to 90% of a box, from noisy scenes.
2. **Earlier ripening (barley vs wheat).** Barley usually ripens 1–2 weeks before wheat that was sown at the same time.
   - A first try fitted two groups to each box's senescence dates. It found two groups almost everywhere, because sowing date and 10-day steps spread the dates anyway, so the split meant nothing.
   - Instead, this notebook gives the spread of senescence dates per box, and flags pixels that ripened at least 20 days before the box median as *early-ripening*. That group holds barley, but also early pulses (lentil, field pea), early-sown wheat and drought-stressed crops. **It is not a barley map.**

**Honest expectation.** Published Australian studies reach about 70–85% accuracy on wheat vs barley *with* labels. Without them, the timing split is a weak signal. It shows whether two groups exist, not which paddock is which."""),
    ("code", SETUP),
    ("code", """Wf = ck.load_layer('06_winter')
parts = []
J = np.flatnonzero(ck.window('2026-08-20', '2026-10-31'))
for n, g in Wf.groupby('box'):
    c, _ = ck.curve(n, fill=False); c = c[g.pix.values]   # composites without gap filling: both bins must be observed
    hay = np.zeros(len(g), bool)
    for j in J:
        a, b1, b2 = c[:, j], c[:, j + 1], c[:, j + 2]
        hay |= (a >= .65) & (b1 < .35) & np.isfinite(b1) & ((b2 < .4) | ~np.isfinite(b2))
    g = g.copy(); g['hay_cut'] = hay; parts.append(g)
H = pd.concat(parts, ignore_index=True)
rows = []
H['early_ripening'] = False
for n, g in H[~H.hay_cut].groupby('box'):
    med = g.senesce_doy.median(); early = g.senesce_doy <= med - 20
    H.loc[g.index, 'early_ripening'] = early
    q = g.senesce_doy.quantile([.1, .25, .75, .9]).values
    rows.append(dict(box=n, winter_px=len(g), hay_cut_share=round(H[H.box == n].hay_cut.mean(), 3), senesce_median=med,
                     p10=q[0], p25=q[1], p75=q[2], p90=q[3], early_ripening_share=round(early.mean(), 2)))
pd.DataFrame(rows).set_index('box')"""),
    ("code", """fig, axes = plt.subplots(2, 4, figsize=(18, 7), sharex=True)
for ax, n in zip(axes.flat, ['barley_sa_eyre_cummins', 'barley_wa_kellerberrin', 'lentil_sa_yorke_maitland', 'lentil_vic_wimmera_horsham',
                             'canola_wa_esperance', 'canola_nsw_riverina_temora', 'chickpea_nsw_moree', 'lupin_wa_mingenew']):
    v = H[(H.box == n) & ~H.hay_cut]
    ax.hist(v.senesce_doy, bins=np.arange(100, 280, 10), alpha=.7); ax.axvline(v.senesce_doy.median() - 20, color='r', ls='--', lw=1)
    ax.set_title(n, fontsize=9)
    ax.set_xlabel('senescence, days after 1 Apr 2026')
fig.suptitle('Senescence date of winter crops that are not canola-like or hay-cut'); fig.tight_layout()
fig.savefig(f'{ck.OUT}/07_senescence_hist.png', bbox_inches='tight')"""),
    ("code", "ck.save_layer('07_cereal', H[['box', 'pix', 'hay_cut', 'early_ripening']])"),
    ("md", """**Caveats.**
- *Early-ripening* means "ripened at least 20 days before the box median", nothing more.
- 10-day composites limit timing precision to about ±5 days.
- Oats grown for grain look like wheat, so only the hay part of oats is visible.
- A fast drop also happens when pulses or canola are sprayed with a desiccant before harvest, so some hay-cut pixels may be pulses."""),
    ("md", NO_LABELS), ("code", VALIDATE),
])

# ---------------------------------------------------------------- 08
nb("08_pulse_types.ipynb", [
    ("md", """# 08 · Pulse types: chickpea, lentil, faba bean, field pea, lupin

**Goal.** Say what can and cannot be said about *which* pulse grows where.

**What Sentinel-2 can and can't do here.** The five export pulses look alike from orbit: open, low canopies with similar seasons. Their spectral differences are small next to the effects of sowing date and paddock condition. Published work separates them only with field labels and dense time series, and even then only partly.

**What does help: location.** Each pulse is grown mainly in a few regions:

| Pulse | Main regions | Boxes here |
|---|---|---|
| Chickpea | Northern NSW, Darling Downs, Central Qld | chickpea_nsw_*, chickpea_qld_* |
| Lentil | SA (Yorke, Mid North), Vic Wimmera | lentil_* |
| Faba bean | SA, Vic, southern NSW | lentil_*, canola_nsw_riverina_temora |
| Field pea | SA, Vic, WA | lentil_*, barley_*_* |
| Lupin | WA northern and central wheatbelt | lupin_wa_mingenew, barley_wa_kellerberrin |

So the practical approach is in two steps:
1. Find pulse vs cereal (notebook 06, which needs labels).
2. Name the pulse from its region, refined by timing where regions overlap.

This notebook shows the timing evidence for step 2 in each region's candidate clusters."""),
    ("code", SETUP),
    ("code", """X = ck.load_layer('06_winter')
PRIOR = {'North (NSW, Qld)': 'chickpea', 'South (SA, Vic)': 'lentil / faba bean / field pea', 'West (WA)': 'lupin / field pea',
         'Riverina (NSW)': 'faba bean / field pea', 'Coastal Qld': '(few pulses)'}
t = X.groupby(['region', 'cluster']).agg(pixels=('pix', 'size'), peak=('peak', 'median'), greenup=('greenup_doy', 'median'),
                                          senesce=('senesce_doy', 'median'), ndre=('ndre_at_peak', 'median')).round(2)
t['share_of_region'] = (t.pixels / t.groupby(level=0).pixels.transform('sum')).round(2)
t['likely pulse if this cluster is pulse'] = [PRIOR[r] for r, _ in t.index]
t"""),
    ("code", """fig, ax = plt.subplots(figsize=(8, 5))
for reg, g in X.groupby('region'):
    m = g.groupby('cluster')[['peak', 'senesce_doy']].median(); s = g.groupby('cluster').size() / len(g)
    ax.scatter(m.senesce_doy, m.peak, s=s * 1500, alpha=.5, label=reg)
    for k, r in m.iterrows(): ax.annotate(str(k), (r.senesce_doy, r.peak), ha='center', va='center', fontsize=8)
ax.set_xlabel('median senescence (days after 1 Apr 2026)'); ax.set_ylabel('median peak NDVI'); ax.legend(fontsize=8)
ax.set_title('Winter candidate clusters (bubble size = share of region)'); fig.savefig(f'{ck.OUT}/08_cluster_bubbles.png', bbox_inches='tight')"""),
    ("md", """**What labels would add.**
- With labelled paddocks per pulse, a classifier trained on the notebook 06 features plus the full reflectance time series could be tested region by region.
- WorldCereal crop codes group all dry pulses under `1105*`, with individual pulses as separate codes. Their names are in the WorldCereal legend CSV, which is blocked from this session, so I have not checked which code is chickpea. If the ABARES polygons carry pulse-level codes, step 2 can be learned rather than assumed.
- Until then, the pulse type is the regional prior in the table above."""),
    ("md", NO_LABELS), ("code", VALIDATE),
])

# ---------------------------------------------------------------- 09
nb("09_combined_map.ipynb", [
    ("md", """# 09 · Combined candidate classes: winter 2026 and summer 2025/26

**Goal.** Merge notebooks 01–07 into candidate classes per cropland pixel, then summarise by box.

Many northern paddocks grow both a summer and a winter crop, so each pixel gets **two** classes, one per season. In each column, the first rule that matches wins.

| Winter 2026 class | From | Summer 2025/26 class | From |
|---|---|---|---|
| cane-like (Coastal Qld boxes only) | 05 | cane-like (Coastal Qld boxes only) | 05 |
| canola-like | 02 | rice-like | 03 |
| hay-cut | 07 | cotton-like / sorghum-like / weak summer crop / other summer green | 04 |
| early-ripening (barley, early pulses, early-sown wheat) | 07 | no summer crop | 01 |
| other winter crop (wheat, other cereals, other pulses) | 06 / 07 | | |
| no winter crop | 01 | | |

**Every class is an unvalidated candidate.** The tables are meant to be compared with ABARES and ABS area statistics by region once those can be fetched. They are not estimates in themselves."""),
    ("code", SETUP),
    ("code", """L = ck.load_layer('01_season').set_index(['box', 'pix']); L = L[L.season != 'not analysed']
def flag(step, col, fill=False):
    v = ck.load_layer(step).set_index(['box', 'pix'])[col].reindex(L.index)
    return v.fillna(fill).astype(bool) if fill is False else v
cane = flag('05_cane', 'cane_like') & L.region.eq('Coastal Qld')
win = L.season.isin(['winter', 'winter + summer']); sumr = L.season.isin(['summer', 'winter + summer'])
L['winter_class'] = np.select([cane, win & flag('02_canola', 'canola_like'), win & flag('07_cereal', 'hay_cut'),
                               win & flag('07_cereal', 'early_ripening'), win],
                              ['cane-like', 'canola-like', 'hay-cut', 'early-ripening', 'other winter crop'], 'no winter crop')
summer_group = ck.load_layer('04_summer').set_index(['box', 'pix']).group.reindex(L.index)
L['summer_class'] = np.select([cane, sumr & flag('03_rice', 'rice_like'), sumr & summer_group.notna()],
                              ['cane-like', 'rice-like', summer_group.fillna('')], 'no summer crop')
WO = ['other winter crop', 'early-ripening', 'hay-cut', 'canola-like', 'cane-like', 'no winter crop']
SO = ['cotton-like', 'sorghum-like', 'weak summer crop', 'rice-like', 'other summer green', 'cane-like', 'no summer crop']
ws = L.groupby(level=0).winter_class.value_counts(normalize=True).unstack().reindex(columns=WO).fillna(0)
ss = L.groupby(level=0).summer_class.value_counts(normalize=True).unstack().reindex(columns=SO).fillna(0)
print('Winter 2026, share of analysed cropland pixels'); display(ws.round(2))
print('Summer 2025/26, share of analysed cropland pixels'); display(ss.round(2))"""),
    ("code", """fig, axes = plt.subplots(1, 2, figsize=(18, 7), sharey=True)
ws.plot.barh(stacked=True, ax=axes[0], width=.85, color=plt.cm.tab10(np.arange(len(WO)))); axes[0].set_title('Winter 2026 candidate classes')
ss.plot.barh(stacked=True, ax=axes[1], width=.85, color=plt.cm.Set2(np.arange(len(SO)))); axes[1].set_title('Summer 2025/26 candidate classes')
for ax in axes: ax.legend(fontsize=7, loc='lower right'); ax.set_xlabel('share of analysed cropland pixels')
fig.tight_layout(); fig.savefig(f'{ck.OUT}/09_class_shares.png', bbox_inches='tight')"""),
    ("code", """A = L.reset_index()
for col, order, cm, tag in [('winter_class', WO, plt.cm.tab10, 'winter'), ('summer_class', SO, plt.cm.Set2, 'summer')]:
    cmap = dict(zip(order, cm(np.arange(len(order)))))
    fig, axes = plt.subplots(4, 5, figsize=(20, 16))
    for ax, (n, g) in zip(axes.flat, A.groupby('box')):
        for c, gg in g.groupby(col): ax.scatter(gg.lon, gg.lat, s=1.5, color=cmap[c])
        ax.set_title(n, fontsize=8); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
    for ax in axes.flat[A.box.nunique():]: ax.axis('off')
    fig.legend(handles=[plt.Line2D([], [], marker='o', ls='', color=cmap[c], label=c) for c in order], loc='lower center', ncol=4, fontsize=9)
    fig.suptitle(f'{tag.title()} candidate classes, sampled pixels per 6 km box'); fig.savefig(f'{ck.OUT}/09_{tag}_maps.png', bbox_inches='tight')"""),
    ("code", """A[['box', 'region', 'pix', 'lon', 'lat', 'season', 'winter_class', 'summer_class']].to_csv(f'{ck.OUT}/09_crop_classes.csv.gz', index=False)
ws.round(4).to_csv(f'{ck.OUT}/09_winter_shares.csv'); ss.round(4).to_csv(f'{ck.OUT}/09_summer_shares.csv'); print('saved')"""),
    ("md", """**Next steps to turn candidates into a classifier.**
1. **Labels.** Run `pulses/fetch_worldcereal_aus.py` on a machine with normal internet to get the 2018–2023 WorldCereal and ABARES labels, then extract those years with `crops/s2multi.py`.
2. **Training.** Train a hierarchical model (season, then crop group, then crop) with the lucerne pipeline. Use the rules here as features, plus the reflectance time series.
3. **Testing.** Validate across years and regions, the same way as the lucerne paper.
4. **Scaling up.** Apply the model to 2026 and add up area by region, so it can be compared with ABARES crop reports."""),
    ("md", NO_LABELS), ("code", VALIDATE),
])
print("written to", NB)

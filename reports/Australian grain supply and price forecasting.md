# Satellites can predict Australian basis, not futures

An early satellite estimate of regional Australian supply is most likely to pay off in three places. The first is **local basis**, meaning port-zone and up-country cash prices minus offshore futures. The second is **regional spreads**, such as WA against the east coast or north against south. The third is **pulse cash prices** (chickpea, lentil, faba), where Australia is a dominant exporter and no futures market exists. It is very unlikely to forecast CBOT/Matif wheat or rapeseed futures, because Australia supplies only about **10–15% of world wheat exports**, and Northern Hemisphere, Black Sea, currency and macro shocks drive those contracts. The 2026–27 season shows the gap: CBOT wheat fell about **25% from its September peak**, but Australian physical prices held up, because wheat area fell about 15% and Asian buyers wanted a reliable origin. The supply picture is concentrated and volatile. ABARES' December 2026 forecast is a **68.9 Mt winter crop**: wheat 32.0 Mt, a record 20.5 Mt of barley, 8.6 Mt of canola and a record 2.65 Mt of lentils. State swings ranged from **SA +50% to Qld −44%**, and roughly 95% of lentils and chickpeas each come from one region. Your existing Sentinel-2 plus random-forest pipeline can be extended into an area stage, then a yield stage, then a price link. The window where it is most likely to beat ABARES runs from **late August to October**, before the December Crop Report, and is strongest for canola area, the north–south split, and pulses. One caveat governs everything below. **Official sites (agriculture.gov.au/ABARES, the ABARES PDF library, ASX Online) and several trade sites were blocked from this session**, so nearly every figure comes from search-engine snippets, not full tables. Several of those figures conflict, and the report flags each conflict. This is research, not financial advice.

## How the evidence was gathered and how far to trust it

Four research streams covered production geography, demand and supply chain, price formation, and supply-estimation methods. In all four, direct page fetches failed for agriculture.gov.au, daff.ent.sirsidynix.net.au (the ABARES PDF library), treasury.sa.gov.au (which mirrors ABARES PDFs), graincentral.com, farmweekly.com.au, world-grain.com, ukragroconsult.com, indiaseatradenews.com, asxonline.com and mdpi.com. Every number below is therefore what a search engine displayed as a summary of the cited page. The links point to the original pages so you can check them, but **no figure was checked against a full table**. The ABARES "State data underpinning" Excel workbook for each Crop Report is the authoritative state × crop table, and it should be the first thing downloaded once agriculture.gov.au is allowed in the session's network settings ([ABARES Crop Report hub](https://www.agriculture.gov.au/crop-report)). Where the notes include background knowledge that no source supported (for example, most winter-crop sowing months), the report labels it as unverified. A consolidated checklist of conflicts and checks is in the final section before the Conclusion.

## A 68.9 Mt winter crop is shifting south and into barley

### Supply by crop, 2026–27

ABARES' December 2026 Crop Report (No. 220, released 1 December) lifted the winter crop **13% from September to 68.9 Mt**, the third-largest on record. That is 10% above the 5-year average and 30% above the 10-year average ([ABARES Dec 2026](https://www.agriculture.gov.au/abares/research-topics/agricultural-outlook/australian-crop-report/december-2026); [Farm Weekly](https://www.farmweekly.com.au/story/9400982/abares-lifts-australias-winter-crop-forecast-to-689mt/)). The mix has changed sharply. **Wheat fell about 11% to 32.0 Mt, mainly because planted area dropped about 15%**, while barley reached a record **20.5 Mt** and canola **8.6 Mt**, the second-largest on record ([World Grain](https://www.world-grain.com/articles/23509-strong-yields-boost-australias-winter-crop-outlook)). The summer crop is forecast at about **4.2 Mt (−8%) on 1.3 Mha** ([Grain Central](https://www.graincentral.com/news/abares-lifts-summer-crop-forecast-800000t-to-4-2mt/)).

| Crop | 2026–27 forecast (latest found) | Main producing region(s) | Main outlet | Key source |
|---|---|---|---|---|
| Wheat | 32.0 Mt (−11%) | WA (largest), NSW, SA, Vic | ~22–25 Mt exported: Philippines, Indonesia, Yemen, East Africa; ~6.5 Mt domestic (feed, milling) | [ABARES Dec 2026](https://www.agriculture.gov.au/abares/research-topics/agricultural-outlook/australian-crop-report/december-2026); [USDA FAS](https://www.fas.usda.gov/data/australia-grain-and-feed-annual-9) |
| Barley | 20.5 Mt (record) | WA, SA, Vic, NSW | Record 11.48 Mt exported in 2025–26, >80% to China | [UkrAgroConsult](https://ukragroconsult.com/en/news/australian-barley-exports-reach-record-11-48-mln-tons/) |
| Canola | 8.6 Mt; WA 4.6 Mt per ABARES | WA (about half), NSW, Vic, SA | ~5.4 Mt exported; EU >55%, China returning (bulk only) | [UkrAgroConsult](https://ukragroconsult.com/en/news/australia-forecasts-record-canola-exports-amid-renewed-shipments-to-china/) |
| Sorghum | just over 2.5 Mt (−2%) on 692 kha | Qld Darling Downs, Central Qld, NSW Liverpool Plains | Domestic feedlots and export | [ABARES Ag Commodities PDF](https://daff.ent.sirsidynix.net.au/client/en_AU/search/asset/1038801/0/.pdf) |
| Rice | 207 kt (+16%) | NSW Riverina / Murray Valley (irrigated) | Mostly domestic and branded export | [Grain Central](https://www.graincentral.com/news/abares-lifts-summer-crop-forecast-800000t-to-4-2mt/) |
| Lentil | 2.65 Mt (record) | SA and Vic, about 95% | India, Bangladesh, Egypt; ~1.5 Mt exported in 2025–26 | [Grain Central](https://www.graincentral.com/news/pulse-update-weak-dollar-bolsters-markets/) |
| Chickpea | 1.05 Mt (down from ~2.19 Mt) | NSW and Qld, about 95.5% | India, Bangladesh, Pakistan | [Grain Central](https://www.graincentral.com/news/pulse-update-weak-dollar-bolsters-markets/); [UkrAgroConsult](https://ukragroconsult.com/en/news/abares-tips-record-lentil-crop-as-pulse-forecasts-lift/) |
| Faba bean | 878 kt | SA, Vic, NSW; small WA area | Egypt (weak demand in 2026) | [Grain Central](https://www.graincentral.com/news/pulse-update-weak-dollar-bolsters-markets/) |
| Lupin | ~1.05 Mt on ~600 kha (intermediate revision) | WA, 70–82% | Feed, export | [Grain Central](https://www.graincentral.com/news/abares-lifts-lentils-field-peas-other-major-pulses-cut/) |
| Field pea | ~236 kt (intermediate revision) | SA, Vic, WA (unverified) | India (tariff-dependent) | same |
| Mungbean | not found | Northern NSW and Qld, >95% | Export | [Collins & Norton](http://agronomyaustraliaproceedings.org/images/sampledata/specialpublications/Australian%20Agriculture%20in%202020%20web%20PDFs%20larger/Australian%20Agriculture%20in%202020%20Pt5Ch19.pdf) |
| Maize, oats, triticale | not found | — | — | gap |

**Oats, triticale, maize and mungbean have no 2026–27 figures in the notes.** Lupin and field pea come from an intermediate ABARES revision, not from December. These gaps need the ABARES workbook.

### Supply by state

Production has moved geographically. **SA (13.6 Mt, +50%) and Vic (14.1 Mt, +40%) are forecast at records, while NSW falls 21% to 14.8 Mt and Qld 44% to about 2.2 Mt after a dry northern planting.** WA is about 24 Mt (−12%) ([Farm Weekly](https://www.farmweekly.com.au/story/9400982/abares-lifts-australias-winter-crop-forecast-to-689mt/); [ABARES Dec 2026](https://www.agriculture.gov.au/abares/research-topics/agricultural-outlook/australian-crop-report/december-2026)). The national total barely moved on 2025–26's 68.4 Mt (later revised higher), but the state composition changed dramatically. For a price model, that composition matters more than the national headline, because it decides which port zones are long and which domestic buyers are short.

### Volatility in history and within a season

The history shows how volatile supply is. Winter crops set three consecutive records up to 2022–23 (wheat 39.2 Mt), then fell **32% to about 46.7 Mt in El Niño-hit 2023–24** (wheat about 26 Mt), then recovered to 68.4 Mt in 2025–26 on a record **25.2 Mha** of winter-crop area ([ABARES Mar 2024](https://www.agriculture.gov.au/abares/research-topics/agricultural-outlook/australian-crop-report/march-2024); [ABARES Mar 2026](https://www.agriculture.gov.au/abares/research-topics/agricultural-outlook/australian-crop-report/march-2026)). Revisions within a season are also large, and they have been consistently upward in recent good years. **2026–27 wheat went 26.7 Mt (June) → 29.9 Mt (September) → 32 Mt (December)**, and lentils went 2.21 → 2.25 → 2.65 Mt ([Grain Central](https://www.graincentral.com/?p=252271); [Grain Central](https://www.graincentral.com/?p=251350)). That pattern points to a testable hypothesis: ABARES June forecasts are conservative in good seasons. If that holds, it is a systematic surprise a satellite model could anticipate.

### Where each crop grows and when (crop calendar)

Pulses are the most geographically concentrated crops. Northern NSW and Qld grow more than 90% of chickpeas and more than 95% of mungbeans. SA and Vic grow about 95% of lentils. WA grows 70–82% of lupins ([Collins & Norton](http://agronomyaustraliaproceedings.org/images/sampledata/specialpublications/Australian%20Agriculture%20in%202020%20web%20PDFs%20larger/Australian%20Agriculture%20in%202020%20Pt5Ch19.pdf); [ABARES June 2026 via SA Treasury](https://treasury.sa.gov.au/__data/assets/pdf_file/0009/1418553/ABARES-Crop-Report-June-2026.pdf)). One regional rainfall anomaly therefore maps almost one-to-one onto national pulse supply. WA reports by **CBH/GIWA port zone (Geraldton, Kwinana, Albany, Esperance)**, and GIWA publishes monthly tonnage by zone and crop. In November 2026 GIWA put the WA crop at **23.32 Mt** and cut canola by 485,500 t ([Grain Central](https://www.graincentral.com/news/giwa-cuts-wa-production-forecast-canola-down-485500t/)).

On timing, winter crops are sown about **April–July and harvested October–January**, moving from Qld and northern NSW (September–November) south to SA, Vic and southern WA (December–January) ([GeoPard](https://geopard.tech/global-crop-calendar/)). Sorghum on the Darling Downs has a main planting window from mid/late August to October and a late window from late November to January, with harvest from about January to May ([NSW DPI](https://www.dpi.nsw.gov.au/__data/assets/pdf_file/0010/1487287/Optimising-sorghum-production-in-variable-climates.pdf); [GRDC Liverpool Plains](https://grdc.com.au/resources-and-publications/grdc-update-papers/tab-content/grdc-update-papers/2020/07/moving-summer-crop-sowing-early-or-late-risks-and-rewards-on-the-liverpool-plains)). The finer per-crop calendar the notes give is **unverified background knowledge** and should be checked against GRDC sowing guides:

- canola sown first, in April to early May;
- chickpeas in May–June, harvested October–November;
- lentils and faba beans in May–June, harvested October–December;
- mungbean sown November–February, harvested February–May;
- rice sown October–November, harvested March–May;
- maize mostly irrigated, sown September–December.

## Grain flows from paddock to port zone to China, the Philippines and India

### Export destinations and domestic feed demand

Australia exports most of its wheat, barley and canola and nearly all of its pulses, so most regional prices are set at **export parity**: the port price minus the cost of getting grain there. Destinations differ sharply by crop. **Wheat** is diversified. In the year to September, the Philippines (4.43 Mt), Indonesia (4.12 Mt) and Yemen (1.84 Mt) led about 22 Mt of exports ([Grain Central](https://www.graincentral.com/markets/australias-sep-wheat-exports-take-figure-for-year-to-21-96mt/)). **Barley** depends on one buyer: China took about **9.23 Mt of a record 11.48 Mt** in 2025–26 ([UkrAgroConsult](https://ukragroconsult.com/en/news/australian-barley-exports-reach-record-11-48-mln-tons/)). **Canola** goes mainly to the EU (Belgium and Germany), and China is back for controlled bulk cargoes but still restricts containerised canola ([Grain Central](https://www.graincentral.com/?p=251520)). **Lentils** go to India and Bangladesh, chickpeas to India, Bangladesh and Pakistan (with a pre-Ramadan peak), and faba beans to Egypt ([Grain Central](https://www.graincentral.com/?p=250020); [Austrade](https://www.austrade.gov.au/en/news-and-analysis/news/serving-up-australian-chickpeas-to-bangladesh-during-ramadan)).

The main exception to export parity is **east-coast feed demand**. Feedlots held a record **1.66 million head** in the June quarter of 2026, at 93% of capacity, and MLA noted that higher grain prices lifted feed costs ([MLA Lot Feeding Brief Q2 2026](https://www.mla.com.au/globalassets/mla-corporate/prices--markets/documents/trends--analysis/lot-feeding-brief/lot-feeding-brief-q2-2026.pdf)). USDA reports unusually heavy use of wheat in place of feed barley in 2025–26, with domestic wheat use normalising to **6.5 Mt** in 2026–27 ([USDA FAS](https://www.fas.usda.gov/data/australia-grain-and-feed-annual-9)). ABARES explicitly cites domestic feed competition as a reason export prices for wheat, barley and sorghum rise in 2026–27 ([ABARES Dec 2026 Outlook](https://www.agriculture.gov.au/abares/research-topics/agricultural-outlook/december-2026)).

The structural consequence matters for the model. WA grain has little nearby demand and trades almost purely at export parity. Grain in Qld, northern NSW and the Riverina sits near the feedlots, so it can flip to **domestic or import parity** when its own region is short. 2026–27 is such a year: Qld output fell 44% while feedlots stayed near capacity.

### Handlers, freight and basis

Three handlers control most port capacity: **CBH in WA, Viterra in SA and Vic** (more than 90% of SA port capacity), and **GrainCorp in Qld, NSW and Vic** (nearly all Qld bulk export capacity). Most of their ports operate under ACCC-approved access undertakings or codes ([GRDC 2018](https://grdc.com.au/resources-and-publications/grdc-update-papers/tab-content/grdc-update-papers/2018/03/are-australian-supply-chains-getting-cheaper); [ACCC](https://www.accc.gov.au/system/files/Bulk%20grain%20ports%20monitoring%20report%202018-19_0.pdf)).

Farm-gate price is approximately port price minus supply-chain costs. For grain 200 km from port, those costs start at **A$60–75/t** (a dated 2018 benchmark). AEGIC's October 2024 study finds port costs are about a third of the total, with transport and port charges generally the largest items ([GRDC 2018](https://grdc.com.au/resources-and-publications/grdc-update-papers/tab-content/grdc-update-papers/2018/03/are-australian-supply-chains-getting-cheaper); [AEGIC](https://www.aegic.org.au/wp-content/uploads/2024/10/The-cost-of-Australias-bulk-grain-export-supply-chains-Full-Report.pdf)). A GRDC worked example uses A$12/t cartage and A$22/t freight to port ([GRDC GrowNote Durum North](https://grdc.com.au/__data/assets/pdf_file/0037/369469/GrowNote-Durum-North-15-Marketing.pdf)). Grain Trade Australia publishes location-differential tables ([GTA Table 2](https://graintrade.org.au/wp-content/uploads/2024/11/Table-2.pdf)).

Pulses move largely in **containers** rather than bulk, so box availability is the relevant logistics constraint for them (general industry knowledge, not sourced here).

### Seasonal export pace and policy shocks

Exports peak in the six months after harvest. Monthly wheat shipments run about **2.0–2.6 Mt from December to May**, against roughly 1.1–1.8 Mt from August to November ([Grain Central Jan](https://www.graincentral.com/markets/australia-ships-2-61mt-jan-wheat-up-14pc-from-dec/); [Grain Central Nov](https://www.graincentral.com/markets/australia-ships-1-09mt-wheat-durum-in-november/)). Cumulative shipments measured against the forecast exportable surplus are therefore a usable January–May indicator of carry-out pressure and basis direction.

Three policy shocks matter most for 2026–27:

- **India's pulse tariffs.** Chickpeas and lentils pay 10%. Australian lentils pay a concessional rate within the ECTA quota of 150,000 t a year ([Grain Central](https://www.graincentral.com/markets/pulse-update-indias-tariff-talk-throttles-sales/); [USA Pulses](https://usapulses.org/wp-content/uploads/2026/02/USA-Pulses-India-White-Paper-.pdf)). Indian chickpea imports fell about 44% year on year in January–August 2026 ([Commodity Board](https://commodity-board.com/india-s-chickpea-market-imports-slump-weather-risks-build-for-rabi)).
- **China's buying of barley and canola.** China is the dominant barley buyer and is back for bulk canola (above).
- **Black Sea competition.** Black Sea disruption pushed Australian wheat export prices to a **3-year high in August 2026** ([S&P Global](https://www.spglobal.com/energy/en/news-research/latest-news/agriculture/082526-australian-wheat-export-prices-reach-3-year-high-on-black-sea-supply-disruption)). When that supply flows normally, Black Sea wheat undercuts ASW in Indonesia by at least US$10/t ([Argus](https://www.argusmedia.com/en/news-and-insights/latest-market-news/2822628-black-sea-wheat-pushes-australian-wheat-out-of-se-asia)).

## Australian prices are offshore futures plus a supply-driven basis

### How Australian grain prices are built

For wheat and canola, the Australian price is an **international futures price** (CBOT/KC/Matif wheat; Matif rapeseed for non-GM canola, ICE canola for GM) converted at the AUD exchange rate, **plus a local basis**. GRDC describes futures as making up most of the price and recommends managing the two components separately ([GRDC GrowNote Wheat South](https://grdc.com.au/__data/assets/pdf_file/0029/373916/GrowNote-Wheat-South-15-Marketing.pdf); [Mecardo](https://mecardo.com.au/prices-aligning-for-canola/)). ASX itself lists drought, El Niño and strong domestic and export demand as forces that strengthen Australian basis ([ASX](https://asx.com.au/content/dam/asx/markets/trade-our-derivatives-market/derivatives-market-overview/grains-derivatives/Trading-australian-wheat-basis-oct19.pdf)). Mecardo notes that canola basis to Matif "generally move[s] with production" ([StockCo/Mecardo](https://stockco.com.au/?p=21980)).

### History shows local supply moves basis

There is good historical evidence that **local supply shocks move basis even when futures do not**:

- **Drought (2018).** East-coast basis at Port Kembla and Newcastle reached "full drought levels, in excess of $100 per tonne", then fell sharply in early 2019 once the next harvest arrived ([Farm Online](https://www.farmonline.com.au/story/5946869/basis-lift-to-keep-grain-moving/); [Queensland Country Life](https://www.queenslandcountrylife.com.au/story/6550252/challenging-year-for-grain-market/)).
- **Record crop (2020–21).** Basis went negative, at **around minus A$20/t**, because the crop exceeded export capacity. That was one of only two negative-basis periods, with 2012 the other ([Mecardo](https://mecardo.com.au/?p=142334); [Grain Central](https://www.graincentral.com/markets/how-long-will-aussie-wheat-be-discounted/)).
- **December 2026.** CBOT wheat is down about 25% from its September peak, but Australian physical prices held ([Westpac, 8 Dec 2026](https://www.westpaciq.com.au/economics/2026/12/quarterly-agriculture-report-8-december-2026/)).

Basis is **non-linear**. It sits near export parity in normal years and jumps when a region switches to import parity. The most valuable state variable a supply model can produce is therefore a forecast of whether each zone will be at export parity or import parity: regional supply minus regional feed demand.

### Australia's weight in world markets, by crop

Australia's weight in world markets varies by crop, and that determines which price a supply signal can move:

- **Wheat:** about 10–15% of world exports, with a record 13.7% in 2022–23 ([DAFF](https://www.agriculture.gov.au/about/news/australian-wheat-export-snapshot-jan-23); [ANZ](https://www.ANZ.com/content/dam/anzcomau/pdf/ANZ-grains-update-july-2019.pdf)). That is enough to matter at the margin, but not enough to drive CBOT.
- **Barley:** 30–40% of world malting-barley trade and about 20% of feed-barley trade, per an undated source ([Miller Magazine](https://millermagazine.com/en/blog/australia-dominant-player-in-grain-markets-3491)). This gives Australia real influence on Chinese import pricing, but barley has no liquid benchmark.
- **Chickpeas:** Australia is the **world's largest exporter** ([DAFF](https://www.agriculture.gov.au/about/news/insight-australia-key-global-exporter-pulses)). Pulses have no futures. Their prices form in cash trade between Australian exporters and Indian, Bangladeshi and Egyptian importers. Indian tariffs, India's rabi crop and Canada's lentil and pea crops are the competing drivers. In December 2026, "Canadian lentils are available for considerably less than Australian" ([Grain Central](https://www.graincentral.com/?p=252451)).

### The ASX grain futures problem

ASX domestic futures cannot carry a trade. Sorghum futures were **delisted** after a review found no open interest. Every Eastern Australia feed barley contract closed with **zero traded volume on 20 October 2026**. ASX commissioned an independent review of wheat and barley futures after "several years of falling volumes, liquidity and open interest", and its outcome was not found ([Grain Central](https://www.graincentral.com/?p=167362); [Commodity Board](https://commodity-board.com/barley-market-softens-as-feed-grains-weigh-on-sentiment); [ASX notice Dec 2025](https://asxonline.com/public/notices/2025/december/1648.25.12.html)). An Australian supply edge must therefore be **expressed physically**: through the timing of forward contracts, storage and carry decisions, and CGX cash sales. It cannot be expressed as an ASX futures position.

## Satellites can beat ABARES between August and October

### What the evidence says about satellite price forecasting

The international evidence is encouraging but thin. USDA crop-production numbers move US futures, and the **August–September reports move them most** ([USDA ERS ERR-293](https://ers.usda.gov/media/8964/err-293.pdf?v=46240); [Lehecka 2014](https://ageconsearch.umn.edu/record/168261/files/JARE_Apr2014__6_Lehecka_pp88-105.pdf)). Piette (2019) shows that MODIS NDVI can partly forecast the *surprise* in USDA corn yield reports, and that this surprise signal correlates with futures reactions. The same study finds markets react rationally to official forecasts, and the author says methods need improvement before practical use ([Piette 2019](https://ageconsearch.umn.edu/record/309635/files/Piette_NCCC-134_2019.pdf)). A 2005 thesis found NDVI-based forecasts "may result in profitable soybean trades" in simulation, particularly when options limit downside ([Montana State](https://scholarworks.montana.edu/handle/1/1794)).

Two lessons follow. Being right about the crop is not enough; the estimate must beat the **consensus** before the consensus is published. And **no study has tested satellite-informed trading of Australian grain or basis, or the price effect of ABARES releases**. You would be generating the first evidence yourself.

The consensus you are competing against is ABARES (quarterly), CSIRO's free fortnightly **Wheatcast** (descended from Graincast and its C-Crop model, "reasonably good from about August onwards"), GIWA's monthly port-zone reports, and commercial services ([CSIRO Graincast](https://research.csiro.au/digiscape/digiscapes-projects/forecasting-australias-national-grain-crop-yield); [GIWA](https://giwa.org.au/?p=3770)). National wheat is therefore the most crowded target. The least-watched targets are **regional splits, canola area, and pulses**.

### Stage 1: mapping crop area

The area stage extends your existing pipeline (`model/extract.py`, `features.py`, `train.py`, `s2lib.py`) from lucerne to winter crops. The closest template is a 2026 study by DPIRD-affiliated authors in WA. It used Sentinel-2 vegetation-index time series for 2020–2024 and classified wheat, barley, canola, lupins, pasture and fallow with cumulative-date random-forest-style models. Agreement exceeded **90% once data through August were included**. Per-class precision was **0.93 for canola, 0.82 for wheat and 0.71 for barley**. Canola separated reliably from mid-season, while wheat and barley needed later phenology ([Sharma et al. 2026, Remote Sensing 18:1653](https://www.mdpi.com/2072-4292/18/10/1653)).

Pulses are harder to map. Queensland's operational winter-crop maps report user's accuracy of 89% for cereals but only **73% for chickpea**, and "'Pulse' is often misclassified as 'Cereal'" ([Qld Govt crop mapping](https://www.qld.gov.au/environment/land/management/mapping/statewide-monitoring/crops)). Pulse area should therefore come from bias-corrected classifier output calibrated to ABS SA2 totals, not raw pixel counts. Earlier MODIS work estimated total winter-crop area in July with regional R² = 0.96, one to two months before anthesis ([Potgieter et al.](https://modis.gsfc.nasa.gov/sci_team/pubs/abstract_new.php?id=00288)). Crop-versus-fallow area is available early; crop type is available later.

The supporting layers are:

- **ABARES CLUM 2023 (50 m)** as a cropping mask ([DEA](https://knowledge.dea.ga.gov.au/data/external-data/abares-clum-2023/));
- **CSIRO ePaddocks** field boundaries for object-based classification (paid; [CSIRO AgData Shop](https://agdatashop.csiro.au/epaddocks-v2));
- ESA WorldCereal layers, usable as features or masks but not as wheat-, barley- or canola-specific maps ([ESSD 2023](https://essd.copernicus.org/articles/15/5491/2023/)).

For ground truth, use harvester yield maps, Qld and DPIRD survey points, Street View, and ABS SA2 area totals.

### Stage 2: forecasting yield

The yield stage combines a physical ceiling with machine learning. French–Schultz gives water-limited potential as (April–October water use − 110 mm) × 20 kg/ha/mm. Sadras and Angus revised this to 22 kg/ha/mm above 60 mm. Farmers achieve about 47–60% of that potential ([CSIRO AR9840743](https://publish.csiro.au/AR/AR9840743); [Harries et al.](https://publish.csiro.au/cp/Fulltext/CP21745)). Satellite-plus-climate machine learning for Australian wheat reaches about **75% accuracy (R² about 0.73–0.77) roughly two months before maturity** at statistical-division scale, and climate data add skill beyond imagery alone ([Cai et al. 2019](https://portal.fis.tum.de/en/publications/integrating-satellite-and-climate-data-to-predict-wheat-yield-in-/); [Kamir et al. 2020](https://agris.fao.org/search/en/records/65df3bab4c5aef494fe12365)).

The model inputs per region are:

- rainfall to date (SILO);
- root-zone soil moisture at sowing (AWRA-L);
- the Sentinel-2 NDVI/EVI integral and the peak around flowering;
- counts of frost and heat days in September–October;
- the French–Schultz potential.

Train on ABS SA2 yields and validate against ABARES state figures and GIWA port zones. BoM's ACCESS-S2 rainfall forecasts still show limited skill for south-west WA growing-season rainfall ([ES24004](https://publish.csiro.au/ES/fulltext/ES24004)). Represent the rest of the season as an ensemble of rainfall terciles rather than a point forecast. That gives you a production distribution, not a single number.

### Stage 3: linking supply to price

The price link should target **basis and spreads, not futures**. For each zone and crop, compute the forecast surplus: production minus domestic use (feedlot demand for the eastern zones), measured against port capacity and export pace. Then regress port-zone basis (cash price minus AUD-converted CBOT or Matif) on the surplus forecast, the ABARES consensus, and the forecast's surprise relative to that consensus. Add features for:

- an export-parity or import-parity regime flag;
- the Black Sea–ASW spread (wheat);
- China buying pace (barley, canola);
- the Indian tariff regime and rabi crop (pulses);
- the size of Canada's lentil and pea crops.

Free price series exist to back-test this: ABARES weekly prices (APW and ASW wheat FOB Port Adelaide; A$433.51/t on 18 November 2026), CGX daily port-zone reports, the Grain Central market wire, and Mecardo basis-percentile PDFs ([ABARES prices](https://www.agriculture.gov.au/abares/data/weekly-commodity-price-update/australian-agricultural-prices); [CGX](https://www.cleargrain.com.au/blog/post/grain-report-friday-20th-december); [Mecardo](https://mecardo.com.au/wp-content/uploads/2023/04/Oilseed-Percentiles-April-2023.pdf)). Long port-zone histories may require paid services; their availability and cost were not confirmed.

Data access is not a bottleneck. Sentinel-2 L2A is free on Element 84 Earth Search (AWS) and as DEA Collection 3 ARD under CC-BY 4.0 ([Earth Search](https://github.com/Element84/earth-search); [DEA](https://knowledge.dea.ga.gov.au/data/product/dea-surface-reflectance-sentinel-2a-msi/)). The grain belt covers a few hundred tiles, which is feasible per season on one cloud VM if you work with paddock-level composites.

### Season timeline: when a satellite forecast can beat ABARES

| Window | What the satellite model can know | Official consensus at that point | Edge? | Best price target |
|---|---|---|---|---|
| Feb–May | Planting intentions (relative prices), autumn break, stored soil moisture | ABARES March report (previous season) | Low–moderate: area substitution, e.g. 2026 wheat → barley/lentil | Pulse new-crop bids, canola vs wheat spread |
| Jun–Jul | Crop vs fallow area (Potgieter-style), early vigour, northern chickpea area | ABARES June (historically conservative in good years) | Moderate: regional area, especially north vs south | East-coast feed basis, chickpea cash |
| Late Aug–Sep | **Canola area reliable (precision ~0.93); yields forecastable ~2 months out in the north** | CSIRO Wheatcast fortnightly; ABARES September (early Sep) | **Highest, just before and after ABARES September** | Canola basis to Matif; NSW/Qld wheat and sorghum basis; chickpea |
| Sep–Oct | Wheat/barley/pulse separation, spring frost and heat; southern yields ~2 months out | GIWA monthly; Wheatcast | **High: the window ABARES December resolves** | WA vs east spread, SA/Vic lentil and faba cash, barley basis |
| Nov–Jan | Harvest; receivals observable directly | GIWA, CBH and GrainCorp receivals, ABARES December | Low: hard data arrive | Export-pace and carry decisions |
| Jan–May | Sorghum, mungbean and rice area and yield (summer crop) | ABARES December and March | Moderate for sorghum (Darling Downs feed basis) | Qld/NSW feed-grain basis |

By crop, ranked from strongest to weakest expected signal-to-price link:

1. **Chickpea and lentil cash prices.** Concentrated production, Australia's large share of world trade, and no futures. The signal is diluted, though, by Indian policy.
2. **Canola basis to Matif.** It is mapped early and accurately, and basis moves with production.
3. **East-coast wheat, barley and sorghum feed basis.** Import parity is triggered by northern shortfalls.
4. **The WA–east wheat spread.**
5. **Barley prices into China.**
6. **CBOT/Matif futures.** Essentially no exploitable link.

Rice (irrigated, with known water allocations), oats, triticale, maize, field pea and lupin are low priority until their data gaps are closed.

## Conflicting figures and what to check first

Several figures conflict and must be resolved against primary data before they enter a model:

| Topic | Conflicting values | Likely cause | Check |
|---|---|---|---|
| 2026–27 wheat area fall | ~15% (Dec) vs 26% (Sep) | Different bases or revisions | ABARES Dec workbook |
| 2026–27 chickpea | 1.05–1.08 Mt from 732 kha (ABARES via Grain Central) vs 450 kt from ~345 kha (Sep report via Grain Central) | One may be NSW-only or a different crop year | ABARES Sep and Dec pulse tables ([SA Treasury mirror](https://treasury.sa.gov.au/__data/assets/pdf_file/0008/1446623/ABARES-Crop-Report-Sep-qtr-2026.pdf)) |
| WA canola 2026–27 | ABARES 4.6 Mt vs GIWA 4.1–4.2 Mt | Timing; GIWA has more harvest data | GIWA December report |
| 2025–26 barley baseline | 16.3 Mt (Mar 2026) vs ~16.9 Mt implied | Upward revision | ABARES June 2026 workbook |
| 2025–26 winter crop | 68.4 Mt vs >69 Mt implied by Dec 2026 wording | Later revision | ABARES historical series |
| Wheat exports, year to Sep | 21.96 Mt vs 23.49 Mt (incl. durum) | Different marketing years | ABS trade data |
| EU canola imports from Australia | 3.08 Mt vs 2.14 Mt | EU vs AU marketing year; arrival vs shipment | EC and ABS data |
| Lentil exports | 1.537 Mt (ABARES forecast) vs 1.66 Mt (2025–26); 1.155 vs 1.05 Mt (2024–25) | Forecast vs actual | ABS trade data |
| India yellow pea duty | 30% from 1 Nov 2025 vs duty-free to 31 Mar 2027 | Policy changes | Indian DGFT/CBIC notifications |
| Summer crop vs averages | 17% below 5-yr vs 8% above 10-yr | Both plausible | ABARES Dec PDF |
| Australia's wheat trade share | 10–15% vs 15–18% | Undated source | USDA PSD |
| Current price snippets | CGX APW1 Kwinana A$384/t dated "Friday 20th December" is probably 2024; "A$843/t" attributed to Westpac is implausible for wheat (likely canola) | Search mis-dating | Live CGX and ABARES weekly |

Beyond resolving these, the highest-value checks are:

- the ABARES December 2026 state data workbook, which fills the missing state × crop tables for oats, triticale, maize, mungbean, lupin and field pea;
- ABS Broadacre Crops at SA2 level for 2024–25, for model training ([ABS](https://www.abs.gov.au/statistics/industry/agriculture/australian-agriculture-broadacre-crops/2024-25));
- GIWA port-zone tonnages;
- the outcome of the ASX/GSX futures review;
- current India lentil and pea tariffs;
- a free source of historical port-zone cash prices.

## Risks and limits

Markets incorporate public information fast, and the commercial forecasters watching the same imagery reduce any edge over time. Most of the value lies in physical marketing decisions, which carry **production, basis, counterparty and storage risk**. Using your own analysis of public satellite data is generally not insider trading. That point comes from general knowledge, not a sourced legal opinion, so confirm it before any futures trading. Nothing here is financial advice.

## Conclusion

The useful reframe is that an Australian satellite model should forecast **the surprise relative to ABARES at regional resolution**, and turn it into **basis and spread** calls rather than futures calls. Australia's national crop tells a futures trader little. Its regional composition tells a physical buyer or seller a lot, because the north–south split, the export-parity-versus-feedlot regime and pulse concentration are exactly where national averages hide information and where no liquid hedge exists. 2026–27 shows this: falling CBOT, firm Australian physical prices, collapsing northern chickpea and record southern lentils were all visible in area and greenness by September, months before the December report confirmed them.

The practical next step is a back-test, not a production system. Extend the existing pipeline to WA port zones and to SA/Vic lentil regions for 2020–2025. Score each season's late-August to October estimate against the ABARES September and December numbers. Then test whether the forecast surprise explains subsequent changes in canola-to-Matif basis, east-coast wheat basis and lentil and chickpea cash prices. If the surprise does not lead those prices by at least a few weeks, the model still has value as a marketing and storage tool, but not as a price-anticipation edge.

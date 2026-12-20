"""Approximate pulse-growing regions as lon/lat boxes.

These boxes are rough stand-ins until ABS SA2/SA4 boundaries can be downloaded.
They cover the core of each district and include some non-crop land.
(lon_min, lat_min, lon_max, lat_max)
"""

REGIONS = {
    # Chickpea: about 95% of Australian chickpeas come from northern NSW and Queensland.
    "nsw_north_west_chickpea": (148.5, -31.8, 150.8, -28.8),   # Moree, Narrabri, Gunnedah, Liverpool Plains
    "qld_darling_downs_chickpea": (150.0, -28.6, 152.0, -26.8),
    "qld_central_highlands_chickpea": (147.5, -24.2, 149.5, -22.5),  # Emerald
    # Lentil: about 95% from SA and Victoria.
    "sa_yorke_mid_north_lentil": (137.3, -35.3, 138.8, -33.0),
    "vic_wimmera_mallee_lentil": (141.0, -37.0, 143.5, -35.0),
    # Lupin: 70-82% from WA.
    "wa_northern_wheatbelt_lupin": (114.8, -30.5, 117.0, -28.0),
}

PULSE_OF_REGION = {k: k.rsplit("_", 1)[1] for k in REGIONS}

"""Train + evaluate a lucerne vs non-lucerne classifier with positive-unlabelled (PU) learning.

Positives : pixels inside DLF lucerne paddocks (2025).
Unlabelled: background pixels around the paddocks and in cereal-belt districts (2025).
Known negatives for evaluation only: WorldCover trees/water/built-up pixels, and WorldCereal 2021 cereal
polygons scored with 2021 imagery (cross-year test).
PU correction (Elkan & Noto 2008): p(lucerne|x) = g(x) / c, c = mean g over held-out positives.
"""
import os, glob, json, sys
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import GroupKFold
import features as F

HERE = os.path.dirname(os.path.abspath(__file__))
RNG = np.random.default_rng(42)
PARAMS = dict(max_iter=300, max_leaf_nodes=15, learning_rate=0.05, min_samples_leaf=50, l2_regularization=1.0,
              early_stopping=False, random_state=42)
POS_CAP, BG_CAP, BLOCK_KM, NEG_BOOST = 300, 3000, 10, 3.0
THR = 0.5  # replaced by the operating point chosen below
CLEAN_P = 0.35
MAX_BELT, MAX_KNOWN = 0.05, 0.03
KNOWN_NEG_WC = {10: "tree_cover", 50: "built_up", 80: "water"}


def load():
    rows = []
    for p in sorted(glob.glob(os.path.join(HERE, "data", "*.npz"))):
        z = np.load(p)
        X, n = F.compute(z["ndvi"], z["ndre"], z["scl"] == 6, list(z["dates"]), str(z["start"]), str(z["end"]))
        d = pd.DataFrame(X, columns=F.NAMES)
        d["label"], d["fid"], d["wc"], d["lon"], d["lat"] = z["label"], z["fid"], z["wc"], z["lon"], z["lat"]
        d["box"], d["kind"], d["n_obs"] = os.path.basename(p)[:-4], str(z["kind"]), n
        rows.append(d)
    df = pd.concat(rows, ignore_index=True)
    df = df[df[F.NAMES].notna().all(1)].reset_index(drop=True)
    # 10 km spatial blocks on the box centre (all pixels of a box share a block)
    c = df.groupby("box")[["lon", "lat"]].transform("mean")
    kx = np.floor(c.lon * 111.32 * np.cos(np.radians(35)) / BLOCK_KM).astype(int)
    ky = np.floor(c.lat * 111.32 / BLOCK_KM).astype(int)
    df["block"] = kx.astype(str) + "_" + ky.astype(str)
    df["unit"] = np.where(df.label == 1, "DLF_" + (df.fid + 1).astype(str).str.zfill(3),
                 np.where(df.label == 2, "WC21_" + df.fid.astype(str), "px"))
    return df


def train_sample(df):
    """Cap pixels per paddock / per box and balance total weight of P and U."""
    tr = df[(df.kind != "wc21") & df.label.isin([0, 1])]
    pos = tr[tr.label == 1].groupby("unit", group_keys=False).apply(lambda g: g.sample(min(len(g), POS_CAP), random_state=1))
    bg = tr[tr.label == 0].groupby("box", group_keys=False).apply(lambda g: g.sample(min(len(g), BG_CAP), random_state=1))
    s = pd.concat([pos, bg])
    u = s.label == 0
    conf = u & ((s.kind == "belt") | s.wc.isin(list(KNOWN_NEG_WC)))
    wu = np.where(conf, NEG_BOOST, 1.0)
    w = np.where(s.label == 1, 0.5 / (s.label == 1).sum(), 0.5 * wu / wu[u.to_numpy()].sum()) * len(s)
    return s, w


def fit(s, w):
    m = HistGradientBoostingClassifier(**PARAMS)
    m.fit(s[F.NAMES].to_numpy(), s.label.to_numpy(), sample_weight=w)
    return m


def rules_baseline(d):
    """Approximation of the app's current hand-written rules (for comparison only)."""
    early = d[["ndvi_m05", "ndvi_m06"]].mean(1); late = d.ndvi_m11
    luc = ((d.green_share >= .5) & (d.n_cuts >= 2)) | ((early >= .45) & (late >= .55) & (d.ndvi_p10 >= .25))
    poss = ((d.green_share >= .35) & (d.n_cuts >= 1)) | ((early >= .40) & (late >= .50) & (d.ndvi_p10 >= .20))
    tree = (d.ndvi_p10 >= .45) & (d.ndvi_amp < .25)
    return ((luc | poss) & ~tree).astype(float)


def paddock_table(d, prob):
    u = d.assign(p=prob)[d.unit != "px"].groupby("unit").agg(p=("p", "mean"), n=("p", "size"), block=("block", "first"))
    return u


def main():
    df = load()
    print(f"pixels: {len(df):,}  positives {int((df.label==1).sum()):,} in {df[df.label==1].unit.nunique()} paddocks | "
          f"unlabelled {int((df.label==0).sum()):,} | 2021 cereal px {int((df.label==2).sum()):,} | blocks {df.block.nunique()}")
    blocks = df[df.kind != "wc21"].block.unique()

    def cv_round(exclude):
        """Spatial-block CV; positives in `exclude` are left out of training (and out of c)."""
        gkf = GroupKFold(n_splits=5)
        oof = pd.Series(np.nan, index=df.index); cs = []
        for k, (tri, tei) in enumerate(gkf.split(blocks, groups=blocks)):
            trb, teb = set(blocks[tri]), set(blocks[tei])
            trd = df[df.block.isin(trb) & ~df.unit.isin(exclude)]
            s, w = train_sample(trd)
            m = fit(s, w)
            te = df[df.block.isin(teb) & (df.kind != "wc21")]
            g = m.predict_proba(te[F.NAMES].to_numpy())[:, 1]
            oof[te.index] = g
            conf = (te.label == 1).to_numpy() & ~te.unit.isin(exclude).to_numpy()
            if conf.any(): cs.append(g[conf].mean())
        c = float(np.mean(cs))
        return (oof / c).clip(0, 1), c

    # round 1: all DLF paddocks as positives -> held-out probability per paddock
    p1, c1 = cv_round(set())
    pad1 = paddock_table(df[df.label == 1], p1[df.label == 1])
    doubtful = set(pad1[pad1.p < CLEAN_P].index)
    print(f"round 1: c={c1:.3f}; {len(doubtful)} of {len(pad1)} DLF paddocks look unlike the rest "
          f"(held-out p < {CLEAN_P}) -> set aside as doubtful labels for 2025")
    json.dump(sorted(doubtful), open(os.path.join(HERE, "doubtful_paddocks.json"), "w"))
    # round 2: retrain without the doubtful paddocks
    p_oof, c = cv_round(doubtful)
    print(f"round 2: PU constant c = {c:.3f}")
    global THR
    bg0 = df[(df.label == 0) & (df.kind != "wc21")]
    pad_all = paddock_table(df[df.label == 1], p_oof[df.label == 1])
    pad = pad_all[~pad_all.index.isin(doubtful)]
    sweep = []
    for t in np.round(np.arange(0.3, 1.0001, 0.05), 2):
        belt_crop = (p_oof[bg0[(bg0.kind == "belt") & (bg0.wc == 40)].index] >= t).mean()
        known = (p_oof[bg0[bg0.wc.isin(list(KNOWN_NEG_WC))].index] >= t).mean()
        sweep.append((t, (pad.p >= t).mean(), belt_crop, known))
    print("threshold | confident DLF paddocks found | cereal-belt cropland called lucerne | trees/built/water called lucerne")
    for r in sweep: print(f"   {r[0]:.2f}   |      {r[1]:5.1%}        |        {r[2]:5.1%}                       |     {r[3]:5.1%}")
    ok = [r for r in sweep if r[2] <= MAX_BELT and r[3] <= MAX_KNOWN]
    THR = float(ok[0][0]) if ok else float(sweep[-1][0])
    okp = [r for r in sweep if r[2] <= 0.10 and r[3] <= 0.06]
    THR_POSS = min(THR, float(okp[0][0])) if okp else THR
    print(f"operating point: threshold {THR:.2f} (lowest with cereal-belt cropland <= {MAX_BELT:.0%} and known non-crop <= {MAX_KNOWN:.0%})")

    res = {}
    # 1) recall on held-out DLF paddocks
    pd_tab = pad
    rec = (pd_tab.p >= THR).mean()
    res["paddock_recall_all104"] = float((pad_all.p >= THR).mean()); res["n_doubtful"] = len(doubtful)
    bs = [ (pd_tab[pd_tab.block.isin(RNG.choice(pd_tab.block.unique(), pd_tab.block.nunique()))].p >= THR).mean() for _ in range(1000)]
    rb = rules_baseline(df[df.label == 1])
    pd_rules = paddock_table(df[df.label == 1], rb); pd_rules = pd_rules[~pd_rules.index.isin(doubtful)]
    res["paddock_recall"] = rec; res["paddock_recall_ci"] = np.percentile(bs, [2.5, 97.5]).tolist()
    res["paddock_recall_rules"] = float((pd_rules.p >= 0.5).mean()); res["threshold"] = THR
    print(f"ALL 104 DLF paddocks called lucerne (held-out): {res['paddock_recall_all104']:.1%}; doubtful ones: {(pad_all[pad_all.index.isin(doubtful)].p >= THR).mean():.0%}")
    print(f"CONFIDENT DLF paddocks called lucerne (held-out blocks): model {rec:.1%} (95% CI {res['paddock_recall_ci'][0]:.0%}–{res['paddock_recall_ci'][1]:.0%}) | rules {res['paddock_recall_rules']:.1%}")
    print(f"pixel-level recall: model {(p_oof[df.label==1] >= THR).mean():.1%} | rules {rb.mean():.1%}")

    # 2) known negatives from WorldCover (2025 boxes, held-out predictions)
    bg = df[(df.label == 0) & (df.kind != "wc21")]
    rows = []
    for code, name in KNOWN_NEG_WC.items():
        sub = bg[bg.wc == code]
        if len(sub):
            rows.append((name, len(sub), (p_oof[sub.index] >= THR).mean(), rules_baseline(sub).mean()))
    print("\nKnown non-lucerne (WorldCover), share called lucerne:")
    for r in rows: print(f"  {r[0]:12s} n={r[1]:6d}  model {r[2]:.1%}  rules {r[3]:.1%}")
    res["known_neg"] = rows

    # 3) unlabelled background: estimated lucerne share by region type
    print("\nEstimated lucerne share of unlabelled land (held-out):")
    for kind, name in (("dlf", "around DLF paddocks"), ("belt", "cereal-belt districts")):
        sub = bg[bg.kind == kind]
        for wcode, wname in ((40, "cropland"), (30, "grassland")):
            ss = sub[sub.wc == wcode]
            if len(ss):
                print(f"  {name:22s} {wname:9s} n={len(ss):6d}  model {(p_oof[ss.index] >= THR).mean():.1%}  rules {rules_baseline(ss).mean():.1%}")
    for b in sorted(bg[bg.kind == "belt"].box.unique()):
        ss = bg[bg.box == b]; print(f"    {b:20s} model {(p_oof[ss.index] >= THR).mean():.1%}")

    # 4) final model on all 2025 data, then cross-year test on WorldCereal 2021 cereals
    s, w = train_sample(df[~df.unit.isin(doubtful)])
    m = fit(s, w)
    g_tr = m.predict_proba(df[df.label == 1][F.NAMES].to_numpy())[:, 1]
    wc21 = df[df.kind == "wc21"]
    p21 = (m.predict_proba(wc21[F.NAMES].to_numpy())[:, 1] / c).clip(0, 1)
    cer = paddock_table(wc21[wc21.label == 2], pd.Series(p21[wc21.label.to_numpy() == 2], index=wc21[wc21.label == 2].index))
    cer_rules = paddock_table(wc21[wc21.label == 2], rules_baseline(wc21[wc21.label == 2]))
    print(f"\nWorldCereal 2021 cereal paddocks (known non-lucerne, other year): {len(cer)} paddocks, "
          f"called lucerne: model {(cer.p >= THR).mean():.0%} likely, {(cer.p >= THR_POSS).mean():.0%} likely+possible (mean p {cer.p.mean():.2f}) | rules {(cer_rules.p >= .5).mean():.0%}")
    print("  per paddock p:", ", ".join(f"{k.split('_')[1]}:{v:.2f}" for k, v in cer.p.items()))
    res["wc21_fp"] = float((cer.p >= THR).mean()); res["wc21_n"] = len(cer)


    # export
    trees = []
    for pred in m._predictors:          # one tree per iteration (binary); leaf values already include the learning rate
        nd = pred[0].nodes
        leaf = nd["is_leaf"].astype(bool)
        trees.append({"f": nd["feature_idx"].astype(int).tolist(), "t": nd["num_threshold"].astype(float).tolist(),
                      "l": np.where(leaf, -1, nd["left"].astype(np.int64)).tolist(), "r": nd["right"].astype(np.int64).tolist(),
                      "v": nd["value"].astype(float).tolist()})
    raw0 = float(np.ravel(m._baseline_prediction)[0])
    model = {"type": "hgb-logistic", "features": F.NAMES, "lr": 1.0, "f32": True, "init": raw0, "trees": trees,
             "pu_c": c, "threshold": THR, "threshold_possible": THR_POSS, "min_obs": F.MIN_OBS, "train_window": "2025-01-01/2026-01-01",
             "metrics": {k: (v if not isinstance(v, list) or not v or not isinstance(v[0], tuple) else [list(map(lambda x: x if isinstance(x, str) else float(x), r)) for r in v]) for k, v in res.items()}}
    json.dump(model, open(os.path.join(HERE, "lucerne_model.json"), "w"), separators=(",", ":"))
    # parity reference: raw scores of the exported model for some rows
    ref = df.sample(500, random_state=3)
    np.savez(os.path.join(HERE, "parity_ref.npz"), X=ref[F.NAMES].to_numpy(), g=m.predict_proba(ref[F.NAMES].to_numpy())[:, 1])
    print(f"\nSaved lucerne_model.json ({os.path.getsize(os.path.join(HERE, 'lucerne_model.json'))/1024:.0f} KB)")
    df.assign(p_oof=p_oof).to_parquet(os.path.join(HERE, "pixels_oof.parquet")) if "--save" in sys.argv else None


if __name__ == "__main__":
    main()

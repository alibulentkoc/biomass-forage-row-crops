"""
Lab 6 — Biomass Mapping and Uncertainty (capstone-grade)

The payoff lab: take plot samples, fit a model, apply it to every pixel, and produce a
biomass map that is HONEST about where it should not be trusted.

Deliberately teaches four things most published biomass maps get wrong:
  1. Random CV can inflate accuracy on spatially autocorrelated data.
     -> we run random k-fold AND spatial-block CV side by side and compare.
  2. NOT ALL UNCERTAINTY LAYERS ARE INFORMATIVE. This is the centrepiece.
     -> we build TWO uncertainty layers and test each against real error:
          (a) random-forest tree disagreement (the popular default), and
          (b) a dissimilarity index (DI): scaled feature-space distance to the
              nearest training plot, after Meyer & Pebesma's "area of
              applicability" idea (Methods Ecol. Evol., 2021).
        On this field, (a) is nearly USELESS and (b) works. Students see that a
        plausible-looking uncertainty map can be pure decoration, and learn to
        test the layer instead of trusting it.
  3. Models must not be extrapolated outside their training envelope.
     -> we mask pixels whose index values fall outside the sampled range.
  4. Sampling design determines map quality more than model choice does.
     -> the exercises at the bottom make students prove this to themselves.

Simulates a realistic workflow: you do NOT get a biomass truth surface in real life.
We sample n plots from the field (that is your clip-and-weigh), fit on ONLY those, and
use the withheld truth surface purely to SCORE the map at the end — a luxury the
lab exists to let students experience once.

Run:
    python labs/lab6_biomass_mapping/lab6_mapping.py
    python labs/lab6_biomass_mapping/lab6_mapping.py --n-plots 25   # try a thin sample

Outputs (labs/lab6_biomass_mapping/output/):
    biomass_map.tif        predicted dry biomass, kg/ha
    uncertainty_map.tif    2 bands: (1) RF tree SD, (2) dissimilarity index
    biomass_map.png        6-panel: prediction, both uncertainty layers, error,
                           extrapolation mask, and uncertainty-vs-error scatter
"""
import argparse
from pathlib import Path

import numpy as np
import rasterio
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.spatial import cKDTree
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import KFold, GroupKFold, cross_val_predict
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

ROOT = Path(__file__).resolve().parents[2]
SCENE = ROOT / "data" / "synthetic" / "field_s2_synthetic.tif"
TRUTH = ROOT / "data" / "synthetic" / "field_biomass_truth.tif"
OUT = Path(__file__).resolve().parent / "output"

FEATURES = ["NDVI", "GNDVI", "SAVI", "NDRE"]


def build_feature_stack(scene_path):
    """Read bands -> compute the index stack used as model covariates."""
    with rasterio.open(scene_path) as src:
        arr = src.read().astype("float32")
        profile = src.profile
    if np.nanmax(arr) > 1.5:
        arr = arr / 10000.0
    blue, green, red, rededge, nir = arr[0], arr[1], arr[2], arr[3], arr[4]

    eps = 1e-10
    feats = {
        "NDVI": (nir - red) / (nir + red + eps),
        "GNDVI": (nir - green) / (nir + green + eps),
        "SAVI": ((nir - red) / (nir + red + 0.5 + eps)) * 1.5,
        "NDRE": (nir - rededge) / (nir + rededge + eps),
    }
    stack = np.stack([feats[f] for f in FEATURES])  # (n_feat, H, W)
    return stack, profile


def sample_plots(stack, truth, n_plots, rng):
    """Simulate clip-and-weigh: n georeferenced plots, each an averaged 3x3 window
    (a quadrat is bigger than one 10 m pixel, and averaging mimics that)."""
    _, H, W = stack.shape
    rows = rng.integers(2, H - 2, size=n_plots)
    cols = rng.integers(2, W - 2, size=n_plots)

    X, y = [], []
    for r, c in zip(rows, cols):
        win = stack[:, r - 1:r + 2, c - 1:c + 2].reshape(len(FEATURES), -1).mean(axis=1)
        X.append(win)
        # field measurement error: clip-and-weigh is not perfect either (~8% CV)
        b = truth[r - 1:r + 2, c - 1:c + 2].mean()
        y.append(b * rng.normal(1.0, 0.08))
    return np.array(X), np.array(y), rows, cols


def metrics(y, p):
    return (
        np.sqrt(mean_squared_error(y, p)),
        mean_absolute_error(y, p),
        r2_score(y, p),
        float(np.mean(p - y)),
    )


def spatial_blocks(rows, cols, H, W, n_blocks=4):
    """Assign each plot to a spatial block (quadrant-style grid) so CV folds are
    geographically separated instead of interleaved."""
    rb = (rows / (H / n_blocks)).astype(int)
    cb = (cols / (W / n_blocks)).astype(int)
    return rb * n_blocks + cb


def dissimilarity_index(X_train, X_pred):
    """Per-pixel dissimilarity index (DI), after the 'area of applicability' idea
    of Meyer & Pebesma (Methods in Ecology and Evolution, 2021).

    Scale features, measure each pixel's distance to its NEAREST training plot in
    feature space, and normalise by the mean nearest-neighbour distance *within*
    the training set. So:
        DI ~ 0-1  -> this pixel looks like somewhere we actually sampled
        DI >> 1   -> this pixel is unlike anything we sampled; the model is guessing

    Unlike tree disagreement, this asks 'do I have support here?' rather than
    'do my trees happen to agree here?' -- which is why it tracks real error better.
    """
    sd = X_train.std(axis=0)
    sd[sd == 0] = 1.0
    Xt, Xp = X_train / sd, X_pred / sd

    tree = cKDTree(Xt)
    d_pred, _ = tree.query(Xp, k=1)          # distance to nearest training point
    d_self, _ = tree.query(Xt, k=2)          # k=2: skip self-match
    return d_pred / d_self[:, 1].mean()


def main():
    ap = argparse.ArgumentParser(description="Lab 6 — biomass mapping and uncertainty")
    ap.add_argument("--n-plots", type=int, default=60,
                    help="number of simulated clip-and-weigh plots (try 25 vs 120)")
    ap.add_argument("--seed", type=int, default=3)
    args = ap.parse_args()

    OUT.mkdir(exist_ok=True)
    rng = np.random.default_rng(args.seed)

    stack, profile = build_feature_stack(SCENE)
    with rasterio.open(TRUTH) as src:
        truth = src.read(1)
    _, H, W = stack.shape

    # ---- 1. sample plots (this is all the model is allowed to see) ----------
    X, y, rows, cols = sample_plots(stack, truth, args.n_plots, rng)
    print(f"Sampled {args.n_plots} plots from a {H}x{W} field "
          f"({args.n_plots / (H * W) * 100:.3f}% of pixels)")
    print(f"  measured biomass: {y.min():.0f} - {y.max():.0f} kg/ha (mean {y.mean():.0f})")

    model = RandomForestRegressor(n_estimators=300, min_samples_leaf=2, random_state=1)

    # ---- 2. random CV vs spatial CV: the honesty check ----------------------
    print("\n" + "=" * 72)
    print("VALIDATION — random k-fold vs. spatial-block CV")
    print("=" * 72)

    p_rand = cross_val_predict(model, X, y, cv=KFold(5, shuffle=True, random_state=1))
    r_rmse, r_mae, r_r2, r_bias = metrics(y, p_rand)
    print(f"{'random 5-fold':<22}RMSE={r_rmse:7.0f}  MAE={r_mae:7.0f}  R2={r_r2:6.2f}  bias={r_bias:+7.0f}")

    groups = spatial_blocks(rows, cols, H, W)
    n_groups = len(np.unique(groups))
    if n_groups >= 3:
        p_spat = cross_val_predict(model, X, y, cv=GroupKFold(n_splits=min(5, n_groups)), groups=groups)
        s_rmse, s_mae, s_r2, s_bias = metrics(y, p_spat)
        print(f"{'spatial-block':<22}RMSE={s_rmse:7.0f}  MAE={s_mae:7.0f}  R2={s_r2:6.2f}  bias={s_bias:+7.0f}")
        gap = (s_rmse / r_rmse - 1) * 100
        print(f"\n  -> Spatial CV RMSE is {s_rmse - r_rmse:+.0f} kg/ha vs random ({gap:+.0f}%), "
              f"R2 {s_r2 - r_r2:+.2f}.")
        if gap > 15:
            print("     That is a large gap: random folds were leaking neighbouring plots into")
            print("     training and flattering the model. Report the SPATIAL number.")
        else:
            print("     The gap is small HERE -- plots were spread thinly over a smooth field,")
            print("     so random folds were not badly contaminated. Do not generalise from")
            print("     this: with clustered plots or a patchier field the gap widens sharply.")
            print("     Run the check every time; do not assume it is small.")

    # ---- 3. fit final model, predict every pixel ---------------------------
    model.fit(X, y)
    flat = stack.reshape(len(FEATURES), -1).T
    pred = model.predict(flat).reshape(H, W)

    # ---- 4. TWO competing uncertainty layers -------------------------------
    # (a) the popular default: disagreement among trees
    per_tree = np.stack([t.predict(flat) for t in model.estimators_])  # (n_trees, n_pix)
    tree_sd = per_tree.std(axis=0).reshape(H, W)
    # (b) feature-space support: distance to nearest training plot
    di = dissimilarity_index(X, flat).reshape(H, W)

    # ---- 5. extrapolation mask: outside the sampled feature envelope -------
    lo, hi = X.min(axis=0), X.max(axis=0)
    inside = np.ones(flat.shape[0], dtype=bool)
    for j in range(len(FEATURES)):
        inside &= (flat[:, j] >= lo[j]) & (flat[:, j] <= hi[j])
    extrap = (~inside).reshape(H, W)
    print(f"\n  -> {extrap.mean() * 100:.1f}% of pixels fall OUTSIDE the sampled index range.")
    print("     The model is extrapolating there. Mask them, or say so on the map.")

    # ---- 6. score the map against withheld truth ---------------------------
    m_rmse, m_mae, m_r2, m_bias = metrics(truth.ravel(), pred.ravel())
    print("\n" + "=" * 72)
    print("MAP ACCURACY vs. withheld truth surface (you never get this in real life)")
    print("=" * 72)
    print(f"{'whole map':<22}RMSE={m_rmse:7.0f}  MAE={m_mae:7.0f}  R2={m_r2:6.2f}  bias={m_bias:+7.0f}")
    in_mask = ~extrap
    if in_mask.any():
        i_rmse, i_mae, i_r2, i_bias = metrics(truth[in_mask], pred[in_mask])
        print(f"{'non-extrapolated':<22}RMSE={i_rmse:7.0f}  MAE={i_mae:7.0f}  R2={i_r2:6.2f}  bias={i_bias:+7.0f}")

    # ---- does either uncertainty layer actually predict error? -------------
    abs_err = np.abs(pred - truth)
    r_tree = np.corrcoef(tree_sd.ravel(), abs_err.ravel())[0, 1]
    r_di = np.corrcoef(di.ravel(), abs_err.ravel())[0, 1]

    print("\n" + "=" * 72)
    print("DO THE UNCERTAINTY LAYERS WORK? corr(layer, |actual error|)")
    print("=" * 72)
    print(f"{'RF tree disagreement':<28}r = {r_tree:+.3f}")
    print(f"{'dissimilarity index (DI)':<28}r = {r_di:+.3f}")
    print("\n  A useful layer is POSITIVELY correlated with real error. Near zero means")
    print("  the map has an uncertainty legend that tells you nothing.")
    if abs(r_tree) < 0.15 <= r_di:
        print(f"\n  -> Read that again: tree disagreement is ~useless here (r={r_tree:+.3f}),")
        print(f"     while DI works (r={r_di:+.3f}). Both would render as a plausible,")
        print("     colourful 'uncertainty map'. Only one carries information.")
        print("     This is the lab's main lesson: TEST your uncertainty layer against")
        print("     held-out error. Never ship one because it looks reasonable.")
        print("     Why the failure? Trees agree wherever the features are unambiguous --")
        print("     which is not the same question as 'did we sample anything like this?'")

    # error is not concentrated at high biomass here -- check and say so
    r_bio = np.corrcoef(truth.ravel(), abs_err.ravel())[0, 1]
    print(f"\n  corr(biomass, |error|) = {r_bio:+.3f} -> error is roughly homoscedastic;")
    print("  it is driven by sampling SUPPORT, not by how much biomass is present.")

    # ---- 7. write outputs --------------------------------------------------
    prof1 = dict(profile, count=1, dtype="float32")
    with rasterio.open(OUT / "biomass_map.tif", "w", **prof1) as dst:
        dst.write(pred.astype("float32"), 1)
        dst.set_band_description(1, "pred_dry_biomass_kg_ha")

    prof2 = dict(profile, count=2, dtype="float32")
    with rasterio.open(OUT / "uncertainty_map.tif", "w", **prof2) as dst:
        dst.write(tree_sd.astype("float32"), 1)
        dst.set_band_description(1, "rf_tree_sd_kg_ha")
        dst.write(di.astype("float32"), 2)
        dst.set_band_description(2, "dissimilarity_index")
    print(f"\nwrote {OUT / 'biomass_map.tif'}")
    print(f"wrote {OUT / 'uncertainty_map.tif'}  (band 1 = tree SD, band 2 = DI)")

    # ---- 8. figure ---------------------------------------------------------
    fig, axes = plt.subplots(2, 3, figsize=(17, 9.5))
    ax = axes.ravel()

    im0 = ax[0].imshow(pred, cmap="YlGn", vmin=0, vmax=truth.max())
    ax[0].scatter(cols, rows, s=16, c="k", marker="+", linewidths=0.9, label="sampled plots")
    ax[0].set_title(f"Predicted biomass (kg/ha) — {args.n_plots} plots", fontweight="bold")
    ax[0].legend(loc="lower right", fontsize=8)
    fig.colorbar(im0, ax=ax[0], fraction=0.046)

    im1 = ax[1].imshow(np.abs(pred - truth), cmap="inferno")
    ax[1].set_title("ACTUAL error |pred − truth|\n(the thing we want to predict)", fontweight="bold")
    fig.colorbar(im1, ax=ax[1], fraction=0.046)

    ax[2].imshow(extrap, cmap="Greys")
    ax[2].set_title(f"Extrapolation mask\n{extrap.mean()*100:.1f}% outside training range",
                    fontweight="bold")

    im3 = ax[3].imshow(tree_sd, cmap="magma")
    ax[3].set_title(f"Uncertainty A: RF tree SD\nr with error = {r_tree:+.3f}"
                    f"{'  ← uninformative' if abs(r_tree) < 0.15 else ''}",
                    fontweight="bold",
                    color=("firebrick" if abs(r_tree) < 0.15 else "black"))
    fig.colorbar(im3, ax=ax[3], fraction=0.046)

    im4 = ax[4].imshow(di, cmap="magma")
    ax[4].set_title(f"Uncertainty B: dissimilarity index\nr with error = {r_di:+.3f}"
                    f"{'  ← informative' if r_di >= 0.15 else ''}",
                    fontweight="bold",
                    color=("darkgreen" if r_di >= 0.15 else "black"))
    fig.colorbar(im4, ax=ax[4], fraction=0.046)

    # scatter: which layer tracks error?
    sub = np.random.default_rng(0).choice(abs_err.size, 4000, replace=False)
    e = abs_err.ravel()[sub]
    ax[5].scatter(tree_sd.ravel()[sub] / (tree_sd.max() + 1e-9), e, s=4, alpha=0.25,
                  label=f"tree SD (r={r_tree:+.2f})", color="firebrick")
    ax[5].scatter(di.ravel()[sub] / (di.max() + 1e-9), e, s=4, alpha=0.25,
                  label=f"DI (r={r_di:+.2f})", color="seagreen")
    ax[5].set_xlabel("uncertainty layer (normalised)")
    ax[5].set_ylabel("|actual error| (kg/ha)")
    ax[5].set_title("Does the layer track error?", fontweight="bold")
    ax[5].legend(markerscale=3, fontsize=9)
    ax[5].grid(alpha=0.3)

    for a in ax[:5]:
        a.axis("off")
    if abs(r_tree) < 0.15 <= r_di:
        verdict = "one uncertainty layer works; one does not"
    elif max(r_tree, r_di) < 0.15:
        verdict = ("neither uncertainty layer is informative here — "
                   "sampling is dense enough that error is mostly noise")
    else:
        verdict = "compare the uncertainty layers against actual error"
    fig.suptitle(f"Lab 6 — a biomass map and its honesty layers ({verdict})",
                 fontsize=15, fontweight="bold")
    fig.tight_layout()
    fig.savefig(OUT / "biomass_map.png", dpi=120, bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {OUT / 'biomass_map.png'}")

    # ---- 9. exercises ------------------------------------------------------
    print("\n" + "=" * 72)
    print("EXERCISES")
    print("=" * 72)
    print(" 1. Re-run with --n-plots 25, then 120. Plot map RMSE vs. n. Where does it")
    print("    stop improving? That elbow is your sampling-effort recommendation —")
    print("    a defensible answer to 'how many quadrats do I need?'")
    print(" 2. Watch what happens to r(DI, error) and to the extrapolation % as n rises.")
    print("    Explain the link between sampling coverage and map trustworthiness.")
    print(" 3. Both uncertainty layers render as attractive maps; one is noise. If you")
    print("    had no truth surface — i.e. in real life — how would you have caught")
    print("    that? (Hint: you have plots. What can you hold out?)")
    print(" 4. Re-run with --seed 7, 8, 9 at fixed n. How much does map RMSE move on")
    print("    sample luck alone? Report that spread when you report your accuracy.")
    print(" 5. Drop NDRE from FEATURES and re-run. Given Lab 3's saturation result,")
    print("    predict the effect before you run it, then check whether you were right.")
    print(" 6. The Koc lab found canopy HEIGHT beat spectral indices for alfalfa wet")
    print("    biomass (see references/lab_sources.md). This map has no height layer.")
    print("    What would you add, and which platform would you fly to get it?")


if __name__ == "__main__":
    main()

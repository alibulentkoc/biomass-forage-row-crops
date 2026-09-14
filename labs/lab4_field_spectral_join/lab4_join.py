"""
Lab 4 — Building the Field-Spectral Dataset (the join)

This is the hinge of the whole course. Labs 1-3 gave you (a) clip-and-weigh biomass and
(b) a multiband image with vegetation indices. Lab 5 needs them in ONE table: for each
field plot, its biomass AND the index values at that plot's location. Getting that join
right -- coordinate systems, date tolerance, GPS-vs-pixel, bad rows -- is where a
surprising number of real biomass studies quietly break.

Steps:
  1. Load the clip-and-weigh plots (lat/lon) and compute dry biomass in kg/ha.
  2. QA the field data: drop/repair the impossible rows (this is not optional).
  3. Reproject plot coordinates to the raster CRS (lat/lon -> UTM).
  4. Extract index values at each plot -- as a single pixel AND as a 3x3 mean, and
     compare (a quadrat is bigger than one 10 m pixel; which is the fairer covariate?).
  5. Apply a date tolerance between plot sampling and image acquisition.
  6. Write the model-ready table used by Lab 5.

Run:
    python labs/lab4_field_spectral_join/lab4_join.py
    python labs/lab4_field_spectral_join/lab4_join.py --date-tolerance 2 --window 1

Output:
    labs/lab4_field_spectral_join/output/model_ready.csv
    labs/lab4_field_spectral_join/output/join_map.png
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
from rasterio.transform import rowcol
from pyproj import Transformer
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
PLOTS = ROOT / "data" / "synthetic" / "field_plots.csv"
SCENE = ROOT / "data" / "synthetic" / "field_s2_synthetic.tif"
OUT = Path(__file__).resolve().parent / "output"
IMAGE_DATE = pd.Timestamp("2024-05-20")


# --- vegetation indices (same definitions as Lab 3) ------------------------
def indices_from_bands(blue, green, red, rededge, nir):
    eps = 1e-10
    return {
        "NDVI": (nir - red) / (nir + red + eps),
        "GNDVI": (nir - green) / (nir + green + eps),
        "SAVI": ((nir - red) / (nir + red + 0.5 + eps)) * 1.5,
        "NDRE": (nir - rededge) / (nir + rededge + eps),
    }


def qa_field_data(df):
    """Return (clean_df, report). Repairs what is safely repairable, drops the rest.
    Every action is logged -- silent cleaning is how bad rows sneak into a model."""
    report = []
    n0 = len(df)

    # duplicate plot_id -> keep first, flag
    dup = df["plot_id"].duplicated(keep="first")
    if dup.any():
        report.append(f"dropped {int(dup.sum())} duplicate plot_id row(s)")
        df = df[~dup].copy()

    # missing coordinates -> cannot join, drop
    miss = df["lat"].isna() | df["lon"].isna()
    if miss.any():
        report.append(f"dropped {int(miss.sum())} row(s) with missing coordinates")
        df = df[~miss].copy()

    # swapped fresh/dry (dry >= fresh is impossible) -> swap back
    swap = df["dry_weight_g"] >= df["fresh_weight_g"]
    if swap.any():
        report.append(f"repaired {int(swap.sum())} row(s) where dry >= fresh (swapped back)")
        idx = df.index[swap]
        f = df.loc[idx, "fresh_weight_g"].values.copy()
        d = df.loc[idx, "dry_weight_g"].values.copy()
        df.loc[idx, "fresh_weight_g"] = d
        df.loc[idx, "dry_weight_g"] = f

    report.append(f"{len(df)}/{n0} plots pass field QA")
    return df.reset_index(drop=True), report


def main():
    ap = argparse.ArgumentParser(description="Lab 4 — field-spectral join")
    ap.add_argument("--window", type=int, default=1,
                    help="half-window for pixel extraction: 0=single pixel, 1=3x3 mean")
    ap.add_argument("--date-tolerance", type=int, default=5,
                    help="max |days| between plot date and image date to keep a plot")
    args = ap.parse_args()

    OUT.mkdir(exist_ok=True)

    # ---- 1. load plots, compute biomass -----------------------------------
    df = pd.read_csv(PLOTS)
    print(f"loaded {len(df)} raw field plots")

    # dry biomass kg/ha from a quadrat dry weight:
    #   g per m2 = dry_g / quadrat_m2 ;  kg/ha = g/m2 * 10
    df["dry_biomass_kg_ha"] = df["dry_weight_g"] / df["quadrat_m2"] * 10.0
    df["moisture_pct"] = (1 - df["dry_weight_g"] / df["fresh_weight_g"]) * 100

    # ---- 2. QA -------------------------------------------------------------
    df, report = qa_field_data(df)
    print("\nfield QA:")
    for line in report:
        print(f"  - {line}")

    # ---- 3. date tolerance -------------------------------------------------
    df["date"] = pd.to_datetime(df["date"])
    df["days_from_image"] = (df["date"] - IMAGE_DATE).dt.days.abs()
    keep = df["days_from_image"] <= args.date_tolerance
    print(f"\ndate tolerance +/-{args.date_tolerance} d: "
          f"keeping {int(keep.sum())}/{len(df)} plots")
    df = df[keep].reset_index(drop=True)

    # ---- 4. reproject plot coords to raster CRS ---------------------------
    with rasterio.open(SCENE) as src:
        arr = src.read().astype("float32")
        if np.nanmax(arr) > 1.5:
            arr = arr / 10000.0
        transform = src.transform
        raster_crs = src.crs
        H, W = src.height, src.width

    to_raster = Transformer.from_crs("EPSG:4326", raster_crs, always_xy=True)
    xs, ys = to_raster.transform(df["lon"].values, df["lat"].values)

    # ---- 5. extract indices at each plot ----------------------------------
    blue, green, red, rededge, nir = arr[0], arr[1], arr[2], arr[3], arr[4]
    idx_bands = indices_from_bands(blue, green, red, rededge, nir)

    w = args.window
    recs, off_field = [], 0
    keep_rows, px_r, px_c = [], [], []
    for i, (x, y) in enumerate(zip(xs, ys)):
        r, c = rowcol(transform, x, y)
        if not (w <= r < H - w and w <= c < W - w):
            off_field += 1
            continue  # plot falls outside the image -> cannot join
        rec = {}
        for name, band in idx_bands.items():
            patch = band[r - w:r + w + 1, c - w:c + w + 1]
            rec[name] = float(np.mean(patch))          # windowed mean
            rec[name + "_center"] = float(band[r, c])  # single-pixel value
        recs.append(rec)
        keep_rows.append(i)
        px_r.append(r); px_c.append(c)

    if off_field:
        print(f"  dropped {off_field} plot(s) whose GPS falls outside the image extent")

    df = df.iloc[keep_rows].reset_index(drop=True)
    idx_df = pd.DataFrame(recs)
    model_ready = pd.concat([df, idx_df], axis=1)

    # ---- 4b. single-pixel vs windowed: how much does it matter? -----------
    for name in idx_bands:
        d = (model_ready[name] - model_ready[name + "_center"]).abs().mean()
        print(f"  {name}: mean |3x3 mean - single pixel| = {d:.4f}")

    # ---- 6. write the model-ready table -----------------------------------
    keep_cols = (["plot_id", "date", "lat", "lon", "days_from_image",
                  "dry_biomass_kg_ha", "moisture_pct"]
                 + list(idx_bands.keys()))
    model_ready[keep_cols].to_csv(OUT / "model_ready.csv", index=False)
    print(f"\nwrote {OUT / 'model_ready.csv'}  ({len(model_ready)} rows, ready for Lab 5)")

    # correlation preview (which index looks most promising here?)
    print("\ncorrelation with dry biomass (windowed indices):")
    for name in idx_bands:
        r = np.corrcoef(model_ready[name], model_ready["dry_biomass_kg_ha"])[0, 1]
        print(f"  {name:<6} r = {r:+.3f}")

    # ---- figure: plots over the NDVI layer --------------------------------
    fig, ax = plt.subplots(figsize=(8, 7))
    im = ax.imshow(idx_bands["NDVI"], cmap="RdYlGn")
    ax.scatter(px_c, px_r, s=40, c=model_ready["dry_biomass_kg_ha"],
               cmap="viridis", edgecolors="k", linewidths=0.6)
    ax.set_title("Lab 4 — clip-and-weigh plots joined to the image\n"
                 "(marker fill = measured biomass, background = NDVI)", fontweight="bold")
    ax.axis("off")
    fig.colorbar(im, ax=ax, fraction=0.046, label="NDVI")
    fig.tight_layout()
    fig.savefig(OUT / "join_map.png", dpi=120, bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {OUT / 'join_map.png'}")

    # ---- discussion --------------------------------------------------------
    print("\n" + "=" * 70)
    print("DISCUSSION")
    print("=" * 70)
    print(" 1. A 0.25 m2 quadrat is far smaller than a 100 m2 Sentinel-2 pixel. Which")
    print("    should the covariate be -- the single pixel, or a 3x3 mean? What does")
    print("    each assume about how representative your plot is of its surroundings?")
    print(" 2. You kept plots within +/-{} days of the image. Loosen it and you keep".format(args.date_tolerance))
    print("    more plots but the vegetation may have grown or been cut between dates.")
    print("    For a fast-growing 10-day alfalfa regrowth, what tolerance is defensible?")
    print(" 3. GPS scatter (~3 m) can push a plot centre into the neighbouring pixel.")
    print("    How does that interact with question 1, and with field edges?")
    print(" 4. In the Koc lab's UGV/UAV work the sensor was ON the plot, so this join")
    print("    problem largely disappears -- proximal sensing trades it for calibration")
    print("    effort instead. That trade-off is the bridge to Module 5.")


if __name__ == "__main__":
    main()

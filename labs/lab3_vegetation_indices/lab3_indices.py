"""
Lab 3 — Vegetation Index Calculation (NDVI, GNDVI, SAVI, EVI, NDRE)

Computes five vegetation indices from a Sentinel-2-style multiband raster, writes them
to GeoTIFF, renders a comparison figure, and quantifies INDEX SATURATION — the core
teaching point of this lab.

Two data paths:
  (A) OFFLINE (default): synthetic Sentinel-2-like scene from
      data/synthetic/field_s2_synthetic.tif. Always runs, no auth, no cloud gamble.
  (B) REAL Sentinel-2: point --scene at an L2A scene you export from the Copernicus
      Data Space Ecosystem or Earth Engine (see get_real_sentinel2_gee() below).
      Band order expected: B2, B3, B4, B5, B8.

Run:
    python labs/lab3_vegetation_indices/lab3_indices.py
    python labs/lab3_vegetation_indices/lab3_indices.py --scene /path/to/your_s2_l2a.tif

Outputs (written to labs/lab3_vegetation_indices/output/):
    indices.tif           5-band stack: NDVI, GNDVI, SAVI, EVI, NDRE
    index_maps.png        side-by-side index maps
    saturation.png        each index vs. biomass — where does it flatten?
"""
import argparse
from pathlib import Path

import numpy as np
import rasterio
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SCENE = ROOT / "data" / "synthetic" / "field_s2_synthetic.tif"
TRUTH = ROOT / "data" / "synthetic" / "field_biomass_truth.tif"
OUT = Path(__file__).resolve().parent / "output"


# ---------------------------------------------------------------------------
# Index definitions.
# Each takes reflectance (0-1) arrays and returns an index array.
# ---------------------------------------------------------------------------
def ndvi(red, nir):
    """Normalized Difference Vegetation Index. The workhorse — and the one that
    saturates first in dense forage/corn canopies."""
    return (nir - red) / (nir + red + 1e-10)


def gndvi(green, nir):
    """Green NDVI. Swaps red for green; more chlorophyll-sensitive, saturates
    slightly later than NDVI."""
    return (nir - green) / (nir + green + 1e-10)


def savi(red, nir, L=0.5):
    """Soil-Adjusted Vegetation Index. The L term suppresses soil-background
    influence — matters most at LOW cover (early regrowth, post-harvest)."""
    return ((nir - red) / (nir + red + L + 1e-10)) * (1 + L)


def evi(blue, red, nir, G=2.5, C1=6.0, C2=7.5, L=1.0):
    """Enhanced Vegetation Index. Uses blue to correct aerosol effects and is
    designed to resist saturation better than NDVI at high biomass."""
    return G * (nir - red) / (nir + C1 * red - C2 * blue + L + 1e-10)


def ndre(rededge, nir):
    """Normalized Difference Red Edge. Red edge keeps responding after red
    saturates — usually the best high-biomass and N-status index."""
    return (nir - rededge) / (nir + rededge + 1e-10)


INDEX_ORDER = ["NDVI", "GNDVI", "SAVI", "EVI", "NDRE"]


def compute_indices(bands):
    """bands: dict with blue, green, red, rededge, nir (reflectance 0-1)."""
    return {
        "NDVI": ndvi(bands["red"], bands["nir"]),
        "GNDVI": gndvi(bands["green"], bands["nir"]),
        "SAVI": savi(bands["red"], bands["nir"]),
        "EVI": evi(bands["blue"], bands["red"], bands["nir"]),
        "NDRE": ndre(bands["rededge"], bands["nir"]),
    }


def read_scene(path):
    with rasterio.open(path) as src:
        arr = src.read().astype("float32")
        profile = src.profile
    if arr.shape[0] < 5:
        raise SystemExit(f"Expected >=5 bands (B2,B3,B4,B5,B8); got {arr.shape[0]}")
    # Real S2 L2A products are often scaled integers (0-10000). Rescale if needed.
    if np.nanmax(arr) > 1.5:
        print("  note: values >1.5 detected — rescaling by 1/10000 (S2 L2A convention)")
        arr = arr / 10000.0
    bands = {
        "blue": arr[0], "green": arr[1], "red": arr[2],
        "rededge": arr[3], "nir": arr[4],
    }
    return bands, profile


# ---------------------------------------------------------------------------
# Saturation analysis — the point of the lab.
# ---------------------------------------------------------------------------
def saturation_report(indices, biomass):
    """Correlate each index with biomass over the FULL range vs. the HIGH-biomass
    half. An index that saturates loses correlation where it matters most."""
    flat_b = biomass.ravel()
    hi = flat_b > np.percentile(flat_b, 60)

    print(f"\n{'Index':<8}{'r (all)':>10}{'r (high biomass)':>20}{'drop':>10}")
    print("-" * 48)
    rows = []
    for name in INDEX_ORDER:
        v = indices[name].ravel()
        ok = np.isfinite(v) & np.isfinite(flat_b)
        r_all = np.corrcoef(v[ok], flat_b[ok])[0, 1]
        ok_hi = ok & hi
        r_hi = np.corrcoef(v[ok_hi], flat_b[ok_hi])[0, 1]
        drop = r_all - r_hi
        rows.append((name, r_all, r_hi, drop))
        print(f"{name:<8}{r_all:>10.3f}{r_hi:>20.3f}{drop:>10.3f}")

    worst = max(rows, key=lambda r: r[3])
    best = min(rows, key=lambda r: r[3])
    print(f"\n  -> saturates most: {worst[0]} (r drops {worst[3]:.3f} in the top 40% of biomass)")
    print(f"  -> holds up best:  {best[0]} (r drops only {best[3]:.3f})")
    return rows


def plot_index_maps(indices, path):
    fig, axes = plt.subplots(1, 5, figsize=(20, 4.2))
    for ax, name in zip(axes, INDEX_ORDER):
        im = ax.imshow(indices[name], cmap="RdYlGn")
        ax.set_title(name, fontsize=13, fontweight="bold")
        ax.axis("off")
        fig.colorbar(im, ax=ax, fraction=0.046, shrink=0.85)
    fig.suptitle("Vegetation indices over the same field — note the cut lane and wet patch",
                 fontsize=14)
    fig.tight_layout()
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)


def plot_saturation(indices, biomass, path):
    flat_b = biomass.ravel()
    idx = np.random.default_rng(0).choice(flat_b.size, size=6000, replace=False)
    fig, axes = plt.subplots(1, 5, figsize=(20, 4))
    for ax, name in zip(axes, INDEX_ORDER):
        v = indices[name].ravel()
        ax.scatter(flat_b[idx], v[idx], s=3, alpha=0.25, edgecolors="none")
        ax.set_title(name, fontsize=13, fontweight="bold")
        ax.set_xlabel("dry biomass (kg/ha)")
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("index value")
    fig.suptitle("Index vs. biomass — a curve that FLATTENS to the right is saturating",
                 fontsize=14)
    fig.tight_layout()
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)


def get_real_sentinel2_gee():
    """
    REAL-DATA PATH (run in Google Earth Engine / Colab, not here).

    Exports a 5-band S2 L2A clip in the band order this script expects.
    Requires: pip install earthengine-api ; ee.Authenticate() ; ee.Initialize(project='your-project')

        import ee
        ee.Initialize(project="your-project")

        aoi = ee.Geometry.Rectangle([-82.85, 34.66, -82.80, 34.70])  # your field

        img = (ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
                 .filterBounds(aoi)
                 .filterDate("2024-05-01", "2024-06-15")
                 .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 10))
                 .sort("CLOUDY_PIXEL_PERCENTAGE")
                 .first()
                 .select(["B2", "B3", "B4", "B5", "B8"])   # order matters
                 .clip(aoi))

        ee.batch.Export.image.toDrive(
            image=img, description="field_s2_l2a", folder="biomass_course",
            scale=10, region=aoi, fileFormat="GeoTIFF", maxPixels=1e9,
        ).start()

    Then: python lab3_indices.py --scene field_s2_l2a.tif
    Note B5 (red edge) is natively 20 m; Earth Engine resamples it to the 10 m
    export scale. Discuss with students what that resampling does and does not buy you.
    """
    raise NotImplementedError("See docstring — run this in Earth Engine, then pass --scene.")


def main():
    ap = argparse.ArgumentParser(description="Lab 3 — vegetation indices")
    ap.add_argument("--scene", default=str(DEFAULT_SCENE),
                    help="multiband raster, band order B2,B3,B4,B5,B8")
    args = ap.parse_args()

    OUT.mkdir(exist_ok=True)
    print(f"Reading scene: {args.scene}")
    bands, profile = read_scene(args.scene)

    indices = compute_indices(bands)
    print(f"Computed {len(indices)} indices over {bands['red'].shape} pixels")
    for name in INDEX_ORDER:
        v = indices[name]
        print(f"  {name:<6} min={np.nanmin(v):+.3f}  mean={np.nanmean(v):+.3f}  max={np.nanmax(v):+.3f}")

    # write the index stack
    stack_path = OUT / "indices.tif"
    prof = dict(profile, count=len(INDEX_ORDER), dtype="float32")
    with rasterio.open(stack_path, "w", **prof) as dst:
        for i, name in enumerate(INDEX_ORDER, start=1):
            dst.write(indices[name].astype("float32"), i)
            dst.set_band_description(i, name)
    print(f"\nwrote {stack_path}")

    plot_index_maps(indices, OUT / "index_maps.png")
    print(f"wrote {OUT / 'index_maps.png'}")

    # saturation analysis needs a biomass reference; only available offline
    if Path(args.scene) == DEFAULT_SCENE and TRUTH.exists():
        with rasterio.open(TRUTH) as src:
            biomass = src.read(1)
        saturation_report(indices, biomass)
        plot_saturation(indices, biomass, OUT / "saturation.png")
        print(f"wrote {OUT / 'saturation.png'}")
    else:
        print("\n(Using a real scene — no biomass truth surface, so no saturation plot.)")
        print(" With real data you'd join these index values to your CLIP-AND-WEIGH plots")
        print(" (Lab 4) and run the saturation check against measured biomass instead.")

    print("\n" + "=" * 70)
    print("DISCUSSION")
    print("=" * 70)
    print(" 1. Which index separates the cut lane and the wet patch most cleanly?")
    print(" 2. In the top 40% of biomass, which index has nearly stopped responding?")
    print("    That is saturation — and it is why a late-season NDVI map can look")
    print("    uniformly green over a field that is NOT uniformly productive.")
    print(" 3. SAVI's advantage shows at LOW cover, NDRE's at HIGH biomass. For a")
    print("    3-cut alfalfa season, when would you want each?")
    print(" 4. In the Koc lab's alfalfa work, canopy HEIGHT (delta-H) outperformed")
    print("    NDVI alone for wet biomass. Given these plots, why would a structural")
    print("    covariate beat a spectral one in a dense stand? (see references/)")


if __name__ == "__main__":
    main()

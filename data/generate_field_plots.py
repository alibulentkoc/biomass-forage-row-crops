"""
Generate a georeferenced clip-and-weigh plot table for Lab 4 (the field-spectral join).

These are the "ground truth" field records a crew would actually collect: a GPS point,
a sampling date, fresh and dry weights from a quadrat. Lab 4's job is to join them to
the Sentinel-2-style raster (data/synthetic/field_s2_synthetic.tif) to build a
model-ready table of biomass + vegetation indices.

To make the join REALISTIC (i.e. annoying in the ways real data is annoying), the plots:
  - are delivered in geographic coordinates (lat/lon, EPSG:4326) while the raster is in
    UTM 17N (EPSG:32617) -> students must reproject before joining
  - carry GPS scatter (a few metres) so a plot centre may not sit dead-centre in a pixel
  - were sampled a few days OFF the image date -> a date-tolerance decision
  - include a handful of deliberately bad rows (a plot outside the field, a swapped
    fresh/dry weight, a missing coordinate) for the QA step

Values are SYNTHETIC. The biomass at each plot is read from the Lab 6 truth surface so
that Lab 4's output is internally consistent with the raster the students will join to.

Run:
    python data/generate_field_plots.py
"""
import numpy as np
import pandas as pd
import rasterio
from rasterio.transform import xy
from pyproj import Transformer
from pathlib import Path

rng = np.random.default_rng(24)

ROOT = Path(__file__).resolve().parent
TRUTH = ROOT / "synthetic" / "field_biomass_truth.tif"
OUT = ROOT / "synthetic" / "field_plots.csv"

N_PLOTS = 80
IMAGE_DATE = pd.Timestamp("2024-05-20")   # the Sentinel-2 acquisition Lab 3 uses
QUADRAT_M2 = 0.25                          # 0.5 m x 0.5 m quadrat

with rasterio.open(TRUTH) as src:
    truth = src.read(1)
    transform = src.transform
    crs = src.crs                          # EPSG:32617
    H, W = truth.shape

# transformer: UTM (raster) -> lat/lon (what a GPS unit reports)
to_lonlat = Transformer.from_crs(crs, "EPSG:4326", always_xy=True)

rows = []
# sample interior pixels (avoid the very edge so a 3x3 read in Lab 6 stays valid)
rr = rng.integers(3, H - 3, size=N_PLOTS)
cc = rng.integers(3, W - 3, size=N_PLOTS)

for k, (r, c) in enumerate(zip(rr, cc)):
    # pixel centre in UTM, then add a few metres of GPS scatter
    x_utm, y_utm = xy(transform, r, c)
    x_utm += rng.normal(0, 3.0)            # ~3 m GPS scatter
    y_utm += rng.normal(0, 3.0)
    lon, lat = to_lonlat.transform(x_utm, y_utm)

    # biomass from the truth surface (dry kg/ha) with field/measurement noise
    dry_kg_ha = float(truth[r, c] * rng.normal(1.0, 0.07))
    dry_kg_ha = max(dry_kg_ha, 30.0)

    # convert to a plausible quadrat fresh+dry weight in grams
    # dry mass in quadrat (g) = dry_kg_ha * (kg/ha->g/m2: /10) * area(m2)
    dry_g = dry_kg_ha / 10.0 * QUADRAT_M2
    dmf = float(np.clip(rng.normal(0.25, 0.03), 0.15, 0.40))
    fresh_g = dry_g / dmf

    # sampling date: within a few days of the image
    offset = int(rng.integers(-4, 5))
    date = IMAGE_DATE + pd.Timedelta(days=offset)

    rows.append({
        "plot_id": f"P{k+1:03d}",
        "date": date.strftime("%Y-%m-%d"),
        "lat": round(lat, 6),
        "lon": round(lon, 6),
        "quadrat_m2": QUADRAT_M2,
        "fresh_weight_g": round(fresh_g, 1),
        "dry_weight_g": round(dry_g, 1),
    })

df = pd.DataFrame(rows)

# ---- inject deliberate QA problems for the Lab 4 cleaning step -------------
# (1) a plot whose GPS is clearly outside the field (fat-finger on longitude)
df.loc[7, "lon"] = df.loc[7, "lon"] + 0.05
# (2) a swapped fresh/dry (dry > fresh, physically impossible)
df.loc[19, "fresh_weight_g"], df.loc[19, "dry_weight_g"] = (
    df.loc[19, "dry_weight_g"], df.loc[19, "fresh_weight_g"]
)
# (3) a missing coordinate
df.loc[33, "lat"] = np.nan
# (4) a duplicate plot_id (data-entry slip)
df.loc[50, "plot_id"] = df.loc[49, "plot_id"]

df.to_csv(OUT, index=False)
print(f"wrote {len(df)} field plots -> {OUT}")
print(f"image date = {IMAGE_DATE.date()};  dates span "
      f"{df['date'].min()} to {df['date'].max()}")
print("\nInjected QA issues (for Lab 4): out-of-field GPS (row 7), swapped fresh/dry "
      "(row 19),\nmissing lat (row 33), duplicate plot_id (row 50).")
print("\nhead:")
print(df.head().to_string(index=False))

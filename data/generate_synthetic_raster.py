"""
Generate a synthetic Sentinel-2-like multiband raster over a mock forage field.

Purpose: make Labs 3 and 6 runnable offline, with no Earth Engine auth, no cloud-cover
gamble, and no large downloads. The band values are SYNTHETIC but physically plausible
(reflectance 0-1) and contain a real spatial biomass gradient plus management features
(a bare strip, a wet low-lying patch) so the indices and biomass maps show structure
worth interpreting.

Bands written (mirroring Sentinel-2 band names used in the labs):
    1 = B2  blue        (490 nm)
    2 = B3  green       (560 nm)
    3 = B4  red         (665 nm)
    4 = B5  red edge    (705 nm)
    5 = B8  NIR         (842 nm)

For real course delivery, swap this for an actual Sentinel-2 L2A scene
(Copernicus Data Space Ecosystem or Earth Engine) -- see lab3_indices.py.

Run:
    python data/generate_synthetic_raster.py
"""
import numpy as np
import rasterio
from rasterio.transform import from_origin
from pathlib import Path

rng = np.random.default_rng(11)

# --- field grid: 200 x 200 px at 10 m -> 2 km x 2 km ---
H, W = 200, 200
PIX = 10.0  # metres, matches Sentinel-2 10 m bands

yy, xx = np.mgrid[0:H, 0:W]

# --- underlying "true" biomass surface (kg dry/ha) -------------------------
# broad NW->SE productivity gradient
grad = (xx / W) * 0.55 + (1 - yy / H) * 0.45

# a couple of smooth productivity blobs (soil/fertility variation)
def blob(cy, cx, sy, sx, amp):
    return amp * np.exp(-(((yy - cy) ** 2) / (2 * sy ** 2) + ((xx - cx) ** 2) / (2 * sx ** 2)))

surface = grad + blob(60, 70, 28, 34, 0.30) + blob(150, 140, 22, 26, 0.22) - blob(120, 45, 18, 20, 0.18)

# correlated noise (smooth field texture, not white noise)
noise = rng.normal(0, 1, (H, W))
k = 7
kern = np.ones((k, k)) / (k * k)
pad = k // 2
noise_p = np.pad(noise, pad, mode="reflect")
smooth = np.zeros_like(noise)
for i in range(k):
    for j in range(k):
        smooth += noise_p[i:i + H, j:j + W] * kern[i, j]
surface = surface + smooth * 0.10

surface = (surface - surface.min()) / (surface.max() - surface.min())
biomass = 400 + surface * 5200.0  # kg dry/ha, ~400-5600 range

# --- management features -------------------------------------------------
# a harvested/bare strip (recently cut lane)
biomass[95:103, :] = rng.normal(180, 30, biomass[95:103, :].shape).clip(60, None)
# a wet low-lying patch with poor stand
wet = blob(165, 60, 12, 14, 1.0) > 0.55
biomass[wet] = biomass[wet] * 0.30 + 120

biomass = biomass.clip(50, None)

# --- map biomass -> reflectance (with realistic NDVI saturation) ----------
# fractional cover saturates as biomass rises
fcover = 1 - np.exp(-biomass / 2200.0)

# soil endmember reflectance
soil = {"blue": 0.11, "green": 0.15, "red": 0.20, "rededge": 0.24, "nir": 0.30}
# dense-vegetation endmember reflectance
veg = {"blue": 0.03, "green": 0.07, "red": 0.035, "rededge": 0.19, "nir": 0.48}

def mix(band):
    b = soil[band] * (1 - fcover) + veg[band] * fcover
    return (b + rng.normal(0, 0.006, b.shape)).clip(0.001, 1.0)

blue, green, red, rededge, nir = (mix(b) for b in ["blue", "green", "red", "rededge", "nir"])

# red edge keeps responding after red/NIR saturate -> makes NDRE the better
# high-biomass predictor, which is the teaching point of Lab 3
rededge = (rededge - 0.06 * (biomass / biomass.max())).clip(0.001, 1.0)

stack = np.stack([blue, green, red, rededge, nir]).astype("float32")

# --- write GeoTIFFs -------------------------------------------------------
out_dir = Path(__file__).resolve().parent / "synthetic"
out_dir.mkdir(parents=True, exist_ok=True)

# arbitrary but valid projected location (UTM 17N, upstate South Carolina area)
transform = from_origin(348000.0, 3860000.0, PIX, PIX)
profile = dict(
    driver="GTiff", height=H, width=W, count=5, dtype="float32",
    crs="EPSG:32617", transform=transform, compress="deflate",
)

scene = out_dir / "field_s2_synthetic.tif"
with rasterio.open(scene, "w", **profile) as dst:
    dst.write(stack)
    for i, name in enumerate(["B2_blue", "B3_green", "B4_red", "B5_rededge", "B8_nir"], start=1):
        dst.set_band_description(i, name)

# ground-truth biomass raster: used ONLY to score the map in Lab 6.
# In a real study this does not exist -- you have plot samples, not a truth surface.
truth_profile = dict(profile, count=1)
truth = out_dir / "field_biomass_truth.tif"
with rasterio.open(truth, "w", **truth_profile) as dst:
    dst.write(biomass.astype("float32"), 1)
    dst.set_band_description(1, "dry_biomass_kg_ha")

print(f"wrote {scene}")
print(f"wrote {truth}")
print(f"biomass kg/ha  min={biomass.min():.0f}  mean={biomass.mean():.0f}  max={biomass.max():.0f}")
ndvi = (nir - red) / (nir + red)
print(f"NDVI           min={ndvi.min():.3f}  mean={ndvi.mean():.3f}  max={ndvi.max():.3f}")

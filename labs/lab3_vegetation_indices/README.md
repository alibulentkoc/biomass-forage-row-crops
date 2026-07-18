# Lab 3 — Vegetation Index Calculation from Sentinel-2 (Intermediate)

Compute NDVI, GNDVI, SAVI, EVI, and NDRE from a Sentinel-2-style scene, map them, and
quantify **index saturation** — the single most consequential limitation in forage and
dense-canopy row-crop remote sensing.

## Run
```bash
python labs/lab3_vegetation_indices/lab3_indices.py                    # offline synthetic scene
python labs/lab3_vegetation_indices/lab3_indices.py --scene my_s2.tif  # your own S2 L2A clip
```
Requires: `numpy`, `rasterio`, `matplotlib`.

## Two data paths
- **Offline (default).** Uses `data/synthetic/field_s2_synthetic.tif` — a synthetic
  Sentinel-2-like scene (bands B2, B3, B4, B5, B8) over a mock forage field containing a
  productivity gradient, a freshly cut lane, and a wet low-lying patch. Always runs: no
  Earth Engine auth, no cloud-cover gamble, no large download. **Use this if a live pull
  fails mid-session.**
- **Real Sentinel-2.** See `get_real_sentinel2_gee()` in the script for a ready-to-paste
  Earth Engine export (`COPERNICUS/S2_SR_HARMONIZED`, bands in the required order). Export
  to Drive, then pass `--scene`. The script auto-detects the 0–10000 L2A scaling.

## Outputs (`output/`)
| file | contents |
|---|---|
| `indices.tif` | 5-band stack: NDVI, GNDVI, SAVI, EVI, NDRE |
| `index_maps.png` | side-by-side index maps over the field |
| `saturation.png` | each index vs. biomass — look for the curve flattening |

## Expected result (synthetic scene)
The saturation table compares each index's correlation with biomass over the **full range**
vs. the **top 40%** of biomass:

| Index | r (all) | r (high biomass) | drop |
|---|---|---|---|
| NDVI | 0.949 | 0.536 | 0.412 |
| GNDVI | 0.922 | 0.347 | 0.575 |
| SAVI | 0.952 | 0.605 | 0.347 |
| EVI | 0.942 | 0.377 | 0.565 |
| **NDRE** | **0.965** | **0.676** | **0.289** |

**NDRE holds up best; GNDVI and EVI degrade most.** Every index looks strong on the full
range (r > 0.92) — and that is the trap. Restricted to the biomass where a hay-cut or
grazing decision actually gets made, most of them fall apart.

> **Instructor note:** students who only read the "r (all)" column will conclude every index
> is fine. Push them to the second column. This is why a late-season NDVI map can look
> uniformly green over a field that is *not* uniformly productive.

## Teaching points
1. **Saturation is the headline.** NDVI is the default in most commercial tooling and the
   first to saturate. NDRE's red-edge band keeps responding after red reflectance bottoms out.
2. **SAVI and NDRE solve opposite problems.** SAVI suppresses soil background at *low* cover
   (early regrowth, post-harvest); NDRE resists saturation at *high* biomass. A 3-cut alfalfa
   season needs both, at different moments.
3. **Bridge to the lab's own research.** In the Koc lab's alfalfa work, canopy *height* (ΔH)
   outperformed NDVI alone for wet biomass (`references/lab_sources.md`). The saturation plots
   explain why: in a dense stand, structure still varies after spectra have flatlined. This
   motivates Module 5 (UAV-SfM, IMU-ski, stereovision) directly.
4. **B5 is natively 20 m.** Earth Engine will happily resample it to a 10 m export. Ask
   students what that does and does not buy them.

## Caveat on the synthetic scene
Reflectance is generated *from* a biomass surface using a saturating cover function, so
saturation is present **by construction** — it is there to be measured, not discovered.
Treat the magnitudes as illustrative. Run the same analysis against real clip-and-weigh
plots (Lab 4) before quoting numbers in a manuscript.

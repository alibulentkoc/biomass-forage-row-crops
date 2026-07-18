# Lab 6 — Biomass Mapping and Uncertainty (Advanced)

The payoff lab. Take plot samples, fit a model, predict every pixel, and produce a biomass
map that is **honest about where it should not be trusted**. This is the capstone rehearsal.

## Run
```bash
python labs/lab6_biomass_mapping/lab6_mapping.py                 # 60 plots (default)
python labs/lab6_biomass_mapping/lab6_mapping.py --n-plots 25    # thin sample
python labs/lab6_biomass_mapping/lab6_mapping.py --seed 7        # different sample luck
```
Requires: `numpy`, `rasterio`, `matplotlib`, `scipy`, `scikit-learn`.

## What it simulates
You do **not** get a biomass truth surface in real life. The script samples *n* plots from
the synthetic field (your clip-and-weigh, with ~8% measurement error baked in), fits on
**only those plots**, and uses the withheld truth surface purely to *score* the map at the
end — a luxury this lab exists to let students experience exactly once.

## Outputs (`output/`)
| file | contents |
|---|---|
| `biomass_map.tif` | predicted dry biomass, kg/ha |
| `uncertainty_map.tif` | band 1 = RF tree SD, band 2 = dissimilarity index |
| `biomass_map.png` | 6-panel: prediction, actual error, extrapolation mask, both uncertainty layers, and an uncertainty-vs-error scatter |

## The main lesson: not all uncertainty layers are informative

The lab builds **two** uncertainty layers and tests each against real error:

- **(A) RF tree disagreement** — the popular default. SD of predictions across trees.
- **(B) Dissimilarity index (DI)** — scaled feature-space distance to the nearest training
  plot, normalised by the mean within-training NN distance. After the "area of applicability"
  idea of Meyer & Pebesma (*Methods in Ecology and Evolution*, 2021).

At the default n=60:

```
RF tree disagreement        r = -0.004     <- uninformative
dissimilarity index (DI)    r = +0.515     <- informative
```

**Both render as attractive, plausible uncertainty maps. Only one carries information.**

Look at the **cut lane** in the figure: the actual-error panel shows it is a high-error zone.
DI flags it brightly. Tree-SD renders it near-black — *maximum confidence exactly where the
model is most wrong.* That single comparison is the lab.

Why tree-SD fails: trees agree wherever the features are unambiguous, which is **not** the
same question as "did we sample anything like this?" Error here is roughly homoscedastic
(`corr(biomass, |error|) ≈ -0.07`) — it is driven by sampling *support*, not biomass level.

> **Instructor note:** resist previewing the answer. Let students build both layers, eyeball
> them, pick a favourite, *then* run the correlation. The reversal does the teaching.

## Expected results — sampling effort (Exercise 1)

| n plots | map RMSE (kg/ha) | r(DI, error) |
|---|---|---|
| 15 | 447 | +0.72 |
| 25 | 395 | +0.37 |
| **60** | **327** | **+0.52** |
| 120 | 304 | +0.05 |
| 200 | 297 | −0.02 |

Two findings, both worth class time:
1. **RMSE has an elbow near n≈60.** Beyond it, more quadrats buy little. That elbow *is* a
   defensible answer to "how many samples do I need?" — the question every practitioner asks.
2. **DI's usefulness decays as n rises.** With dense sampling there is no unsampled feature
   space left, so DI has nothing to flag and error becomes mostly measurement noise.
   **Uncertainty layers matter most exactly when sampling is sparse** — i.e. in every real
   operational deployment. The script's narration adapts to whichever regime you land in.

## Other things the lab teaches
- **Random vs. spatial-block CV.** On this field the gap is small (~+4%) because plots are
  spread thinly over a smooth surface. The script says so rather than overclaiming — but
  the check must be run *every* time: with clustered plots or a patchier field the gap
  widens sharply.
- **Extrapolation masking.** ~18% of pixels at n=60 fall outside the sampled index range.
  Masking them improves RMSE (327 → 284) and bias (+47 → +6). Predicting there is guessing.
- **Sample luck.** Re-run with `--seed 7, 8, 9` at fixed n and report the spread alongside
  any accuracy figure.

## Bridge to the lab's research
Exercise 6 asks what is missing: this map has **no canopy-height layer**. The Koc lab found
height (ΔH, IMU-ski, UAV-SfM) beat spectral indices for alfalfa wet biomass — see
`references/lab_sources.md`. Students should arrive at "add a structural covariate, and here
is the platform I'd fly to get it," which hands off cleanly to the instrumentation course.

## Caveat
The synthetic field is smooth and its biomass→reflectance mapping is invertible by
construction, so absolute accuracies here are optimistic relative to a real pasture. The
*relative* lessons — saturation, extrapolation, which uncertainty layer works — are the
transferable part. Swap in real plots and a real scene before quoting any number.

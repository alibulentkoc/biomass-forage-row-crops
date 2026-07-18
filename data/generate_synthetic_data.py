"""
Generate a synthetic forage biomass dataset for teaching.

Structure and value ranges are modeled to RESEMBLE the Koc lab's forage-sensing
studies (alfalfa, bermudagrass, tall fescue; canopy-height + NDVI-derived
covariates -> wet and dry biomass). Values are SYNTHETIC and generated with
random noise for instructional use only -- they are NOT the real experimental
data from any thesis or paper. Replace with your own field data when available.

Relationships intentionally mirror published findings so the labs "behave" realistically:
  - change in canopy height (delta_h) is the strongest wet-biomass predictor
  - NDVI saturates at high biomass (added nonlinearity/plateau)
  - dry-matter fraction rises with temperature and varies by species
  - bermudagrass vegetation-coverage tracks biomass better than it does for alfalfa
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

species_params = {
    # species:        (n_plots, dh_mean_cm, dh_sd, wet_slope_kg_per_cm, base_dmf, ndvi_ceiling)
    "alfalfa":        (120, 18.0, 6.0, 210.0, 0.22, 0.86),
    "bermudagrass":   (136, 12.0, 4.5, 250.0, 0.28, 0.88),
    "tall_fescue":    (100, 15.0, 5.0, 190.0, 0.25, 0.84),
}

rows = []
for species, (n, dh_mean, dh_sd, wet_slope, base_dmf, ndvi_ceiling) in species_params.items():
    for i in range(n):
        plot_id = f"{species[:3].upper()}-{i+1:03d}"
        harvest_interval = int(rng.choice([10, 20, 30]))       # days, like the real cutting schedule
        tmax_c = float(np.clip(rng.normal(28, 5), 14, 40))     # max daily temp, deg C

        # change in canopy height (pre - post harvest), cm; grows with interval
        delta_h = float(np.clip(rng.normal(dh_mean * (harvest_interval / 20.0), dh_sd), 1.0, None))

        # wet biomass (kg/ha): mostly linear in delta_h + noise
        wet_biomass = wet_slope * delta_h + rng.normal(0, 350)
        wet_biomass = float(np.clip(wet_biomass, 150, None))

        # NDVI: increases with biomass but SATURATES (plateaus) at high biomass
        ndvi = ndvi_ceiling * (1 - np.exp(-wet_biomass / 3500.0)) + rng.normal(0, 0.02)
        ndvi = float(np.clip(ndvi, 0.15, 0.95))

        # vegetation coverage (%): tracks biomass well for bermudagrass, noisier for alfalfa
        vc_noise = 4.0 if species == "bermudagrass" else 11.0
        veg_coverage = float(np.clip(100 * (1 - np.exp(-wet_biomass / 3000.0)) + rng.normal(0, vc_noise), 5, 100))

        # dry matter fraction: rises with temperature, species-specific base
        dmf = base_dmf + 0.004 * (tmax_c - 25) + rng.normal(0, 0.02)
        dmf = float(np.clip(dmf, 0.12, 0.45))

        dry_biomass = float(wet_biomass * dmf)

        rows.append({
            "plot_id": plot_id,
            "species": species,
            "harvest_interval_days": harvest_interval,
            "tmax_c": round(tmax_c, 1),
            "delta_h_cm": round(delta_h, 2),
            "ndvi": round(ndvi, 3),
            "veg_coverage_pct": round(veg_coverage, 1),
            "wet_biomass_kg_ha": round(wet_biomass, 1),
            "dmf": round(dmf, 3),
            "dry_biomass_kg_ha": round(dry_biomass, 1),
        })

df = pd.DataFrame(rows)

# Inject a few realistic QA/QC issues for the Lab 1 / Lab 3 data-cleaning exercises:
#  - one unit error (delta_h recorded in mm instead of cm -> ~10x too big)
df.loc[5, "delta_h_cm"] = df.loc[5, "delta_h_cm"] * 10
#  - one impossible NDVI value
df.loc[42, "ndvi"] = 1.42
#  - one missing dry biomass
df.loc[77, "dry_biomass_kg_ha"] = np.nan

out = "/home/claude/biomass-forage-row-crops/data/synthetic/forage_biomass_synthetic.csv"
df.to_csv(out, index=False)
print(f"wrote {len(df)} rows -> {out}")
print(df.groupby('species')[['delta_h_cm','ndvi','wet_biomass_kg_ha','dry_biomass_kg_ha']].mean().round(2))

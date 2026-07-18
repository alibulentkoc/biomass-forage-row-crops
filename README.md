# Estimating Aboveground Biomass in Forage and Row-Crop Systems

A practical short course on estimating aboveground biomass (AGB) in forages and row crops using
field measurements, statistical modeling, and remote sensing — from clip-and-weigh sampling to
validated biomass prediction maps.

Built around a multi-year forage-sensing research lineage from the **Koc Forage Robotics Research
Group, Clemson University** (alfalfa, bermudagrass, tall fescue; UGV/UAV/IMU/stereovision sensing),
extended to row crops (corn, wheat) with public satellite data.

---

## Who this is for
Graduate students, agricultural researchers, extension professionals, and precision-agriculture
practitioners who need to go from *"how do I measure biomass in this field?"* to *"how do I build
and validate a biomass model I can defend in a thesis, report, or paper?"*

Pairs naturally with a companion **instrumentation/sensors course** (see the syllabus, Module 5 and
the Optional Extension Path).

## Repository layout
```
biomass-forage-row-crops/
├── README.md
├── LICENSE                         # see licensing note below
├── syllabus/
│   └── biomass_estimation_short_course.md   # full 12-section course design
├── modules/                        # 01–08, one folder per module
├── labs/                           # lab1–lab6, cumulative
├── data/
│   ├── generate_synthetic_data.py  # reproducible synthetic dataset generator
│   └── synthetic/
│       └── forage_biomass_synthetic.csv     # teaching dataset (SYNTHETIC)
├── capstone/
└── references/
    └── lab_sources.md              # the lab's works, mapped to modules/labs
```

## Getting started
1. Read `syllabus/biomass_estimation_short_course.md` for the full course.
2. See `references/lab_sources.md` for how each real study maps into the modules.
3. Regenerate the teaching dataset any time with:
   ```bash
   python data/generate_synthetic_data.py
   ```
4. Labs are designed for **Google Colab** (zero-install) or a local Python/R environment.

## Data note
The dataset in `data/synthetic/` is **synthetic** — generated with random noise to *resemble* the
structure and value ranges of the lab's real forage studies, with a few deliberate QA/QC errors for
the data-cleaning labs. It is **not** the real experimental data from any thesis or paper. Replace it
with your own field data (same column structure) when available. Real satellite imagery for the
remote-sensing labs is pulled live from the Copernicus Data Space Ecosystem / Google Earth Engine at
course time.

## Tools
Python (pandas, numpy, scikit-learn, xgboost, rasterio, geopandas, earthengine-api), R (tidymodels,
randomForest, terra, sf), QGIS, Google Earth Engine.

## Attribution
This course integrates and paraphrases methods and results from the works listed in
`references/lab_sources.md`, used with the authorization of the supervising author/co-author
(Dr. A. B. Koc). If you use this course, please cite the underlying research papers listed there.

## Licensing
- **Course text, syllabus, module content** (`syllabus/`, `modules/`, `references/`): CC-BY-4.0
- **Code, notebooks, scripts** (`labs/`, `data/*.py`): MIT

See `LICENSE` for details.

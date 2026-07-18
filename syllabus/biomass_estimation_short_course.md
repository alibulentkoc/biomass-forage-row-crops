# Estimating Aboveground Biomass in Forage and Row-Crop Systems
### A Practical Short Course: Field Measurement, Statistical Modeling, and Remote Sensing

---

## 1. Course Title

**Primary title:**
**"Estimating Aboveground Biomass in Forage and Row Crop Systems: From Field to Prediction Map"**

**Alternative titles:**
1. *Biomass Estimation for Agriculture: Field Sampling, Modeling, and Remote Sensing*
2. *From Clip-and-Weigh to Machine Learning: A Practical Course in Crop and Forage Biomass Estimation*
3. *Precision Biomass: Measuring, Modeling, and Mapping Aboveground Biomass in Agricultural Systems*

**Assumption:** This is designed as a standalone methods course. It pairs naturally with (but does not require) a separate instrumentation/sensors course — see Section 12 for how the two connect.

---

## 2. Course Overview

Aboveground biomass (AGB) is one of the most requested — and most inconsistently measured — variables in agronomy, forage management, and precision agriculture. Forage growers need biomass to time grazing and hay cuts; agronomists need it to track crop growth and stress; remote-sensing scientists need it as ground truth to calibrate vegetation indices and machine-learning models; and researchers need it to be defensible enough to publish.

This short course teaches a complete, reproducible workflow for estimating AGB: from destructive field sampling and dry-matter correction, through vegetation indices and sensor platforms (handheld, UAV, satellite), to statistical and machine-learning models, rigorous validation, and spatial biomass mapping. Every technique taught is one a learner could apply the following week in a hay field, pasture, or research plot.

The course is built for **graduate students, agricultural researchers, extension specialists, and precision-agriculture practitioners** who need to go from "how do I measure biomass in this field?" to "how do I build and validate a biomass model I can defend in a report, thesis, or paper?" It intentionally avoids forestry-specific methods (allometric tree equations, LiDAR canopy volume for woody biomass) and stays focused on herbaceous forages and annual row crops.

**Why it matters:** Biomass is the common currency linking agronomy, animal science (forage availability), and remote sensing (index calibration). Poor sampling design and unvalidated models are the single most common weakness in published biomass-remote-sensing studies — this course is built to correct exactly that.

---

## 3. Target Audience and Prerequisites

**Intended learners:**
- Graduate students in agronomy, crop science, animal/forage science, soil science, or geography/remote sensing
- Extension agents and forage/livestock specialists who need field-deployable biomass protocols
- Precision agriculture practitioners and agtech industry professionals (agronomists, data scientists at ag-tech companies)
- Researchers transitioning from destructive sampling to remote-sensing-based estimation

**Prerequisites (kept realistic):**
- Basic statistics (means, regression, correlation) — no prior machine learning required
- Basic spreadsheet competency (Excel or Google Sheets)
- Some exposure to Python **or** R is helpful but not mandatory; a "Day 0" primer is provided (Section 11)
- No GIS or remote sensing background required — covered from first principles
- Access to a laptop; field sampling tools if a field lab session is included (see Section 9)

**Explicit assumption:** Learners are not expected to know QGIS, Google Earth Engine, or any ML library beforehand. The course teaches enough of each tool to complete the labs, not full software mastery.

---

## 4. Learning Objectives

By the end of this course, learners will be able to:

1. **Distinguish** biomass from yield and fresh weight from dry weight, and correctly apply moisture-correction calculations.
2. **Design** a statistically defensible field sampling scheme (quadrat size, number of samples, randomization) for a given forage or crop system.
3. **Execute** a clip-and-weigh biomass sampling protocol and process samples through drying to obtain dry matter (DM) yield.
4. **Calculate and interpret** common vegetation indices (NDVI, EVI, SAVI, NDRE, GNDVI) from multispectral sensor or satellite data.
5. **Build** regression and machine-learning models (linear regression, random forest, XGBoost) that predict biomass from spectral and structural covariates.
6. **Evaluate** model performance using RMSE, MAE, R², and bias, and **diagnose** overfitting, spatial autocorrelation, and extrapolation risk.
7. **Produce** a spatial biomass prediction map from a fitted model and remote-sensing raster inputs using QGIS and/or Google Earth Engine.
8. **Critically assess** the uncertainty, transferability, and limitations of a biomass model across sites, growth stages, and species.
9. **Apply** the complete field-to-map workflow to at least two crop/forage case studies with different growth habits (e.g., a grass sward vs. a row crop).
10. **Communicate** biomass estimation results and model performance to a non-specialist audience (extension/report format) and a technical audience (methods section format).

---

## 5. Course Structure (8 Modules)

### Module 1 — Foundations: Biomass, Yield, and Dry Matter
**Description:** Establishes shared vocabulary and the measurement chain from a standing plant to a defensible number.
**Key topics:**
- Biomass vs. yield vs. harvestable yield vs. economic yield
- Fresh weight vs. dry weight; why DM basis is the scientific standard
- Units and conversions (kg/ha, t/ha, lb/acre) and common reporting errors
- Sources of measurement error in destructive sampling
**Hands-on activity:** Learners convert a set of raw fresh-weight field records (provided dataset) into DM yield per hectare, catching at least one deliberately embedded unit/conversion error.
**Discussion/reflection prompt:** "Where in your own research or extension work has a biomass number been reported without stating whether it was fresh or dry weight — and what problems could that cause?"

---

### Module 2 — Field Sampling Design and Clip-and-Weigh Protocols
**Description:** How to design and execute a sampling scheme that is efficient in the field and statistically sound in the office.
**Key topics:**
- Quadrat size and shape selection (0.25 m², 0.5 m², 1 m²) by crop/forage type
- Sample number and spatial layout: random, stratified, systematic, transect-based
- Clip height standardization (critical for pasture/hay comparability)
- Handling border effects, mixed-species swards, and lodging in row crops
- Sub-sampling for botanical composition in mixed pasture
**Hands-on activity:** Design a sampling plan (quadrat size, number, layout) for two contrasting scenarios — a rotationally grazed bermudagrass pasture and a corn silage field — and justify the choices with a power/precision rationale.
**Discussion/reflection prompt:** "What trade-off did you make between sampling precision and labor cost, and how would you defend that trade-off to a funding reviewer?"

**Lab-verified protocol reference:** This module's sampling design draws on a real trial-plot protocol used in Erwin (2022, Clemson MS thesis, advised by Dr. A.B. Koc): tall fescue and alfalfa plots harvested at approximately 10-, 20-, and 30-day regrowth intervals, with paired pre- and post-harvest measurements used to calculate change in compressed height (ΔCH) as an alternative to a single pre-harvest reading. Learners can use this interval structure as a template when designing their own multi-cutting sampling calendar.

---

### Module 3 — Drying, Moisture Correction, and Data QA/QC
**Description:** Converts raw field samples into clean, analysis-ready dry matter data.
**Key topics:**
- Oven-drying protocols (temperature, duration, forced-air vs. static)
- Moisture content calculation and % DM
- Field-based rapid moisture estimation (microwave method, DM meters) as a practical alternative
- Data entry, outlier screening, and building a clean tabular dataset
- Metadata standards (date, GPS location, growth stage, cultivar) for reuse and publication
**Hands-on activity:** Process a batch of provided fresh/dry weight pairs in a spreadsheet or Python/R script to compute % moisture, DM yield, and flag statistical outliers (e.g., >2 SD from plot mean).
**Discussion/reflection prompt:** "If you were handing this dataset to a future graduate student with no other context, what metadata would you wish you had recorded?"

---

### Module 4 — Vegetation Indices and Spectral Fundamentals
**Description:** Bridges field measurement and remote sensing by teaching how reflectance becomes an index, and what each index actually captures.
**Key topics:**
- Spectral reflectance basics: visible, red-edge, near-infrared
- NDVI, EVI, SAVI, NDRE, GNDVI — formulas, what each corrects for (soil background, saturation, chlorophyll sensitivity), and when to prefer one over another
- Index saturation at high biomass (a major limitation for dense forage/corn canopies)
- Handheld sensors (e.g., GreenSeeker-type, spectroradiometers) vs. multispectral cameras vs. satellite bands
**Hands-on activity:** Using a provided multispectral image (real Sentinel-2 scene, Section 8) and reflectance band math in Python or QGIS raster calculator, compute NDVI, SAVI, and NDRE for a field boundary and compare their spatial patterns.
**Discussion/reflection prompt:** "In a dense, late-season pasture or corn canopy, which index would you trust least, and why?"

---

### Module 5 — Sensor Platforms: Handheld, UAV, and Satellite
**Description:** Connects index theory to real acquisition platforms and their trade-offs — this module is the natural bridge to a companion instrumentation course.
**Key topics:**
- Platform comparison: handheld/proximal sensors, UAV multispectral, satellite (Sentinel-2, Landsat, PlanetScope)
- Spatial, spectral, and temporal resolution trade-offs for forage vs. row-crop monitoring
- Flight planning basics for UAV biomass surveys (altitude, overlap, ground control points) — conceptual, not equipment-specific
- Radiometric calibration and atmospheric correction basics (why raw DN ≠ reflectance)
- Timing acquisitions to growth stage and cutting/grazing schedules
**Hands-on activity:** Given a set of scenario cards (field size, budget, revisit-time need, cloud frequency), learners select and justify the most appropriate sensor platform for each.
**Discussion/reflection prompt:** "If your institution or farm could only afford one platform, which would you choose and what would you sacrifice?"

**Lab-verified platform comparison:** Singh, Koc, Aguerre, and Chastain (2024, *Smart Agricultural Technology* 9:100597; expanded in Singh's 2024 Clemson MS thesis) directly compared five ground- and air-based biomass-sensing systems on alfalfa and bermudagrass: UAV Structure-from-Motion (UAV-SfM), an ultrasound sensor with compression ski (US-Ski), an IMU with compression ski (IMU-Ski), an IMU with roller attachment (IMU-Roller), and a stereovision depth camera (DC). This is a strong real dataset for the Module 5 platform-selection activity because the trade-offs are empirical rather than hypothetical:
- For **alfalfa**, UAV-SfM (R² = 0.74) and IMU-Ski (R² = 0.79) outperformed the other systems.
- For **bermudagrass**, IMU-Ski was best (R² = 0.97), followed by the depth camera and US-Ski.
- Vegetation coverage (percent green pixel cover from RGB imagery) alone predicted bermudagrass wet biomass reasonably well but performed poorly for alfalfa — a useful illustration that no single low-cost proxy generalizes across forage species with different canopy architecture.

---

### Module 6 — Statistical and Machine Learning Models for Biomass Prediction
**Description:** The modeling core of the course — building predictive relationships between field-measured biomass and remote-sensing covariates.
**Key topics:**
- Simple and multiple linear regression (index → biomass)
- Nonlinear and saturating relationships; log/Box-Cox transforms
- Random forest for biomass prediction: intuition, feature importance, handling nonlinearity
- XGBoost: when it outperforms random forest, overfitting risk with small agricultural datasets
- Feature engineering: combining indices, texture metrics, growth-stage/day-of-year, band ratios
- Train/test/validation splitting with spatial and temporal data (avoiding leakage)
**Hands-on activity:** Using a provided field-biomass + Sentinel-2-index dataset, fit a linear regression, a random forest, and an XGBoost model in Python (scikit-learn/xgboost) and compare fitted vs. observed biomass.
**Discussion/reflection prompt:** "Your random forest model has a higher R² than your linear model on the training data — does that mean it's the better model for your farm next season? Why or why not?"

---

### Module 7 — Validation, Uncertainty, and Biomass Mapping
**Description:** Turns a fitted model into a defensible, spatially explicit biomass product.
**Key topics:**
- Accuracy metrics: RMSE, MAE, R², bias/MBE — what each tells you and what it hides
- Standard error of the estimate (SEy), the metric used throughout the forage-biomass sensor literature (functionally similar to RMSE) — recognizing it when reading published biomass papers
- Cross-validation strategies for small agricultural datasets (k-fold, leave-one-site-out)
- Sources of uncertainty: sampling error, sensor calibration, index saturation, model extrapolation
- Communicating uncertainty (prediction intervals, error maps) rather than a single point estimate
- Generating a biomass map: applying a fitted model to a raster stack in QGIS/Python/Google Earth Engine
- Recognizing when a model should **not** be extrapolated (different crop, growth stage, or geography)
**Hands-on activity:** Apply the Module 6 model to a full-field raster to produce a biomass prediction map, then generate a companion error/uncertainty map and interpret zones of low confidence.
**Discussion/reflection prompt:** "A stakeholder asks for a single biomass number for the whole field. How do you explain why a map with uncertainty is more honest — without losing their trust in the method?"

**Real accuracy benchmarks for calibration discussion:** Rather than treating "good" R²/RMSE as abstract targets, learners can compare their Lab 5/6 results against these published forage-biomass benchmarks from Clemson forage-robotics research:
| Study | System | Crop | R² | Error (SEy or SE) |
|---|---|---|---|---|
| Erwin (2022 thesis) | UGV compression ski (ΔCH) | Tall fescue | — | SE = 291 kg DM/ha |
| Erwin (2022 thesis) | UGV compression ski (ΔCH) | Alfalfa | — | SE = 491 kg DM/ha |
| MacInnis (2022 thesis) | UAV-SfM canopy height (ΔH), wet biomass | Tall fescue | 0.88 | — |
| MacInnis (2022 thesis) | UAV-SfM canopy height (ΔH), wet biomass | Alfalfa | 0.96 | — |
| MacInnis (2022 thesis) | Best dry-biomass model (ΔH + Tmax/CD) | Alfalfa / Tall fescue | 0.955 / 0.865 | — |
| Singh et al. (2024, thesis + journal) | IMU-Ski, total crop height | Alfalfa | 0.79 | 3,166 kg-wet/ha |
| Singh et al. (2024, thesis + journal) | UAV-SfM | Alfalfa | 0.74 | 2,543 kg-wet/ha |
| Singh et al. (2024, thesis + journal) | IMU-Ski, total crop height | Bermudagrass | 0.97 | 1,112 kg-wet/ha |
| Singh et al. (2024, *Remote Sensing* 16:2646) | Stereovision depth camera, 136 plots / 0.81 ha | Bermudagrass | — | reported in-paper |
| Singh et al. (2025, *Smart Ag. Technology* 12:101424) | Real-time IMU-Ski, total crop height | Bermudagrass | 0.82 | 2,628 kg-wet/ha |

This table is a genuinely useful teaching tool: it shows learners that even within one research program, the same crop can produce very different accuracy depending on sensor platform and forage architecture (compare bermudagrass IMU-Ski R² = 0.97 vs. alfalfa R² = 0.74–0.79 with UAV-SfM) — a concrete, real-data anchor for the Module 7 discussion of model transferability and limitations.

---

### Module 8 — Case Study Integration and Capstone Workshop
**Description:** Synthesizes the full field-to-map pipeline across multiple crop/forage systems and launches the capstone project.
**Key topics:**
- Walkthrough of 4–5 case studies (Section 7) highlighting where the workflow changes by species/system
- Common pitfalls across published biomass-remote-sensing studies (small sample size, no independent validation set, index saturation ignored)
- Structuring a methods section / technical report for a biomass study
- Capstone project scoping and peer feedback
**Hands-on activity:** In small groups, critique a real published biomass-remote-sensing study (instructor-selected) using the accuracy/uncertainty framework from Module 7.
**Discussion/reflection prompt:** "Which case study in this course is closest to your own system, and what would you need to change in the workflow to apply it there?"

---

## 6. Technical Content Coverage

| Topic | Depth of coverage |
|---|---|
| Biomass vs. yield | Conceptual + calculation exercises (Module 1) |
| Fresh weight vs. dry weight | Full protocol + moisture correction math (Modules 1, 3) |
| Field sampling (quadrats, clip-and-weigh) | Full design + execution protocol (Module 2) |
| Drying and moisture correction | Lab protocol + rapid-estimation alternatives (Module 3) |
| Vegetation indices (NDVI, EVI, SAVI, NDRE, GNDVI) | Formulas, use cases, saturation limits (Module 4) |
| Model types (linear regression, random forest, XGBoost) | Applied fitting + comparison (Module 6) |
| Accuracy metrics (RMSE, MAE, R², bias) | Calculation + interpretation + pitfalls (Module 7) |
| Uncertainty and limitations | Explicit module content, not an afterthought (Module 7) |
| Biomass maps and spatial prediction | Full raster workflow in QGIS/GEE (Module 7) |

**Assumption:** Hyperspectral sensing, canopy LiDAR, and crop growth-model data assimilation (e.g., SAFY-type models) are mentioned as extensions (Section 12) but not taught in depth in this short course — they require more time than a short-course format allows.

---

## 7. Case Studies

**Assumption/note:** Your lab's published work (Clemson University, Dr. A.B. Koc, forage biomass and field robotics research group) is forage-focused (alfalfa, bermudagrass, tall fescue). I've built the primary case studies from that real, lab-verified work, and kept corn and wheat as literature-based supplementary examples so the course still covers row crops as scoped. Swap in row-crop data from your own program if/when available.

### Lab-verified forage case studies

1. **Alfalfa — multi-platform sensor comparison.** Based on Singh, Koc, Aguerre, and Chastain (2024, *Smart Agricultural Technology* 9:100597; Clemson MS thesis, Singh 2024). Five ground- and air-based systems (UAV-SfM, ultrasound-ski, IMU-ski, IMU-roller, depth camera) were compared for predicting alfalfa wet and dry biomass. UAV-SfM (R² = 0.74) and IMU-Ski (R² = 0.79) were the top performers. Excellent case study for Module 5 (platform selection) and Module 7 (comparing model accuracy across sensing approaches on the same crop).

2. **Bermudagrass — grazed/hayed pasture, stereovision and real-time sensing.** Based on Singh et al. (2024, *Remote Sensing* 16:2646) and Singh et al. (2025, *Smart Agricultural Technology* 12:101424). A stereovision depth camera and a real-time IMU-ski system were used to predict standing biomass across 136 plots in a 0.81 ha pasture, directly relevant to rotational grazing decisions. IMU-Ski achieved the strongest result of any system/crop combination in this body of work (R² = 0.97, SEy = 1,112 kg-wet/ha), making it a strong "what does a well-performing model look like" reference case.

3. **Tall fescue and alfalfa — compressed-height (UGV compression ski) protocol.** Based on Erwin (2022, Clemson MS thesis) and Koc, Erwin, Aguerre, and Chastain (2024, *15th International Congress on Agricultural Mechanization and Energy in Agriculture*, Springer LNCE vol. 458). A UGV-mounted "compression ski" measured compressed canopy height before and after harvest across plots on a 10/20/30-day cutting interval; dry matter yield models built from change in compressed height achieved standard errors of 291 kg DM/ha (tall fescue) and 491 kg DM/ha (alfalfa). This is the anchor case study for Module 2's field sampling design (multi-interval harvest scheduling) and a good low-tech/low-cost counterpoint to the UAV and stereovision cases.

4. **Tall fescue and alfalfa — UAV crop surface modeling and NDVI.** Based on MacInnis (2022, Clemson MS thesis) and the related Applied Engineering in Agriculture paper (Koc, MacInnis, Aguerre, Chastain, and Turner, 2023, 39(2):251–264). UAV RGB and NDVI orthomosaics were used with structure-from-motion to build digital elevation models and track change in canopy height (ΔH) between pre- and post-harvest flights; ΔH alone predicted wet biomass well (R² = 0.88–0.96), and combining it with a canopy-density (NDVI-derived) index and maximum daily temperature improved dry-biomass prediction (R² up to 0.955). This is the primary worked example for Module 4 (vegetation indices) and Module 5 (UAV platforms), since it directly combines structural (height) and spectral (NDVI-derived) covariates — a preview of the feature-engineering approach taught in Module 6.

### Literature-based row-crop case studies (supplementary)

5. **Corn (silage and grain systems):** Row-crop geometry effects on quadrat sampling and pixel mixing; growth-stage timing (V6–VT) for biomass–yield relationships; index saturation in dense canopies. (General literature example — see Section 8 for representative published sources.)

6. **Wheat (small grain):** Early-season biomass for N-management decisions; NDRE performance advantage over NDVI at early growth stages; tie-in to precision N-recommendation workflows. (General literature example.)

---

## 8. Software, Tools, and Data Sources

### Core software (teaching and lab)
| Tool | Role in course |
|---|---|
| **Python** (Jupyter/Google Colab) | Primary teaching language for data cleaning, indices, and modeling |
| **R** (RStudio) | Alternative/parallel track for learners from an agronomy/statistics background |
| **QGIS** (free, open-source) | Raster index calculation, biomass map production, no-cost GIS entry point |
| **Google Earth Engine (GEE)** | Cloud-based satellite time series (Sentinel-2, Landsat) without local data storage burden |

**Recommended Python libraries:** `pandas`, `numpy`, `scikit-learn`, `xgboost`, `matplotlib`/`seaborn`, `rasterio`, `geopandas`, `earthengine-api`, `rioxarray`

**Recommended R packages:** `caret` or `tidymodels`, `randomForest`, `xgboost`, `sf`, `terra`

**Assumption:** Google Colab is recommended over local Python installs to minimize setup friction in a short-course format; a local-install fallback guide should be prepared separately for offline field sites.

### Data and imagery sources (free/low-cost, verified as of course design)
- **Copernicus Data Space Ecosystem** — free, instant access to Sentinel-2 (10 m multispectral, 3–5 day revisit) and Sentinel-1 imagery; successor to the old Copernicus Open Access Hub. Ideal primary satellite source for labs.
- **USGS EarthExplorer** — free Landsat archive (longer historical record, coarser 30 m resolution); useful for teaching resolution trade-offs.
- **Google Earth Engine data catalog** — hosts Sentinel-2, Landsat, and derived products; enables in-browser time-series extraction without downloading rasters.
- **USDA NASS (National Agricultural Statistics Service) / CropScape** — U.S. crop type layers, useful for building field boundaries and crop masks for labs.
- **Kaggle** — variable-quality but useful for supplementary practice datasets (e.g., crop yield prediction competitions, agricultural remote-sensing datasets); **recommended as supplementary practice only**, not as the primary/validated dataset for the course, since provenance and QA vary widely.
- **Published research datasets** — e.g., the Scientific Data high-resolution crop yield/water-productivity dataset (Cheng et al. 2022) and similar open agronomic remote-sensing datasets, useful as real-world benchmark data for the capstone.

**Assumption/disclosure:** I do not have the ability to browse and validate every current dataset link at the moment a learner accesses it; instructors should re-verify links before each course offering, since satellite data portals and Kaggle datasets change over time.

---

## 9. Lab Exercises (cumulative sequence, 6 labs)

1. **Lab 1 — Fresh-to-dry conversion and sampling design.** Convert a provided raw dataset to DM yield; design a quadrat sampling scheme for a named crop/forage scenario. *(Basic)*
2. **Lab 2 — Simulated or real clip-and-weigh field exercise.** Execute clip-and-weigh sampling (real field session if feasible, or a provided synthetic dataset if not); process through drying/moisture correction. *(Basic–Intermediate)*
3. **Lab 3 — Vegetation index calculation.** Compute NDVI, SAVI, NDRE, GNDVI from a provided Sentinel-2 scene in QGIS and Python; compare index behavior across a field with visibly different biomass zones. *(Intermediate)*
4. **Lab 4 — Building the field–spectral dataset.** Join Lab 1–2 ground biomass data with Lab 3 index values by GPS coordinate and date; produce a clean model-ready dataset. *(Intermediate)*
5. **Lab 5 — Regression and machine learning model fitting.** Fit and compare linear regression, random forest, and XGBoost models on the Lab 4 dataset; compute RMSE/MAE/R²/bias for each. *(Intermediate–Advanced)*
6. **Lab 6 — Biomass mapping and uncertainty.** Apply the best-performing Lab 5 model to a full-field raster to generate a biomass prediction map plus an uncertainty/error map in QGIS or GEE. *(Advanced)*

*(Labs 7–8, optional/extension: multi-date time-series biomass tracking across a growing season; cross-site model transferability test using a second provided field dataset.)*

---

## 10. Capstone Project

**Title:** *Field-to-Map Biomass Estimation Project*

**Task:** Learners (individually or in pairs) select one crop/forage system (from the case studies or their own system) and complete the full pipeline:
1. Propose and justify a sampling design
2. Process field or provided biomass data to DM yield
3. Compute vegetation indices from a satellite or UAV image (real data preferred; a provided dataset is available as fallback)
4. Fit and compare at least two model types
5. Validate using appropriate metrics and cross-validation
6. Produce a biomass prediction map with an uncertainty layer
7. Write a short technical report (3–5 pages) and a 10-minute presentation

**Data option:** Learners may use the real published accuracy benchmarks and protocol structures from your lab's alfalfa, bermudagrass, and tall fescue studies (Section 7, References) as a starting framework — either replicating a simplified version of one system (e.g., a compressed-height or NDVI-based model) on a new site, or using the published R²/SEy values as a target to beat or explain a shortfall against.

**Deliverables:**
- Clean, documented dataset (CSV) with metadata
- Analysis code/notebook (Python or R)
- Biomass map + uncertainty map (figure or GIS layer)
- Written report: methods, results, accuracy metrics, limitations
- Short oral presentation to the class

**Grading criteria (suggested weighting):**
| Component | Weight |
|---|---|
| Sampling design justification | 15% |
| Data processing and QA/QC | 15% |
| Model building and comparison | 25% |
| Validation rigor and honest uncertainty reporting | 20% |
| Biomass map quality and interpretation | 15% |
| Report/presentation clarity | 10% |

**Expected outcome:** Each learner leaves with a complete, reproducible biomass estimation workflow applied to a real or realistic system — a portfolio piece usable in a thesis chapter, extension bulletin, or job interview, and a strong foundation for a follow-on research project or manuscript (see Section 12).

---

## 11. Teaching Notes

**Duration and format:** Designed as a **5-day intensive short course** (or equivalently, a **10-session, 2x/week format over 5 weeks**), roughly 3–4 contact hours/day (lecture + lab combined). This is intentionally shorter than a semester course — modules are built to compress, not to be padded.

**Suggested pacing:**
- Day 1: Modules 1–2 (foundations, sampling design) + Lab 1
- Day 2: Module 3 (drying/QA) + Lab 2 (field or synthetic clip-and-weigh)
- Day 3: Modules 4–5 (indices, sensor platforms) + Lab 3
- Day 4: Module 6 (modeling) + Labs 4–5
- Day 5: Module 7–8 (validation, mapping, capstone launch) + Lab 6, capstone work time

**Delivery format:** Hybrid works well — lecture/discussion can be delivered remotely or in a classroom; labs are best in-person or in a synchronous virtual computer lab (Google Colab removes most software-install barriers). A real field sampling session (Lab 2) is strongly recommended if logistically possible, with a synthetic/provided dataset as fallback for fully remote offerings.

**Assessment:** Weight toward applied deliverables over exams — lab completion (40%), participation/discussion prompts (10%), capstone project (50%). No written final exam is recommended; the capstone report serves that function.

**Day 0 primer (optional, pre-course):** A 1–2 hour asynchronous primer on basic Python/R syntax and spreadsheet-to-dataframe thinking, for learners without prior coding exposure. This keeps Module 1 from becoming a software-setup session.

**Class size:** 12–20 works best for hands-on lab pacing; larger cohorts should add a lab TA.

---

## 12. Optional Extension Path (Advanced Follow-On Sequence)

This short course is designed as **Level 1** of a potential sequence:

- **Level 1 (this course):** Field-to-map biomass estimation fundamentals (as designed above)
- **Level 2 — Sensor Instrumentation and Data Acquisition:** A dedicated companion course covering UAV flight operations, multispectral/hyperspectral sensor calibration, ground control point surveying, and radiometric correction in depth — the natural pairing referenced in Module 5. *(This is the "instrumentation course" the user mentioned; Level 1 hands off cleanly to it at Module 5.)*
- **Level 3 — Advanced Modeling and Time Series:** Deep learning for biomass estimation (CNNs on UAV imagery), multi-temporal/growth-curve modeling, crop growth model data assimilation (e.g., SAFY-type approaches), and Bayesian uncertainty quantification.
- **Level 4 — Research and Manuscript Track:** A structured pathway for turning capstone projects into conference presentations or peer-reviewed manuscripts, including experimental design for publishable biomass-remote-sensing studies, co-authorship norms, and target-journal selection (e.g., *Remote Sensing*, *Agricultural and Forest Meteorology*, *Field Crops Research*, *Computers and Electronics in Agriculture*).

**Research/manuscript potential:** Because the capstone requires real field sampling paired with real satellite/UAV data and rigorous validation, capstone projects are structured to be directly extensible into a manuscript with additional data collection — this is a deliberate design choice, not an incidental byproduct, and can be pursued with or without students continuing past this short course.

---

## References — Lab-Sourced Material (Clemson University, Koc Forage Robotics Research Group)

The following theses and peer-reviewed/conference publications, supervised or co-authored by Dr. A.B. Koc, were integrated into this course as real, lab-verified case studies, protocols, and accuracy benchmarks (Sections 2, 5, 6, 7):

- Erwin, C. (2022). *Unmanned Ground Vehicle Proximal Sensing for Forage Biomass Production Estimations.* MS Thesis, Clemson University. https://open.clemson.edu/all_theses/3916
- MacInnis, B. (2022). *Pasture Biomass Estimation Using Crop Surface Modeling and Vegetation Indices.* MS Thesis, Clemson University. https://open.clemson.edu/all_theses/3734
- Singh, J. (2024). *Aboveground Biomass Estimation of Pastures Using Field Robotics.* MS Thesis, Clemson University. https://open.clemson.edu/all_theses/4347
- Koc, A.B., MacInnis, B.M., Aguerre, M.J., Chastain, J.P., and Turner, A.P. (2023). Alfalfa biomass estimation using crop surface modeling and NDVI. *Applied Engineering in Agriculture*, 39(2), 251–264.
- Koc, A.B., Erwin, C., Aguerre, M., and Chastain, J. (2024). Estimating Tall Fescue and Alfalfa Forage Biomass Using an Unmanned Ground Vehicle. *15th International Congress on Agricultural Mechanization and Energy in Agriculture*, Lecture Notes in Civil Engineering, vol. 458, pp. 357–372. Springer, Cham. https://doi.org/10.1007/978-3-031-51579-8_32
- Singh, J., Koc, A.B., Aguerre, M.J., and Chastain, J.P. (2024). Estimation of aboveground biomass of alfalfa using field robotics. *Smart Agricultural Technology*, 9, 100597. https://doi.org/10.1016/j.atech.2024.100597
- Singh, J., Koc, A.B., Aguerre, M.J., Chastain, J.P., and Shaik, S. (2024). Estimating Bermudagrass Aboveground Biomass Using Stereovision and Vegetation Coverage. *Remote Sensing*, 16, 2646. https://doi.org/10.3390/rs16142646
- Singh, J., Koc, A.B., Aguerre, M.J., and Chastain, J.P. (2025). Real-Time Forage Biomass Estimation Using IMU Sensor-based Systems. *Smart Agricultural Technology*, 12, 101424. https://doi.org/10.1016/j.atech.2025.101424

**Not directly integrated (out of scope for this biomass course, but relevant to a companion sensing/instrumentation course):**
- Singh, S., Koc, A.B., Schnabel, G., Melgar, J.C., Vassalos, M., and Singh, J. (2025). Tactile and Photoelectric Sensing for Leveling Berms in Peach Tree Rows. *Smart Agricultural Technology*, 12, 101339. https://doi.org/10.1016/j.atech.2025.101339 — an orchard-row sensor-fusion study rather than an aboveground-biomass study; a good fit for the Level 2 instrumentation course referenced in Section 12 rather than this course.

*Content from these sources is paraphrased and cited (methods, findings, figures) rather than reproduced verbatim, in keeping with standard academic citation practice, even for lab-authored material intended for reuse. Journal-published figures/tables should be checked against the applicable copyright transfer agreement before exact reproduction in course slides.*

---



You mentioned wanting data and images you can either use as-provided or replace with your own:

- **Synthetic field datasets** (fresh/dry weight pairs, quadrat coordinates, index-biomass tables) can be generated for every lab in this course — I can build these as CSV files with realistic distributions and embedded QA issues (e.g., outliers, unit errors) for teaching purposes. Let me know which labs to prioritize and I'll generate them.
- **Real satellite imagery** for labs is best pulled live from the Copernicus Data Space Ecosystem (Sentinel-2) or Google Earth Engine at course-delivery time, rather than pre-baked, so learners see a real, current scene for their field of interest.
- **Your own data:** the pipeline in Modules 1–3 and Labs 1–2 is built to ingest whatever field data structure you already collect — paste a sample and I can adapt the sampling/QA lab to match your actual protocol.

I can produce the synthetic datasets, a slide-deck outline, or a formatted syllabus/handout (Word or PDF) as a next step — let me know which to prioritize.

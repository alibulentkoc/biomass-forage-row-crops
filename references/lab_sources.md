# Source Works Integrated Into This Course

This course is built on a multi-year research lineage from the forage/precision-agriculture
sensing program of **Dr. A. Bulent Koc (Clemson University)** and collaborators. Each source
below is mapped to the module(s), lab(s), and case study it informs. All are used with the
knowledge and authorization of the supervising author/co-author.

> Attribution note: methods, results, and accuracy figures are paraphrased and cited.
> Where a figure or table is reproduced or closely rebuilt, it is credited to the source work.

---

## Graduate theses (Clemson University, supervised by Dr. Koc)

**[T1] Erwin, C. (2022).** *Unmanned Ground Vehicle Proximal Sensing for Forage Biomass
Production Estimations.* MS Thesis, Clemson University. All Theses 3916.
https://open.clemson.edu/all_theses/3916

- System: UGV-mounted "compression ski" for continuous compressed-height (CH); rising plate
  meter (RPM) for discrete calibration.
- Crops: tall fescue (*Schedonorus phoenix*), alfalfa (*Medicago sativa*); harvest intervals ~10/20/30 d.
- Approach: ΔCH (change in compressed height) vs. CH1 alone → wet yield → DM yield via separate
  dry-matter-fraction (DMF) models.
- Reported accuracy: best compression-ski DM-yield models had SE ≈ 291 kg DM/ha (tall fescue),
  491 kg DM/ha (alfalfa).
- Course placement: **Module 5** (proximal ground sensing), **Lab 2/5**, **Module 7** benchmark,
  tall fescue case study.

**[T2] MacInnis, B. (2022).** *Pasture Biomass Estimation Using Crop Surface Modeling and
Vegetation Indices.* MS Thesis, Clemson University. All Theses 3734.
https://open.clemson.edu/all_theses/3734

- System: UAV (DJI Mavic Pro), RGB + NDVI orthomosaics; Structure-from-Motion (SfM) digital
  elevation models; change in canopy height (ΔH) pre/post harvest.
- Crops: alfalfa, tall fescue.
- Approach: ΔH → predicted wet biomass; canopy-density (CD) index derived from NDVI + max daily
  temperature (Tmax) → predicted dry-matter fraction; combined → predicted dry biomass.
- Reported accuracy: ΔH → wet biomass R² = 0.96 (alfalfa), 0.88 (tall fescue); best dry-biomass
  models R² = 0.955 (alfalfa, ΔH + Tmax), 0.865 (tall fescue, ΔH + CD).
- Course placement: **Module 4** (indices, CD index), **Lab 3**, **Module 6** (DMF modeling),
  alfalfa case study.

**[T3] Singh, J. (2024).** *Aboveground Biomass Estimation of Pastures Using Field Robotics.*
MS Thesis, Clemson University. All Theses 4347.
https://open.clemson.edu/all_theses/4347

- Systems compared (5): UAV Structure-from-Motion (UAV-SfM), Ultrasound Sensor + Ski (US-Ski),
  IMU + Ski (IMU-Ski), IMU + Roller (IMU-Roller), Depth Camera (DC); plus a vegetation-coverage (VC) system.
- Crops: alfalfa, bermudagrass.
- Reported accuracy (wet biomass):
  - Alfalfa — UAV-SfM R² = 0.74 (SeY 2543 kg-wet/ha); IMU-Ski R² = 0.79 (SeY 3166 kg-wet/ha).
  - Bermudagrass — IMU-Ski best R² = 0.97 (SeY 1112 kg-wet/ha); DC and US-Ski next best.
  - VC alone worked for bermudagrass wet biomass but not alfalfa; VC + height did not improve models.
- Course placement: **Module 5 centerpiece** (multi-sensor platform trade-offs), **Lab 6/7**,
  bermudagrass case study, capstone template.

---

## Peer-reviewed journal & conference papers

**[P1] Koc, A.B., MacInnis, B.M., Aguerre, M.J., Chastain, J.P., Turner, A.P. (2023).**
Alfalfa biomass estimation using crop surface modeling and NDVI. *Applied Engineering in
Agriculture*, 39(2), 251–264.
→ Peer-reviewed anchor for the **alfalfa case study** (published form of T2's approach).

**[P2] Koc, A.B., Erwin, C., Aguerre, M., Chastain, J. (2024).** Estimating Tall Fescue and
Alfalfa Forage Biomass Using an Unmanned Ground Vehicle. In *15th Int. Congress on Agricultural
Mechanization and Energy in Agriculture (Cham 2024)*, Lecture Notes in Civil Engineering, vol 458,
pp. 357–372. Springer, Cham. https://doi.org/10.1007/978-3-031-51579-8_32
→ Peer-reviewed anchor for the **tall fescue case study** (published form of T1's approach).

**[P3] Singh, J., Koc, A.B., Aguerre, M.J., Chastain, J.P. (2024).** Estimation of Aboveground
Biomass of Alfalfa Using Field Robotics. *Smart Agricultural Technology*, 9, 100597.
https://doi.org/10.1016/j.atech.2024.100597
→ Alfalfa case study reinforcement; **Module 6/7** benchmarks.

**[P4] Singh, J., Koc, A.B., Aguerre, M.J., Chastain, J.P., Shaik, S. (2024).** Estimating
Bermudagrass Aboveground Biomass Using Stereovision and Vegetation Coverage. *Remote Sensing*,
16, 2646. https://doi.org/10.3390/rs16142646  (open access, MDPI)
→ Peer-reviewed anchor for the **bermudagrass case study**; stereovision + vegetation coverage.

**[P5] Singh, J., Koc, A.B., Aguerre, M.J., Chastain, J.P. (2025).** Real-Time Forage Biomass
Estimation Using IMU Sensor-based Systems. *Smart Agricultural Technology*, 12, 101424.
https://doi.org/10.1016/j.atech.2025.101424
→ **Module 5/7** real-time/operational angle; capstone extension example.

---

## Related lab work (noted, not integrated into biomass body)

**[R1] Singh, S., Koc, A.B., Schnabel, G., Melgar, J.C., Vassalos, M., Singh, J. (2025).**
Tactile and Photoelectric Sensing for Leveling Berms in Peach Tree Rows. *Smart Agricultural
Technology*, 12, 101339. https://doi.org/10.1016/j.atech.2025.101339
→ Different domain (orchard row-geometry sensing, not biomass). Listed here as related
precision-ag sensing work from the same lab; not woven into the biomass modules.

**[🚀 Live Interactive Dashboard](https://seu-app.streamlit.app)**
# 🌱 Agricultural Drought & Water Stress Risk Monitoring (Cachapoal Valley, Chile)

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![Google Earth Engine](https://img.shields.io/badge/Google%20Earth%20Engine-Cloud%20Processing-4285F4?style=flat&logo=google-earth&logoColor=white)](https://earthengine.google.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Interactive%20Dashboard-FF4B4B?style=flat&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![QGIS](https://img.shields.io/badge/QGIS-Cartography%20(EPSG:32719)-589632?style=flat&logo=qgis&logoColor=white)](https://qgis.org/)

An end-to-end geospatial data science and remote sensing pipeline designed to quantify agricultural exposure to meteorological drought and water stress across the **Cachapoal Valley (O'Higgins Region, Chile)**. By fusing multi-year rainfall records with 10-meter optical satellite imagery, this project empirically separates **irrigated resilient croplands** from **water-stressed agricultural zones** during the Central Chilean megadrought.

---

## 🎯 Problem Statement & Agronomic Context

In Mediterranean agricultural basins like Central Chile, winter precipitation (**May–September**) recharges Andean snowpack, rivers, and irrigation canals that sustain high-value summer crops (**January–March**). Relying solely on rainfall metrics masks true agricultural vulnerability because canal-irrigated orchards maintain canopy vigor even during severe precipitation deficits.

This workflow solves that challenge by combining **meteorological drought anomalies** with **high-resolution vegetative response** across **133,807 hectares** of active cropland.

---

## 🛰️ Data Sources & Multi-Sensor Fusion

| Dataset | Platform / Source | Spatial Resolution | Temporal Window | Analytical Role |
| :--- | :--- | :---: | :---: | :--- |
| **CHIRPS Daily** | UCSB / Climate Hazards Group (`UCSB-CHG/CHIRPS/DAILY`) | ~5.5 km ($0.05^\circ$) | 2015–2025 (May–Sep) | Standardized winter rainfall anomaly ($Z\text{-Rain}$) |
| **Sentinel-2 L2A** | Copernicus (`COPERNICUS/S2_SR_HARMONIZED`) | 10 m | 2019–2025 (Jan–Mar) | Austral summer canopy vigor anomaly ($Z\text{-NDVI}$) |
| **Dynamic World V1** | Google / WRI (`GOOGLE/DYNAMICWORLD/V1`) | 10 m | 2024 Modal Composite | Cropland mask isolation (`Class 4: Crops`) |
| **GAUL Level 2** | FAO (`FAO/GAUL/2015/level2`) | Administrative Vector | 2015 | Cachapoal Province boundary delineation |

---

## ⚙️ Methodology & Pipeline Architecture

1. **Cloud Geoprocessing (`gee/01_chirps_s2_drought_risk.js`):**
   * **Cropland Masking:** Filtered out urban areas, native Andean vegetation, and bare rock using 10 m Dynamic World classifications, isolating `133,806.99 ha` of active farmland.
   * **Standardized Anomalies ($Z\text{-Scores}$):** Computed pixel-wise standardized departures ($Z = \frac{X - \mu}{\sigma}$) contrasting the severe megadrought cycle (**Winter 2019 $\rightarrow$ Summer 2020**) against normal/wet recovery conditions (**Winter 2024 $\rightarrow$ Summer 2025**).
   * **Composite Agricultural Water Stress Index:** Weighted meteorological deficit ($0.5 \times Z\text{-Rain}_{2019}$) and vegetative stress ($0.5 \times Z\text{-NDVI}_{2020}$) to stratify farmland into 4 operational risk tiers, exported in **SIRGAS 2000 / UTM Zone 19S (`EPSG:32719`)**.
2. **Statistical Analysis & Visualization (`src/analyze_drought_risk.py`):**
   * Automated zonal aggregation with `pandas` and generated 300 DPI comparative visualizations (`matplotlib`) quantifying regime shifts between drought and recovery years.
3. **Cartographic Production (`qgis/`):**
   * Produced publication-grade spatial risk maps in QGIS (`EPSG:32719`) highlighting irrigation resilience corridors along the Cachapoal River network.
4. **Interactive Decision Dashboard (`app/app.py`):**
   * Built a `Streamlit` + `Plotly` web application allowing stakeholders to toggle climate scenarios, filter risk tiers, inspect KPIs, and export zonal summaries.

---

## 📊 Key Results (Megadrought Peak 2019–2020)

During the 2019 winter recharge season, Cachapoal experienced a severe rainfall anomaly of **$-1.65\sigma$**. Crossing this climatic shock with 2020 summer NDVI revealed clear spatial differentiation across the valley's **133,806.99 ha** of cropland:

| Risk Tier | Operational Classification | Drought Area (ha) | Drought Share (%) | Normal/Recovery Share (%) | Agronomic Interpretation |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **Class 1** | **Low Risk / Irrigated Resilient** | 46,540.81 | **34.78%** | 73.58% | Sustained by reliable canal/groundwater irrigation networks |
| **Class 2** | **Moderate Water Stress** | 48,434.14 | **36.20%** | 18.77% | Partial moisture deficit; moderate canopy vigor reduction |
| **Class 3** | **High Water Stress** | 36,485.90 | **27.27%** | 6.81% | Significant irrigation shortfall or peripheral water allocation |
| **Class 4** | **Critical Drought Exposure** | 2,346.14 | **1.75%** | 0.84% | Severe vegetative stress / rainfed and tail-end vulnerability |
| **Total** | **Analyzed Cropland** | **133,806.99** | **100.00%** | **100.00%** | Full provincial agricultural footprint |

### Statistical Distribution & Regime Shift
![Cachapoal Drought Risk Statistical Analysis](outputs/figures/fig1_cachapoal_drought_risk.png)

### Spatial Risk Stratification Map (QGIS — EPSG:32719)
![Cachapoal Agricultural Drought Risk Map](outputs/figures/fig2_cachapoal_risk_map.png)

---

## 📁 Repository Structure

```text
agricultural-risk-monitoring/
├── app/
│   └── app.py                               # Interactive Streamlit monitoring dashboard
├── data/
│   └── cachapoal_drought_risk_summary.csv   # Structured zonal statistics table
├── gee/
│   └── 01_chirps_s2_drought_risk.js         # Google Earth Engine processing & export script
├── outputs/
│   └── figures/
│       ├── fig1_cachapoal_drought_risk.png  # Python/Matplotlib statistical chart (300 DPI)
│       └── fig2_cachapoal_risk_map.png      # QGIS cartographic layout (300 DPI)
├── src/
│   └── analyze_drought_risk.py              # Data processing & automated figure generation
├── requirements.txt                         # Python dependencies
└── README.md                                # Project documentation

// ==============================================================================
// AGRICULTURAL DROUGHT & WATER STRESS RISK MONITORING (CACHAPOAL VALLEY, CHILE)
// Multi-Sensor Fusion: CHIRPS Daily + Sentinel-2 L2A + Dynamic World (10m)
// Author: Hakren Xavier Mendes | SpatioGeoData
// ==============================================================================

// 1. GEOGRAPHIC DELINEATION (Cachapoal Province, O'Higgins Region, Chile)
var gaul = ee.FeatureCollection('FAO/GAUL/2015/level2');
var cachapoal = gaul
  .filter(ee.Filter.eq('ADM0_NAME', 'Chile'))
  .filter(ee.Filter.eq('ADM2_NAME', 'Cachapoal'));

var aoi = cachapoal.geometry();
Map.centerObject(aoi, 10);

// 2. CROPLAND MASK ISOLATION AT 10M (Dynamic World V1 - Class 4: Crops)
var dw = ee.ImageCollection('GOOGLE/DYNAMICWORLD/V1')
  .filterBounds(aoi)
  .filterDate('2024-01-01', '2024-12-31')
  .select('label')
  .mode()
  .clip(aoi);

var croplandMask = dw.eq(4).selfMask();

// 3. HELPER FUNCTIONS: WINTER RAINFALL (MAY-SEP) & SUMMER NDVI (JAN-MAR)
var chirps = ee.ImageCollection('UCSB-CHG/CHIRPS/DAILY').select('precipitation');

function getWinterRain(year) {
  var start = ee.Date.fromYMD(year, 5, 1);
  var end = ee.Date.fromYMD(year, 9, 30);
  return chirps.filterDate(start, end).sum().clip(aoi).rename('rain');
}

function maskS2Clouds(image) {
  var scl = image.select('SCL');
  // Keep vegetation (4), bare soil (5), water (6), unclassified (7)
  var clear = scl.eq(4).or(scl.eq(5)).or(scl.eq(6)).or(scl.eq(7));
  return image.updateMask(clear);
}

var s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
  .filterBounds(aoi)
  .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20))
  .map(maskS2Clouds);

function getSummerNDVI(year) {
  var start = ee.Date.fromYMD(year, 1, 1);
  var end = ee.Date.fromYMD(year, 3, 31);
  var medianComp = s2.filterDate(start, end).median().clip(aoi);
  return medianComp.normalizedDifference(['B8', 'B4']).rename('ndvi');
}

// 4. STANDARDIZED RAINFALL ANOMALIES (Z-SCORE: 2015-2025 BASELINE)
var rainYears = ee.List.sequence(2015, 2025);
var rainCol = ee.ImageCollection.fromImages(
  rainYears.map(function(y) { return getWinterRain(y); })
);

var rainMean = rainCol.mean();
var rainStd = rainCol.reduce(ee.Reducer.stdDev());

// Severe Megadrought Winter (2019) vs. Wet/Normal Winter (2024)
var zRain2019 = getWinterRain(2019).subtract(rainMean).divide(rainStd).rename('z_rain_2019');
var zRain2024 = getWinterRain(2024).subtract(rainMean).divide(rainStd).rename('z_rain_2024');

// 5. SUMMER CANOPY VIGOR ANOMALIES & COMPOSITE AGRICULTURAL RISK INDEX
var ndviYears = ee.List.sequence(2019, 2025);
var ndviCol = ee.ImageCollection.fromImages(
  ndviYears.map(function(y) { return getSummerNDVI(y); })
);

var ndviMean = ndviCol.mean();
var ndviStd = ndviCol.reduce(ee.Reducer.stdDev());

// Austral Summer Response (Jan-Mar 2020 vs. Jan-Mar 2025)
var zNdvi2020 = getSummerNDVI(2020).subtract(ndviMean).divide(ndviStd).rename('z_ndvi_2020');
var zNdvi2025 = getSummerNDVI(2025).subtract(ndviMean).divide(ndviStd).rename('z_ndvi_2025');

// Composite Water Stress Index (50% Meteorological Deficit + 50% Canopy Stress)
var stressIndex2019_2020 = zRain2019.multiply(0.5)
  .add(zNdvi2020.multiply(0.5))
  .updateMask(croplandMask);

// Stratify into 4 Operational Risk Classes:
// 1: Low Risk / Irrigated Resilient | 2: Moderate Stress | 3: High Stress | 4: Critical Exposure
var riskClasses = ee.Image(1)
  .where(stressIndex2019_2020.lt(-0.5).and(stressIndex2019_2020.gte(-1.2)), 2)
  .where(stressIndex2019_2020.lt(-1.2).and(stressIndex2019_2020.gte(-1.8)), 3)
  .where(stressIndex2019_2020.lt(-1.8), 4)
  .updateMask(croplandMask)
  .toByte()
  .rename('Risk_Class');

// 6. MAP VISUALIZATION & GEOTIFF EXPORT (EPSG:32719)
var riskPalette = ['#2b83ba', '#abdda4', '#fdae61', '#d7191c'];
Map.addLayer(riskClasses, {min: 1, max: 4, palette: riskPalette}, 'Drought Risk 2019-2020 (10m)');

Export.image.toDrive({
  image: riskClasses,
  description: 'Cachapoal_Agri_Drought_Risk_2019_2020',
  folder: 'Portfolio_GEE_Exports',
  fileNamePrefix: 'Cachapoal_Agri_Drought_Risk_2019_2020',
  region: aoi,
  scale: 10,
  crs: 'EPSG:32719',
  maxPixels: 1e10
});
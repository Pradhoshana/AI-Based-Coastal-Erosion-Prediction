// Google Earth Engine Code Editor starter: Tamil Nadu broad coastal preview.
// Run at https://code.earthengine.google.com/
// This previews imagery/NDWI; it does not extract a validated shoreline or predict erosion.

var tn = ee.FeatureCollection('FAO/GAUL/2015/level1')
  .filter(ee.Filter.eq('ADM0_NAME', 'India'))
  .filter(ee.Filter.eq('ADM1_NAME', 'Tamil Nadu'));
var stateGeom = tn.geometry();
// Broad buffer is only a preview. Replace with hand-checked coastal AOIs split into segments.
var coastalAOI = stateGeom.buffer(15000).bounds();

function maskS2(img) {
  var scl = img.select('SCL');
  var mask = scl.neq(3).and(scl.neq(8)).and(scl.neq(9))
    .and(scl.neq(10)).and(scl.neq(11));
  return img.updateMask(mask).divide(10000)
    .copyProperties(img, ['system:time_start']);
}
var collection = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
  .filterBounds(coastalAOI)
  .filterDate('2025-01-01', '2026-12-01')
  .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 35))
  .map(maskS2);
print('Image count:', collection.size());
var composite = collection.median().clip(coastalAOI);
var ndwi = composite.normalizedDifference(['B3', 'B8']).rename('NDWI');
Map.centerObject(tn, 6);
Map.addLayer(composite, {bands:['B4','B3','B2'], min:0.02, max:0.25}, 'Sentinel-2 RGB');
Map.addLayer(ndwi, {min:-0.5, max:0.6, palette:['brown','white','blue']}, 'NDWI preview');
Map.addLayer(coastalAOI, {color:'yellow'}, 'Broad AOI', false);
// State-wide export may be too large. Export smaller selected coastal segments individually.

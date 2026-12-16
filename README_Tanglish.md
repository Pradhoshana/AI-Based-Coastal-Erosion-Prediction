# Tamil Nadu Full Coastline Coastal Erosion Starter

This starter uses real satellite-derived shoreline observations with a baseline ML model and dashboard. It is not an instant statewide, validated erosion forecast.

## Workflow
1. Google Earth Engine: https://earthengine.google.com/
2. Run gee_sentinel2_ndwi_preview.js to preview recent cloud-filtered Sentinel-2 imagery/NDWI over a broad Tamil Nadu AOI.
3. Use CoastSat to extract historical shoreline time-series for smaller coastal segments: https://github.com/kvos/CoastSat
4. Quality-check shorelines and account for tides/seasons; export a CSV with:
   segment_id,date,shoreline_position_m
   shoreline_position_m must be consistent transect-relative distance in meters.
5. Run: python train_model.py
6. Run: streamlit run app.py

## Sources
ISRO SAC Shoreline Change Atlas (Tamil Nadu/Puducherry/AP, 2021): https://vedas.sac.gov.in/content/vcms/atlas/slc/Shoreline_Change_Atlas_Vol-IV.pdf
CoastSat paper: https://www.sciencedirect.com/science/article/pii/S1364815219300490
CoastSat GitHub: https://github.com/kvos/CoastSat

## Limitations
Satellite imagery is periodic/cloud-dependent, not live video. NDWI is a preview water/land index, not a validated shoreline extraction method. Erosion depends on tides, season, storms, waves, beach slope, structures and human activity. Validate on held-out later dates and report uncertainty. Do not present this prototype as an official hazard forecast.


import os
import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling
from scipy.ndimage import distance_transform_edt

# ==========================================
# AI COASTAL EROSION PROJECT
# SEA-CONNECTED SHORELINE EXTRACTION
# CHENNAI - 2024
# ==========================================

BASE_DIR = r"C:\main27\tamilnadu-full-coastline"

BOUNDARY_FILE = os.path.join(
    BASE_DIR,
    "Chennai_Shoreline_Boundary_2024.tif"
)

SEA_MASK_FILE = os.path.join(
    BASE_DIR,
    "Chennai_Sea_Connected_Mask_2025.tif"
)

OUTPUT_BINARY = os.path.join(
    BASE_DIR,
    "Chennai_Sea_Connected_Shoreline_Boundary_2024.tif"
)

OUTPUT_RED = os.path.join(
    BASE_DIR,
    "Chennai_Sea_Connected_Shoreline_Boundary_2024_Red_Visual.tif"
)

# Maximum distance from 2025 ocean mask
# to retain 2024 boundary pixels
MAX_DISTANCE_METRES = 300

print("Starting sea-connected shoreline extraction...")

# ==========================================
# STEP 1: READ 2024 BOUNDARY
# ==========================================

with rasterio.open(BOUNDARY_FILE) as boundary_src:

    boundary = boundary_src.read(1)
    boundary_profile = boundary_src.profile.copy()

    boundary_transform = boundary_src.transform
    boundary_crs = boundary_src.crs

    boundary_resolution = abs(boundary_transform.a)

    print("2024 boundary loaded")
    print("Dimensions:", boundary.shape)
    print("CRS:", boundary_crs)
    print("Pixel size:", boundary_resolution)

# Boundary pixels are value 1
boundary_pixels = boundary == 1

# ==========================================
# STEP 2: READ 2025 SEA MASK
# ==========================================

with rasterio.open(SEA_MASK_FILE) as sea_src:

    sea_mask = sea_src.read(1)

    sea_transform = sea_src.transform
    sea_crs = sea_src.crs

    print("2025 sea mask loaded")
    print("Sea mask dimensions:", sea_mask.shape)
    print("Sea mask CRS:", sea_crs)

# ==========================================
# STEP 3: REPROJECT SEA MASK
# TO 2024 BOUNDARY GRID
# ==========================================

sea_on_boundary_grid = np.zeros(
    boundary.shape,
    dtype=np.uint8
)

reproject(
    source=sea_mask,
    destination=sea_on_boundary_grid,
    src_transform=sea_transform,
    src_crs=sea_crs,
    dst_transform=boundary_transform,
    dst_crs=boundary_crs,
    resampling=Resampling.nearest,
    src_nodata=0,
    dst_nodata=0
)

print("Sea mask reprojected successfully")

# ==========================================
# STEP 4: CALCULATE DISTANCE FROM SEA
# ==========================================

sea_pixels = sea_on_boundary_grid == 1

if not np.any(sea_pixels):
    raise ValueError(
        "No sea pixels found after reprojection. "
        "Check raster extent and CRS."
    )

distance_from_sea = distance_transform_edt(
    ~sea_pixels
) * boundary_resolution

# ==========================================
# STEP 5: EXTRACT SEA-NEAR BOUNDARY
# ==========================================

near_sea = distance_from_sea <= MAX_DISTANCE_METRES

final_boundary = (
    boundary_pixels &
    near_sea
)

if not np.any(final_boundary):
    raise ValueError(
        "No boundary pixels found near sea. "
        "Check the distance threshold and input rasters."
    )

print("Original boundary pixels:", np.count_nonzero(boundary_pixels))
print("Extracted boundary pixels:", np.count_nonzero(final_boundary))

# ==========================================
# STEP 6: SAVE BINARY OUTPUT
# ==========================================

binary_output = final_boundary.astype(np.uint8)

binary_profile = boundary_profile.copy()
binary_profile.update(
    driver="GTiff",
    count=1,
    dtype="uint8",
    nodata=0,
    compress="LZW"
)

with rasterio.open(
    OUTPUT_BINARY,
    "w",
    **binary_profile
) as dst:

    dst.write(binary_output, 1)

print("Binary shoreline saved:", OUTPUT_BINARY)

# ==========================================
# STEP 7: CREATE RED VISUAL OUTPUT
# ==========================================

height, width = final_boundary.shape

red_visual = np.zeros(
    (4, height, width),
    dtype=np.uint8
)

red_visual[0, final_boundary] = 255
red_visual[1, final_boundary] = 0
red_visual[2, final_boundary] = 0
red_visual[3, final_boundary] = 255

red_profile = boundary_profile.copy()
red_profile.update(
    driver="GTiff",
    count=4,
    dtype="uint8",
    nodata=None,
    compress="LZW",
    photometric="RGB"
)

with rasterio.open(
    OUTPUT_RED,
    "w",
    **red_profile
) as dst:

    dst.write(red_visual)
    dst.colorinterp = (
        rasterio.enums.ColorInterp.red,
        rasterio.enums.ColorInterp.green,
        rasterio.enums.ColorInterp.blue,
        rasterio.enums.ColorInterp.alpha
    )

print("Red visual shoreline saved:", OUTPUT_RED)

# ==========================================
# FINAL REPORT
# ==========================================

print("\n================================")
print("PROCESS COMPLETED")
print("================================")

print("Original boundary pixels:",
      np.count_nonzero(boundary_pixels))

print("Sea-connected boundary pixels:",
      np.count_nonzero(final_boundary))

print("Distance threshold:",
      MAX_DISTANCE_METRES, "metres")

print("\nOUTPUT FILES:")
print(OUTPUT_BINARY)
print(OUTPUT_RED)

print("\nALL PROCESSING COMPLETED!")

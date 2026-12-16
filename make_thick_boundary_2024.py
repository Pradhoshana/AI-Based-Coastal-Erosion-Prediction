
import rasterio
import numpy as np
from pathlib import Path
from scipy.ndimage import maximum_filter

# ==========================================
# 2024 SHORELINE BOUNDARY
# THICK RED VISIBLE RASTER
# ==========================================

project_folder = Path(r"C:\main27\tamilnadu-full-coastline")

input_file = project_folder / "Chennai_Shoreline_Boundary_2024_Red_Transparent.tif"

output_file = project_folder / "Chennai_Shoreline_Boundary_2024_Thick_Red.tif"

print("Loading original boundary TIFF...")

with rasterio.open(input_file) as src:

    red = src.read(1)
    green = src.read(2)
    blue = src.read(3)
    alpha = src.read(4)

    profile = src.profile.copy()
    transform = src.transform
    crs = src.crs

print("Input raster loaded")
print("CRS:", crs)

# Detect original visible red pixels
boundary = (
    (red == 255) &
    (green == 0) &
    (blue == 0) &
    (alpha == 255)
)

print("Original boundary pixels:", np.sum(boundary))

# Expand boundary thickness to 3x3 pixels
thick_boundary = maximum_filter(
    boundary.astype(np.uint8),
    size=3
) > 0

print("Thick boundary pixels:", np.sum(thick_boundary))

# Create RGBA output
height, width = boundary.shape

rgba = np.zeros((4, height, width), dtype=np.uint8)

rgba[0][thick_boundary] = 255
rgba[1][thick_boundary] = 0
rgba[2][thick_boundary] = 0
rgba[3][thick_boundary] = 255

# Update output profile
profile.update(
    driver="GTiff",
    count=4,
    dtype="uint8",
    compress="LZW",
    photometric="RGB"
)

print("Saving thick red boundary TIFF...")

with rasterio.open(output_file, "w", **profile) as dst:
    dst.write(rgba)
    dst.colorinterp = (
        rasterio.enums.ColorInterp.red,
        rasterio.enums.ColorInterp.green,
        rasterio.enums.ColorInterp.blue,
        rasterio.enums.ColorInterp.alpha
    )

print("\nTHICK RED BOUNDARY CREATED SUCCESSFULLY!")
print("Original pixels:", np.sum(boundary))
print("Expanded pixels:", np.sum(thick_boundary))
print("Output file:")
print(output_file)

print("\nProcess completed.")

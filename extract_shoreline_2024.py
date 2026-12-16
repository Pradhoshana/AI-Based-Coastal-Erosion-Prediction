import rasterio
import numpy as np
from pathlib import Path
from rasterio.enums import ColorInterp

# ==========================================
# CHENNAI SHORELINE BOUNDARY EXTRACTION 2024
# OUTPUT : RED BOUNDARY WITH TRANSPARENT BACKGROUND
# ==========================================

project_folder = Path(r"C:\main27\tamilnadu-full-coastline")

input_file = project_folder / "Chennai_Ocean_Water_Mask_2024.tif"
output_file = project_folder / "Chennai_Shoreline_Boundary_2024_Red_Transparent.tif"

# STEP 1: Check input file
if not input_file.exists():
    raise FileNotFoundError(f"Input TIFF not found: {input_file}")

# STEP 2: Read binary water mask
with rasterio.open(input_file) as src:
    water = src.read(1)
    profile = src.profile.copy()

    print("Input raster loaded")
    print("Raster size:", src.width, "x", src.height)
    print("CRS:", src.crs)
    print("Pixel values:", np.unique(water))

# Water = 1, Land = 0
water_pixels = water == 1

# STEP 3: Detect water pixels adjacent to land
up = np.zeros_like(water_pixels)
down = np.zeros_like(water_pixels)
left = np.zeros_like(water_pixels)
right = np.zeros_like(water_pixels)

up[1:, :] = water_pixels[:-1, :]
down[:-1, :] = water_pixels[1:, :]
left[:, 1:] = water_pixels[:, :-1]
right[:, :-1] = water_pixels[:, 1:]

boundary = water_pixels & (
    (~up) | (~down) | (~left) | (~right)
)

print("Boundary pixels detected:", int(boundary.sum()))

# STEP 4: Create RGBA visual raster
height, width = water.shape

rgba = np.zeros((4, height, width), dtype=np.uint8)

# Boundary pixels = Red
rgba[0][boundary] = 255  # Red
rgba[1][boundary] = 0    # Green
rgba[2][boundary] = 0    # Blue
rgba[3][boundary] = 255  # Alpha: fully visible

# Background alpha = 0 (transparent)
rgba[3][~boundary] = 0

# STEP 5: Update GeoTIFF profile
profile.update(
    driver="GTiff",
    dtype="uint8",
    count=4,
    compress="lzw",
    photometric="RGB"
)

# STEP 6: Save RGBA GeoTIFF
with rasterio.open(output_file, "w", **profile) as dst:
    dst.write(rgba)

    dst.colorinterp = (
        ColorInterp.red,
        ColorInterp.green,
        ColorInterp.blue,
        ColorInterp.alpha
    )

# STEP 7: Results
print("\n2024 Shoreline Boundary Visual Created Successfully!")
print("Boundary pixels:", int(boundary.sum()))
print("Output file:")
print(output_file)
print("\nRed boundary with transparent background is ready.")
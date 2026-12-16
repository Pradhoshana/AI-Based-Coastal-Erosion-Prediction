import rasterio
import numpy as np

# INPUT FILE
input_file = r"C:\main27\tamilnadu-full-coastline\Chennai_Shoreline_Boundary_2024.tif"

# OUTPUT FILE
output_file = r"C:\main27\tamilnadu-full-coastline\Chennai_Shoreline_Boundary_2024_Red_RGBA.tif"

print("Loading original shoreline boundary...")

with rasterio.open(input_file) as src:
    boundary = src.read(1)
    profile = src.profile.copy()

    # Boundary pixels = 1
    # Background pixels = 0
    mask = boundary > 0

    height, width = boundary.shape

    # Create Red, Green, Blue and Alpha bands
    red = np.zeros((height, width), dtype=np.uint8)
    green = np.zeros((height, width), dtype=np.uint8)
    blue = np.zeros((height, width), dtype=np.uint8)
    alpha = np.zeros((height, width), dtype=np.uint8)

    # Boundary pixels become red
    red[mask] = 255

    # Boundary visible; background transparent
    alpha[mask] = 255

    profile.update(
        driver="GTiff",
        count=4,
        dtype="uint8",
        nodata=None,
        compress="lzw",
        photometric="RGB"
    )

    print("Creating transparent red boundary GeoTIFF...")

    with rasterio.open(output_file, "w", **profile) as dst:
        dst.write(red, 1)
        dst.write(green, 2)
        dst.write(blue, 3)
        dst.write(alpha, 4)

        dst.colorinterp = (
            rasterio.enums.ColorInterp.red,
            rasterio.enums.ColorInterp.green,
            rasterio.enums.ColorInterp.blue,
            rasterio.enums.ColorInterp.alpha
        )

print("SUCCESS!")
print("Output:", output_file)
print("Red boundary pixels:", np.count_nonzero(mask))
print("Background pixels:", np.count_nonzero(~mask))
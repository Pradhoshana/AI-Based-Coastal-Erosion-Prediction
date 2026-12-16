
import rasterio
import numpy as np
from pathlib import Path

# ==========================================
# VERIFY 2024 SHORELINE BOUNDARY TIFF
# ==========================================

project_folder = Path(r"C:\main27\tamilnadu-full-coastline")

boundary_file = project_folder / "Chennai_Shoreline_Boundary_2024_Red_Transparent.tif"

print("Loading 2024 Red Transparent Boundary TIFF...")

with rasterio.open(boundary_file) as src:

    red = src.read(1)
    green = src.read(2)
    blue = src.read(3)
    alpha = src.read(4)

    print("\nRaster Information")
    print("-------------------------")
    print("Width:", src.width)
    print("Height:", src.height)
    print("CRS:", src.crs)
    print("Bounds:", src.bounds)
    print("Bands:", src.count)

    print("\nPixel Verification")
    print("-------------------------")

    red_pixels = np.sum(
        (red == 255) &
        (green == 0) &
        (blue == 0) &
        (alpha == 255)
    )

    transparent_pixels = np.sum(alpha == 0)

    visible_pixels = np.sum(alpha > 0)

    print("Pure red visible pixels:", red_pixels)
    print("Transparent pixels:", transparent_pixels)
    print("Non-transparent pixels:", visible_pixels)

    if red_pixels > 0:

        rows, cols = np.where(
            (red == 255) &
            (green == 0) &
            (blue == 0) &
            (alpha == 255)
        )

        print("\nBoundary Coordinate Samples")
        print("-------------------------")

        for i in range(min(10, len(rows))):

            x, y = src.xy(rows[i], cols[i])

            print(
                f"Pixel {i+1}: "
                f"X={x:.2f}, Y={y:.2f}"
            )

        print("\nVERIFICATION SUCCESS")
        print("Red boundary pixels exist in TIFF.")

    else:

        print("\nVERIFICATION FAILED")
        print("No pure red visible pixels found.")

print("\nVerification Completed.")

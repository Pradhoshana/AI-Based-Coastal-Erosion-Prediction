
import os
import numpy as np
import rasterio
from scipy import ndimage
from rasterio.plot import reshape_as_raster, reshape_as_image

# ==========================================
# AI COASTAL EROSION PROJECT
# CHENNAI - CLEAN SEA MASK GENERATION
# ==========================================

BASE_DIR = r"C:\main27\tamilnadu-full-coastline"

INPUT_FILE = os.path.join(
    BASE_DIR,
    "Chennai_Ocean_Water_Mask_2025_Visual.tif"
)

OUTPUT_MASK = os.path.join(
    BASE_DIR,
    "Chennai_Sea_Connected_Mask_2025.tif"
)

OUTPUT_VISUAL = os.path.join(
    BASE_DIR,
    "Chennai_Sea_Connected_Mask_2025_Visual.tif"
)


def main():

    print("Starting Chennai Sea Mask Processing...")

    if not os.path.exists(INPUT_FILE):
        raise FileNotFoundError(
            f"Input file not found: {INPUT_FILE}"
        )

    with rasterio.open(INPUT_FILE) as src:

        rgb = src.read()
        profile = src.profile.copy()

        red = rgb[0].astype(np.int16)
        green = rgb[1].astype(np.int16)
        blue = rgb[2].astype(np.int16)

        print("Raster loaded successfully")
        print("Raster dimensions:", src.width, "x", src.height)
        print("CRS:", src.crs)

    # Identify blue-dominant sea pixels.
    # Thresholds are exploratory and must be visually checked.
    blue_sea = (
        (blue > red + 12) &
        (blue > green + 5) &
        (blue > 175)
    )

    print("Blue candidate pixels:", np.count_nonzero(blue_sea))

    # Label connected regions.
    labels, number = ndimage.label(
        blue_sea,
        structure=np.ones((3, 3), dtype=np.uint8)
    )

    if number == 0:
        raise RuntimeError(
            "No blue sea pixels detected. Thresholds need inspection."
        )

    # Eastern edge is the right side of this north-up raster.
    east_labels = labels[:, -1]
    sea_labels = np.unique(east_labels)
    sea_labels = sea_labels[sea_labels != 0]

    if len(sea_labels) == 0:
        raise RuntimeError(
            "No blue region touches the eastern raster edge."
        )

    sea_mask = np.isin(labels, sea_labels)

    print("Connected sea regions:", len(sea_labels))
    print("Sea pixels retained:", np.count_nonzero(sea_mask))

    # Save binary mask: 1 = sea, 0 = other areas.
    mask_profile = profile.copy()
    mask_profile.update(
        driver="GTiff",
        count=1,
        dtype="uint8",
        nodata=0,
        compress="LZW"
    )

    with rasterio.open(OUTPUT_MASK, "w", **mask_profile) as dst:
        dst.write(sea_mask.astype(np.uint8), 1)

    # Create a visual output for inspection.
    visual = np.zeros(
        (3, sea_mask.shape[0], sea_mask.shape[1]),
        dtype=np.uint8
    )

    visual[0][sea_mask] = 30
    visual[1][sea_mask] = 120
    visual[2][sea_mask] = 255

    visual_profile = profile.copy()
    visual_profile.update(
        driver="GTiff",
        count=3,
        dtype="uint8",
        compress="LZW"
    )

    with rasterio.open(
        OUTPUT_VISUAL, "w", **visual_profile
    ) as dst:
        dst.write(visual)

    print("\nPROCESS COMPLETED")
    print("Binary mask:", OUTPUT_MASK)
    print("Visual mask:", OUTPUT_VISUAL)
    print("Total sea pixels:", np.count_nonzero(sea_mask))


if __name__ == "__main__":
    main()

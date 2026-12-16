
import os
import pandas as pd
import matplotlib.pyplot as plt
import contextily as ctx

# ==========================================
# CHENNAI BOUNDARY CANDIDATES
# SATELLITE MAP OVERLAY - 2024 vs 2025
# ==========================================

BASE_DIR = r"C:\main27\tamilnadu-full-coastline"

INPUT_FILE = os.path.join(
    BASE_DIR,
    "Chennai_Coast_Boundary_Candidates_2024_2025_Combined.csv"
)

OUTPUT_PNG = os.path.join(
    BASE_DIR,
    "Chennai_Boundary_Candidates_Satellite_Map_Overlay_2024_2025.png"
)

OUTPUT_CSV = os.path.join(
    BASE_DIR,
    "Chennai_Boundary_Candidates_Satellite_Map_Overlay_Data.csv"
)

# ==========================================
# LOAD DATA
# ==========================================

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError(
        f"Input CSV not found:\n{INPUT_FILE}\n"
        "Please check the filename and project folder."
    )

df = pd.read_csv(INPUT_FILE)

print("Records loaded:", len(df))
print("Available columns:", df.columns.tolist())

# ==========================================
# CHECK REQUIRED COLUMNS
# ==========================================

required_columns = ["year", "longitude", "latitude"]

for col in required_columns:
    if col not in df.columns:
        raise ValueError(
            f"Missing required column: {col}\n"
            f"Available columns: {df.columns.tolist()}"
        )

df["year"] = pd.to_numeric(df["year"], errors="coerce")
df["longitude"] = pd.to_numeric(
    df["longitude"], errors="coerce"
)
df["latitude"] = pd.to_numeric(
    df["latitude"], errors="coerce"
)

df = df.dropna(
    subset=["year", "longitude", "latitude"]
)

df["year"] = df["year"].astype(int)

df = df[df["year"].isin([2024, 2025])]

if df.empty:
    raise ValueError("No valid 2024 or 2025 records found.")

print("\nRecords by year:")
print(df["year"].value_counts().sort_index())

# Save cleaned coordinate data
df.to_csv(OUTPUT_CSV, index=False)

# ==========================================
# CREATE MAP
# ==========================================

fig, ax = plt.subplots(figsize=(14, 12))

# Plot 2024 candidates
df_2024 = df[df["year"] == 2024]

ax.scatter(
    df_2024["longitude"],
    df_2024["latitude"],
    color="cyan",
    edgecolors="black",
    linewidths=0.4,
    s=35,
    alpha=0.85,
    label="2024 Boundary Candidates",
    zorder=3
)

# Plot 2025 candidates
df_2025 = df[df["year"] == 2025]

ax.scatter(
    df_2025["longitude"],
    df_2025["latitude"],
    color="red",
    edgecolors="white",
    linewidths=0.4,
    s=35,
    alpha=0.85,
    marker="^",
    label="2025 Boundary Candidates",
    zorder=4
)

# ==========================================
# MAP EXTENT
# ==========================================

min_lon = df["longitude"].min()
max_lon = df["longitude"].max()

min_lat = df["latitude"].min()
max_lat = df["latitude"].max()

lon_padding = max((max_lon - min_lon) * 0.15, 0.003)
lat_padding = max((max_lat - min_lat) * 0.15, 0.003)

ax.set_xlim(
    min_lon - lon_padding,
    max_lon + lon_padding
)

ax.set_ylim(
    min_lat - lat_padding,
    max_lat + lat_padding
)

# ==========================================
# ADD SATELLITE BASEMAP
# ==========================================

try:
    print("\nDownloading satellite map tiles...")

    ctx.add_basemap(
        ax,
        source=ctx.providers.Esri.WorldImagery,
        crs="EPSG:4326",
        zoom=15
    )

    print("Satellite basemap loaded successfully.")

except Exception as e:
    print("\nSatellite basemap could not be loaded.")
    print("Reason:", e)
    print(
        "Check internet connection or satellite tile provider availability."
    )
    print("Coordinate scatter will still be saved.")

# ==========================================
# FINAL MAP SETTINGS
# ==========================================

ax.set_title(
    "Chennai Boundary Candidate Satellite Overlay (2024-2025)",
    fontsize=16,
    fontweight="bold"
)

ax.set_xlabel("Longitude")
ax.set_ylabel("Latitude")

ax.legend(loc="best")

ax.grid(
    True,
    linestyle="--",
    alpha=0.3
)

plt.tight_layout()

# ==========================================
# SAVE OUTPUT
# ==========================================

plt.savefig(
    OUTPUT_PNG,
    dpi=300,
    bbox_inches="tight"
)

print("\nSaved output files:")
print("1.", OUTPUT_PNG)
print("2.", OUTPUT_CSV)

print("\nSatellite map overlay visualization completed.")

plt.show()

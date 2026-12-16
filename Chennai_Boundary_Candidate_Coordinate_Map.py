# ============================================================
# AI-BASED COASTAL EROSION PREDICTION AND MONITORING SYSTEM
# CHENNAI COAST - BOUNDARY CANDIDATE COORDINATE MAP
#
# This script plots boundary transition candidates from 2024 and 2025
# using their longitude/latitude coordinates.
#
# CAUTION:
# A plotted transition candidate is not automatically the sea shoreline.
# This visualization helps inspect the spatial pattern; it does not
# independently validate sea-facing shoreline points or erosion rates.
# ============================================================

import os
import pandas as pd
import matplotlib.pyplot as plt

BOUNDARIES_FILE = "Chennai_Coast_Boundary_Candidates_2024_2025_Combined.csv"

OUTPUT_COORDINATE_MAP = "Chennai_Boundary_Candidates_Coordinate_Map_2024_2025.png"
OUTPUT_COORDINATES = "Chennai_Boundary_Candidates_Coordinates_2024_2025.csv"

if not os.path.exists(BOUNDARIES_FILE):
    raise FileNotFoundError(
        f"Missing file: {BOUNDARIES_FILE}. Place it beside this script."
    )

df = pd.read_csv(BOUNDARIES_FILE)

required_columns = {
    "year", "boundary_distance_m", "longitude", "latitude", "transition_type"
}
missing_columns = required_columns - set(df.columns)

if missing_columns:
    raise ValueError(
        "Boundary CSV is missing required coordinate columns: "
        + str(missing_columns)
        + ". Please check the original GEE export CSV."
    )

df["year"] = pd.to_numeric(df["year"], errors="coerce")
df["boundary_distance_m"] = pd.to_numeric(
    df["boundary_distance_m"], errors="coerce"
)
df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")
df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
df["transition_type"] = df["transition_type"].astype(str).str.strip()

df = df.dropna(
    subset=["year", "boundary_distance_m", "longitude", "latitude", "transition_type"]
)
df["year"] = df["year"].astype(int)

if df.empty:
    raise ValueError("No valid boundary candidate coordinate rows found.")

print("Records loaded:", len(df))
print("Available years:", sorted(df["year"].unique().tolist()))
print("\\nRecords by year:")
print(df.groupby("year").size().to_string())

# Save clean coordinate listing for inspection
df.sort_values(["year", "boundary_distance_m"]).to_csv(
    OUTPUT_COORDINATES, index=False
)

# Plot longitude/latitude candidate locations
plt.figure(figsize=(11, 8))

markers = {2024: "o", 2025: "^"}
for year in sorted(df["year"].unique()):
    year_df = df[df["year"] == year]
    plt.scatter(
        year_df["longitude"],
        year_df["latitude"],
        marker=markers.get(year, "o"),
        s=24,
        alpha=0.65,
        label=str(year)
    )

plt.xlabel("Longitude")
plt.ylabel("Latitude")
plt.title("Chennai Transect: Boundary Candidate Coordinates (2024-2025)")
plt.grid(True, alpha=0.3)
plt.legend(title="Year")
plt.tight_layout()
plt.savefig(OUTPUT_COORDINATE_MAP, dpi=180)
plt.close()

print("\\nSaved output files:")
print("1.", OUTPUT_COORDINATE_MAP)
print("2.", OUTPUT_COORDINATES)
print(
    "\\nNOTE: This is a coordinate scatter plot, not a basemap or satellite image. "
    "Use it alongside a map/satellite layer to identify the open-sea shoreline."
)
print("\\nCoordinate visualization completed successfully.")

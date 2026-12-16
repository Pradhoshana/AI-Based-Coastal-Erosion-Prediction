
import os
import pandas as pd
import matplotlib.pyplot as plt
import contextily as ctx

# ==========================================================
# CHENNAI SHORELINE CANDIDATE ANALYSIS
# 2024 vs 2025
# Coordinate + Water/Land Transition Analysis
# ==========================================================

BASE_DIR = r"C:\main27\tamilnadu-full-coastline"

INPUT_FILE = os.path.join(
    BASE_DIR,
    "Chennai_Coast_Boundary_Candidates_2024_2025_Combined.csv"
)

OUTPUT_CSV = os.path.join(
    BASE_DIR,
    "Chennai_Sea_Facing_Shoreline_Selection_Results.csv"
)

OUTPUT_MAP = os.path.join(
    BASE_DIR,
    "Chennai_Sea_Facing_Shoreline_Selection_Map.png"
)

OUTPUT_YEARWISE = os.path.join(
    BASE_DIR,
    "Chennai_Sea_Facing_Shoreline_Yearwise_Summary.csv"
)

# ==========================================================
# MANUAL COASTAL REFERENCE
# ==========================================================

# Approximate reference longitude from the previous map.
# This must be manually verified against the satellite image.

REFERENCE_LONGITUDE = 80.2800

# Select candidates within this longitude range.
# This is a search window, NOT a shoreline accuracy value.

SEARCH_RADIUS_DEGREES = 0.002

# ==========================================================
# LOAD DATA
# ==========================================================

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError(
        f"Input CSV not found:\n{INPUT_FILE}"
    )

df = pd.read_csv(INPUT_FILE)

print("Records loaded:", len(df))
print("Columns:", df.columns.tolist())

required = [
    "year",
    "longitude",
    "latitude",
    "transition_type"
]

for column in required:
    if column not in df.columns:
        raise ValueError(
            f"Missing column: {column}\n"
            f"Available columns: {df.columns.tolist()}"
        )

# ==========================================================
# CLEAN DATA
# ==========================================================

df["year"] = pd.to_numeric(
    df["year"],
    errors="coerce"
)

df["longitude"] = pd.to_numeric(
    df["longitude"],
    errors="coerce"
)

df["latitude"] = pd.to_numeric(
    df["latitude"],
    errors="coerce"
)

df = df.dropna(
    subset=[
        "year",
        "longitude",
        "latitude",
        "transition_type"
    ]
)

df["year"] = df["year"].astype(int)

df = df[df["year"].isin([2024, 2025])].copy()

if df.empty:
    raise ValueError(
        "No 2024 or 2025 records found."
    )

# ==========================================================
# NORMALIZE TRANSITION TYPES
# ==========================================================

df["transition_type"] = (
    df["transition_type"]
    .astype(str)
    .str.strip()
    .str.lower()
)

print("\nTransition types:")
print(df["transition_type"].value_counts())

# ==========================================================
# IDENTIFY CANDIDATES NEAR COASTAL REFERENCE
# ==========================================================

df["reference_longitude_difference"] = abs(
    df["longitude"] - REFERENCE_LONGITUDE
)

coastal_candidates = df[
    df["reference_longitude_difference"]
    <= SEARCH_RADIUS_DEGREES
].copy()

if coastal_candidates.empty:
    raise ValueError(
        "No candidates inside the coastal reference window. "
        "Adjust REFERENCE_LONGITUDE or SEARCH_RADIUS_DEGREES."
    )

print("\nCandidates inside reference window:")
print(
    coastal_candidates.groupby("year").size()
)

# ==========================================================
# YEAR-WISE TRANSITION ANALYSIS
# ==========================================================

summary_records = []

for year in [2024, 2025]:

    year_data = coastal_candidates[
        coastal_candidates["year"] == year
    ].copy()

    if year_data.empty:
        print(f"No candidate records found for {year}")
        continue

    # Count transition types
    transition_counts = (
        year_data["transition_type"]
        .value_counts()
        .to_dict()
    )

    # Find candidate closest to reference longitude
    selected = year_data.sort_values(
        "reference_longitude_difference"
    ).iloc[0]

    summary_records.append(
        {
            "year": year,
            "candidate_count": len(year_data),
            "transition_types": str(transition_counts),
            "nearest_candidate_longitude": selected["longitude"],
            "nearest_candidate_latitude": selected["latitude"],
            "nearest_longitude_difference_deg":
                selected["reference_longitude_difference"],
            "selection_method":
                "Nearest transition candidate to manual reference",
            "validation":
                "Preliminary candidate - actual shoreline unconfirmed"
        }
    )

summary_df = pd.DataFrame(
    summary_records
)

if len(summary_df) < 2:
    raise ValueError(
        "Both 2024 and 2025 candidate sets are required."
    )

# ==========================================================
# COMPARE SELECTED COORDINATES
# ==========================================================

record_2024 = summary_df[
    summary_df["year"] == 2024
].iloc[0]

record_2025 = summary_df[
    summary_df["year"] == 2025
].iloc[0]

longitude_difference = (
    record_2025["nearest_candidate_longitude"]
    - record_2024["nearest_candidate_longitude"]
)

latitude_difference = (
    record_2025["nearest_candidate_latitude"]
    - record_2024["nearest_candidate_latitude"]
)

# Approximate coordinate distance at Chennai latitude

east_west_difference_m = (
    longitude_difference * 108500
)

north_south_difference_m = (
    latitude_difference * 111000
)

summary_df["longitude_difference_2024_2025_deg"] = (
    longitude_difference
)

summary_df["latitude_difference_2024_2025_deg"] = (
    latitude_difference
)

summary_df["approximate_east_west_difference_m"] = (
    east_west_difference_m
)

summary_df["approximate_north_south_difference_m"] = (
    north_south_difference_m
)

summary_df["erosion_status"] = (
    "Not determined - coordinate difference is not erosion"
)

# ==========================================================
# SAVE RESULTS
# ==========================================================

coastal_candidates.to_csv(
    OUTPUT_CSV,
    index=False
)

summary_df.to_csv(
    OUTPUT_YEARWISE,
    index=False
)

# ==========================================================
# PLOT CANDIDATES
# ==========================================================

fig, ax = plt.subplots(
    figsize=(14, 12)
)

for year, color, marker in [
    (2024, "cyan", "o"),
    (2025, "red", "^")
]:

    year_data = coastal_candidates[
        coastal_candidates["year"] == year
    ]

    ax.scatter(
        year_data["longitude"],
        year_data["latitude"],
        color=color,
        marker=marker,
        s=45,
        alpha=0.7,
        label=f"{year} Transition Candidates"
    )

# Highlight nearest candidates

ax.scatter(
    record_2024["nearest_candidate_longitude"],
    record_2024["nearest_candidate_latitude"],
    color="blue",
    marker="o",
    s=250,
    edgecolors="black",
    label="2024 Selected Candidate",
    zorder=5
)

ax.scatter(
    record_2025["nearest_candidate_longitude"],
    record_2025["nearest_candidate_latitude"],
    color="yellow",
    marker="^",
    s=250,
    edgecolors="black",
    label="2025 Selected Candidate",
    zorder=6
)

ax.axvline(
    REFERENCE_LONGITUDE,
    color="white",
    linestyle="--",
    linewidth=2,
    label="Manual Reference Longitude"
)

# ==========================================================
# MAP EXTENT
# ==========================================================

lon_min = coastal_candidates["longitude"].min()
lon_max = coastal_candidates["longitude"].max()

lat_min = coastal_candidates["latitude"].min()
lat_max = coastal_candidates["latitude"].max()

lon_padding = max(
    (lon_max - lon_min) * 0.2,
    0.003
)

lat_padding = max(
    (lat_max - lat_min) * 0.2,
    0.003
)

ax.set_xlim(
    lon_min - lon_padding,
    lon_max + lon_padding
)

ax.set_ylim(
    lat_min - lat_padding,
    lat_max + lat_padding
)

# ==========================================================
# SATELLITE BASEMAP
# ==========================================================

try:

    print("\nLoading satellite basemap...")

    ctx.add_basemap(
        ax,
        source=ctx.providers.Esri.WorldImagery,
        crs="EPSG:4326",
        zoom=15
    )

    print("Satellite basemap loaded.")

except Exception as error:

    print("Satellite basemap error:", error)

    print(
        "Coordinate graph will be saved without basemap."
    )

# ==========================================================
# FINAL GRAPH
# ==========================================================

ax.set_title(
    "Chennai Coastal Transition Candidate Analysis\n"
    "2024 vs 2025 - Preliminary",
    fontsize=15,
    fontweight="bold"
)

ax.set_xlabel("Longitude")
ax.set_ylabel("Latitude")

ax.legend(
    loc="best",
    fontsize=9
)

ax.grid(
    True,
    linestyle="--",
    alpha=0.3
)

plt.tight_layout()

plt.savefig(
    OUTPUT_MAP,
    dpi=300,
    bbox_inches="tight"
)

# ==========================================================
# PRINT RESULTS
# ==========================================================

print("\n===================================")
print("2024 vs 2025 CANDIDATE COMPARISON")
print("===================================")

print(
    summary_df[
        [
            "year",
            "candidate_count",
            "nearest_candidate_longitude",
            "nearest_candidate_latitude"
        ]
    ].to_string(index=False)
)

print("\nLongitude coordinate difference:")
print(round(longitude_difference, 8), "degrees")

print("\nApproximate east-west coordinate difference:")
print(round(east_west_difference_m, 3), "metres")

print("\nApproximate north-south coordinate difference:")
print(round(north_south_difference_m, 3), "metres")

print("\nScientific interpretation:")
print(
    "This analysis identifies candidate transitions near "
    "a manually specified reference."
)

print(
    "It does not confirm actual sea-facing shoreline "
    "movement or erosion."
)

print(
    "Year-specific satellite water-land boundaries "
    "must be independently validated."
)

print("\nSaved files:")
print(OUTPUT_CSV)
print(OUTPUT_YEARWISE)
print(OUTPUT_MAP)

print("\nAnalysis completed successfully.")

plt.show()

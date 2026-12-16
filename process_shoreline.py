
import pandas as pd
import glob
import os
import numpy as np

# ============================================================
# AI-Based Coastal Erosion Prediction and Monitoring System
# Tamil Nadu Coastline - Shoreline Boundary Processing
# ============================================================

folder = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------
# SETTINGS
# ------------------------------------------------------------

# Yearly Earth Engine CSV files
file_pattern = os.path.join(folder, "Chennai_Coast_20*.csv")

# Approximate Chennai coast reference longitude.
# Used only to select the first year's candidate.
coast_reference_longitude = 80.29

# Maximum allowed shoreline movement between consecutive years.
# If movement exceeds this, selection is flagged as uncertain.
max_annual_movement_m = 100

# Output files
combined_file = os.path.join(
    folder,
    "Chennai_Coast_Combined.csv"
)

candidate_file = os.path.join(
    folder,
    "shoreline_boundary_candidates.csv"
)

trend_file = os.path.join(
    folder,
    "shoreline_yearly_trend.csv"
)


# ============================================================
# STEP 1: COMBINE YEARLY CSV FILES
# ============================================================

files = glob.glob(file_pattern)

if not files:
    raise FileNotFoundError(
        "No yearly Chennai CSV files found!\n"
        "Expected files like Chennai_Coast_2020.csv"
    )

data_list = []

for file in files:
    print("Reading:", os.path.basename(file))

    df = pd.read_csv(file)

    required_columns = [
        "MNDWI",
        "distance_m",
        "latitude",
        "longitude",
        "water",
        "year"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns in {os.path.basename(file)}: "
            f"{missing_columns}"
        )

    data_list.append(df)

data = pd.concat(data_list, ignore_index=True)

data = data.drop_duplicates()

# Convert important columns to numeric
numeric_columns = [
    "MNDWI",
    "distance_m",
    "latitude",
    "longitude",
    "water",
    "year"
]

for col in numeric_columns:
    data[col] = pd.to_numeric(
        data[col],
        errors="coerce"
    )

# Remove rows with missing core values
data = data.dropna(
    subset=[
        "distance_m",
        "latitude",
        "longitude",
        "water",
        "year"
    ]
)

# Water classification should be binary: 0 or 1
data = data[data["water"].isin([0, 1])]

# Sort data
data = data.sort_values(
    ["year", "distance_m"]
)

data.to_csv(
    combined_file,
    index=False
)

print("\nYearly CSV files combined successfully!")
print("Total valid records:", len(data))
print("Years available:", sorted(data["year"].unique()))
print("Saved:", combined_file)


# ============================================================
# STEP 2: DETECT LAND-WATER TRANSITIONS
# ============================================================

results = []

for year, group in data.groupby("year"):

    group = group.sort_values(
        "distance_m"
    ).copy()

    # If multiple rows have same distance, keep one row
    group = group.drop_duplicates(
        subset=["distance_m"],
        keep="first"
    )

    # Need at least two points to detect a transition
    if len(group) < 2:
        print(
            f"Warning: Not enough valid points for year {year}"
        )
        continue

    # Previous water class and previous distance
    group["previous_water"] = (
        group["water"].shift(1)
    )

    group["previous_distance_m"] = (
        group["distance_m"].shift(1)
    )

    group["previous_longitude"] = (
        group["longitude"].shift(1)
    )

    group["previous_latitude"] = (
        group["latitude"].shift(1)
    )

    # Ignore first row because it has no previous point
    group = group.dropna(
        subset=["previous_water"]
    )

    # Detect only adjacent land-water transitions
    boundary = group[
        group["water"] != group["previous_water"]
    ].copy()

    for _, row in boundary.iterrows():

        # Estimate boundary location between two samples
        midpoint_distance = (
            row["distance_m"]
            + row["previous_distance_m"]
        ) / 2

        midpoint_longitude = (
            row["longitude"]
            + row["previous_longitude"]
        ) / 2

        midpoint_latitude = (
            row["latitude"]
            + row["previous_latitude"]
        ) / 2

        results.append({
            "year": int(year),

            "boundary_distance_m":
                midpoint_distance,

            "longitude":
                midpoint_longitude,

            "latitude":
                midpoint_latitude,

            "previous_water":
                int(row["previous_water"]),

            "current_water":
                int(row["water"]),

            "transition_type":
                "Land to Water"
                if row["previous_water"] == 0
                and row["water"] == 1
                else "Water to Land"
        })


# ============================================================
# STEP 3: SAVE ALL BOUNDARY CANDIDATES
# ============================================================

result = pd.DataFrame(results)

if result.empty:
    raise ValueError(
        "No land-water transitions detected!\n"
        "Please check the water classification in the CSV files."
    )

result = result.sort_values(
    ["year", "boundary_distance_m"]
)

result.to_csv(
    candidate_file,
    index=False
)

print("\nBoundary candidates created!")
print("Total candidates:", len(result))
print("Saved:", candidate_file)

print("\nCandidate preview:")
print(result.head(10))


# ============================================================
# STEP 4: SELECT A CONSISTENT YEARLY SHORELINE CANDIDATE
# ============================================================

selected_rows = []

previous_selected_distance = None

years = sorted(
    result["year"].unique()
)

for year in years:

    year_candidates = result[
        result["year"] == year
    ].copy()

    if year_candidates.empty:
        continue

    if previous_selected_distance is None:

        # First year:
        # Select candidate nearest approximate coast longitude
        year_candidates["reference_difference"] = abs(
            year_candidates["longitude"]
            - coast_reference_longitude
        )

        chosen = year_candidates.sort_values(
            "reference_difference"
        ).iloc[0].copy()

        selection_status = (
            "Initial selection - reference based"
        )

    else:

        # Later years:
        # Prefer candidate closest to previous year's position
        year_candidates["movement_from_previous_m"] = abs(
            year_candidates["boundary_distance_m"]
            - previous_selected_distance
        )

        year_candidates = year_candidates.sort_values(
            "movement_from_previous_m"
        )

        chosen = year_candidates.iloc[0].copy()

        movement = abs(
            chosen["boundary_distance_m"]
            - previous_selected_distance
        )

        if movement <= max_annual_movement_m:

            selection_status = (
                "Selected - within movement threshold"
            )

        else:

            selection_status = (
                "UNCERTAIN - exceeds movement threshold"
            )

    selected_rows.append({
        "year": int(year),

        "boundary_distance_m":
            chosen["boundary_distance_m"],

        "longitude":
            chosen["longitude"],

        "latitude":
            chosen["latitude"],

        "transition_type":
            chosen["transition_type"],

        "selection_status":
            selection_status
    })

    previous_selected_distance = (
        chosen["boundary_distance_m"]
    )


# ============================================================
# STEP 5: CALCULATE YEARLY SHORELINE MOVEMENT
# ============================================================

selected = pd.DataFrame(
    selected_rows
)

selected = selected.sort_values(
    "year"
)

selected["change_m"] = (
    selected["boundary_distance_m"].diff()
)

selected["previous_year"] = (
    selected["year"].shift(1)
)

selected["movement_status"] = (
    selected["change_m"].apply(
        lambda x:
            "First year - no comparison"
            if pd.isna(x)
            else
            "Movement detected"
            if x != 0
            else
            "No measured movement"
    )
)

# This is movement along the sampled transect,
# not automatically a scientifically confirmed erosion rate.

selected["interpretation_note"] = (
    "Transect boundary movement; "
    "erosion/accretion direction requires "
    "validated transect orientation and imagery"
)


# ============================================================
# STEP 6: SAVE YEARLY TREND
# ============================================================

selected.to_csv(
    trend_file,
    index=False
)

print("\nYearly shoreline movement file created!")
print("Saved:", trend_file)

print("\nFinal yearly results:")
print(selected)

print("\nPROCESS COMPLETED SUCCESSFULLY!")

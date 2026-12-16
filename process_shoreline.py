
import pandas as pd
import glob
import os

# ============================================================
# AI-Based Coastal Erosion Prediction and Monitoring System
# Chennai - Shoreline Boundary Processing
# ============================================================

folder = os.path.dirname(os.path.abspath(__file__))

file_pattern = os.path.join(folder, "Chennai_Coast_20*.csv")

edge_check_points = 15
min_continuous_water_points = 5
max_annual_movement_m = 100

combined_file = os.path.join(
    folder, "Chennai_Coast_Combined.csv"
)

candidate_file = os.path.join(
    folder, "shoreline_boundary_candidates.csv"
)

trend_file = os.path.join(
    folder, "shoreline_yearly_trend.csv"
)

required_columns = [
    "MNDWI",
    "distance_m",
    "latitude",
    "longitude",
    "water",
    "year"
]


# ============================================================
# STEP 1: LOAD AND COMBINE DATA
# ============================================================

files = sorted(glob.glob(file_pattern))

if not files:
    raise FileNotFoundError(
        "No Chennai_Coast_20XX.csv files found."
    )

data_list = []

for file in files:

    print("Reading:", os.path.basename(file))

    df = pd.read_csv(file)

    missing = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing columns in {os.path.basename(file)}: {missing}"
        )

    for col in required_columns:
        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    data_list.append(df)

data = pd.concat(
    data_list,
    ignore_index=True
)

data = data.dropna(
    subset=[
        "distance_m",
        "latitude",
        "longitude",
        "water",
        "year"
    ]
)

data = data[
    data["water"].isin([0, 1])
].copy()

data["water"] = data["water"].astype(int)
data["year"] = data["year"].astype(int)

data = data.drop_duplicates()

data = data.sort_values(
    ["year", "distance_m"]
).reset_index(drop=True)

data.to_csv(
    combined_file,
    index=False
)

print("\nCombined data saved:", combined_file)
print("Total records:", len(data))
print("Years:", sorted(data["year"].unique()))


# ============================================================
# STEP 2: DETECT ALL TRANSITIONS
# ============================================================

results = []

for year, group in data.groupby("year"):

    group = group.sort_values(
        "distance_m"
    ).drop_duplicates(
        subset=["distance_m"],
        keep="first"
    ).reset_index(drop=True)

    if len(group) < 2:
        continue

    for i in range(1, len(group)):

        previous_row = group.iloc[i - 1]
        current_row = group.iloc[i]

        previous_water = int(previous_row["water"])
        current_water = int(current_row["water"])

        if previous_water == current_water:
            continue

        midpoint_distance = (
            previous_row["distance_m"]
            + current_row["distance_m"]
        ) / 2

        midpoint_longitude = (
            previous_row["longitude"]
            + current_row["longitude"]
        ) / 2

        midpoint_latitude = (
            previous_row["latitude"]
            + current_row["latitude"]
        ) / 2

        transition_type = (
            "Land to Water"
            if previous_water == 0 and current_water == 1
            else "Water to Land"
        )

        results.append({
            "year": int(year),
            "boundary_distance_m": midpoint_distance,
            "longitude": midpoint_longitude,
            "latitude": midpoint_latitude,
            "previous_water": previous_water,
            "current_water": current_water,
            "transition_type": transition_type,

            # Actual index of the water-side sample
            "water_point_index": i
        })


# ============================================================
# STEP 3: SAVE ALL CANDIDATES
# ============================================================

result = pd.DataFrame(results)

if result.empty:
    raise ValueError(
        "No water-land transitions detected."
    )

result = result.sort_values(
    ["year", "boundary_distance_m"]
).reset_index(drop=True)

result.to_csv(
    candidate_file,
    index=False
)

print("\nBoundary candidates saved:", candidate_file)
print("Total candidates:", len(result))


# ============================================================
# STEP 4: VERIFY EASTERN EDGE AND SELECT CANDIDATE
# ============================================================

selected_rows = []

for year in sorted(data["year"].unique()):

    year_data = data[
        data["year"] == year
    ].sort_values(
        "distance_m"
    ).reset_index(drop=True)

    edge = year_data.tail(
        edge_check_points
    )

    edge_water_count = int(
        edge["water"].sum()
    )

    if edge["MNDWI"].notna().any():
        edge_mndwi_median = edge["MNDWI"].median()
    else:
        edge_mndwi_median = float("nan")

    edge_passed = (
        len(edge) == edge_check_points
        and edge_water_count == edge_check_points
        and pd.notna(edge_mndwi_median)
        and edge_mndwi_median > 0
    )

    print(f"\nYEAR: {year}")
    print(
        f"Eastern edge water: "
        f"{edge_water_count}/{len(edge)}"
    )

    if not edge_passed:
        print("Eastern edge verification FAILED.")
        continue

    print("Eastern edge verification PASSED.")

    year_candidates = result[
        (result["year"] == year)
        & (result["transition_type"] == "Land to Water")
    ].copy()

    valid_candidates = []

    for _, candidate in year_candidates.iterrows():

        water_index = int(
            candidate["water_point_index"]
        )

        # Start at the actual water-side sample,
        # not the midpoint's nearest sample.
        eastern_section = year_data.iloc[
            water_index:
        ]

        continuous_water_count = int(
            (eastern_section["water"] == 1).sum()
        )

        continuous_to_edge = (
            len(eastern_section) >= min_continuous_water_points
            and (eastern_section["water"] == 1).all()
        )

        if continuous_to_edge:

            valid_candidates.append({
                "candidate": candidate,
                "continuous_water_points": continuous_water_count
            })

    if not valid_candidates:
        print(
            "No valid continuous eastern water boundary found."
        )
        continue

    # Select the easternmost valid Land-to-Water transition.
    chosen_entry = max(
        valid_candidates,
        key=lambda item: item["candidate"]["boundary_distance_m"]
    )

    chosen = chosen_entry["candidate"]

    continuous_count = chosen_entry[
        "continuous_water_points"
    ]

    print("Selected boundary:")
    print(
        f"Distance: {chosen['boundary_distance_m']:.2f} m"
    )
    print(
        f"Longitude: {chosen['longitude']:.6f}"
    )
    print(
        f"Continuous water points: {continuous_count}"
    )

    selected_rows.append({
        "year": int(year),
        "boundary_distance_m": chosen["boundary_distance_m"],
        "longitude": chosen["longitude"],
        "latitude": chosen["latitude"],
        "transition_type": chosen["transition_type"],
        "edge_water_points": edge_water_count,
        "edge_check_points": len(edge),
        "edge_mndwi_median": edge_mndwi_median,
        "continuous_water_points_to_east": continuous_count,
        "selection_status": (
            "Selected - continuous eastern water verified"
        )
    })


# ============================================================
# STEP 5: CALCULATE YEARLY MOVEMENT
# ============================================================

selected = pd.DataFrame(selected_rows)

if selected.empty:
    raise ValueError(
        "No valid shoreline candidates selected."
    )

selected = selected.sort_values(
    "year"
).reset_index(drop=True)

selected["previous_year"] = selected["year"].shift(1)

selected["change_m"] = (
    selected["boundary_distance_m"].diff()
)

selected["movement_status"] = selected.apply(
    lambda row:
        "First year - no comparison"
        if pd.isna(row["change_m"])
        else
        "Within movement threshold"
        if abs(row["change_m"]) <= max_annual_movement_m
        else
        "UNCERTAIN - exceeds movement threshold",
    axis=1
)

selected["interpretation_note"] = (
    "Candidate boundary movement along one sampled transect. "
    "Not a confirmed coastline-wide erosion or accretion rate. "
    "Requires satellite imagery and tidal validation."
)


# ============================================================
# STEP 6: SAVE FINAL TREND
# ============================================================

selected.to_csv(
    trend_file,
    index=False
)

print("\n========== FINAL YEARLY RESULTS ==========")

print(
    selected[
        [
            "year",
            "boundary_distance_m",
            "longitude",
            "edge_water_points",
            "continuous_water_points_to_east",
            "change_m",
            "movement_status"
        ]
    ].to_string(index=False)
)

print("\nSaved:", trend_file)
print("All candidates:", candidate_file)
print("\nPROCESS COMPLETED SUCCESSFULLY!")

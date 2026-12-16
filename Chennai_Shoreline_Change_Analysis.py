# ============================================================
# AI-BASED COASTAL EROSION PREDICTION AND MONITORING SYSTEM
# CHENNAI COAST - INITIAL SHORELINE CHANGE ANALYSIS
# Uses currently available GEE boundary CSV exports (2024-2025)
# IMPORTANT: Transition candidates may include inland water/river edges.
# This script reports candidates; it does NOT claim all are sea shoreline.
# Observation analysis will run only when its combined CSV is available.
# ============================================================

import os
import pandas as pd
import matplotlib.pyplot as plt

# ------------------------------------------------------------
# STEP 1: FILE PATHS
# ------------------------------------------------------------
# Keep CSV files in the same folder as this Python script.
OBSERVATIONS_FILE = "Chennai_Coast_Observations_2020_2025_Combined.csv"

# Current file created from the 2024 and 2025 boundary exports:
BOUNDARIES_FILE = "Chennai_Coast_Boundary_Candidates_2024_2025_Combined.csv"

OUTPUT_SUMMARY = "Chennai_Shoreline_Change_Initial_Summary.csv"
OUTPUT_CANDIDATES = "Chennai_Boundary_Candidates_Yearwise.csv"
OUTPUT_GRAPH = "Chennai_Boundary_Candidates_Yearwise.png"
OUTPUT_WATER_COUNTS = "Chennai_Water_Sample_Counts_2020_2025.csv"

# ------------------------------------------------------------
# STEP 2: LOAD AVAILABLE CSV FILES
# ------------------------------------------------------------
if not os.path.exists(BOUNDARIES_FILE):
    raise FileNotFoundError(
        f"Missing boundary file: {BOUNDARIES_FILE}. "
        "Download the combined 2024-2025 boundary CSV and place it "
        "beside this Python script."
    )

boundaries = pd.read_csv(BOUNDARIES_FILE)

required_bound = {"year", "boundary_distance_m", "transition_type"}
if not required_bound.issubset(boundaries.columns):
    raise ValueError(
        "Boundary CSV is missing columns: "
        + str(required_bound - set(boundaries.columns))
    )

boundaries["year"] = pd.to_numeric(boundaries["year"], errors="coerce")
boundaries["boundary_distance_m"] = pd.to_numeric(
    boundaries["boundary_distance_m"], errors="coerce"
)
boundaries = boundaries.dropna(
    subset=["year", "boundary_distance_m", "transition_type"]
)

# ------------------------------------------------------------
# STEP 3: OBSERVATION COUNTS (OPTIONAL UNTIL DATA IS AVAILABLE)
# ------------------------------------------------------------
observations_available = os.path.exists(OBSERVATIONS_FILE)

if observations_available:
    observations = pd.read_csv(OBSERVATIONS_FILE)

    required_obs = {"year", "distance_m", "water", "MNDWI"}
    if not required_obs.issubset(observations.columns):
        raise ValueError(
            "Observation CSV is missing columns: "
            + str(required_obs - set(observations.columns))
        )

    observations["year"] = pd.to_numeric(
        observations["year"], errors="coerce"
    )
    observations["water"] = pd.to_numeric(
        observations["water"], errors="coerce"
    )
    observations["distance_m"] = pd.to_numeric(
        observations["distance_m"], errors="coerce"
    )
    observations["MNDWI"] = pd.to_numeric(
        observations["MNDWI"], errors="coerce"
    )

    observations = observations.dropna(
        subset=["year", "distance_m", "water", "MNDWI"]
    )

    water_summary = observations.groupby("year").agg(
        total_samples=("distance_m", "count"),
        water_samples=("water", "sum"),
        mean_MNDWI=("MNDWI", "mean")
    ).reset_index()

    water_summary["non_water_samples"] = (
        water_summary["total_samples"] - water_summary["water_samples"]
    )

    water_summary.to_csv(OUTPUT_WATER_COUNTS, index=False)
else:
    water_summary = None
    print(
        "\\nWARNING: Observation CSV not found: "
        + OBSERVATIONS_FILE
    )
    print(
        "Observation counts and water-sample analysis are skipped for now. "
        "Boundary analysis will continue using the available 2024-2025 data."
    )

# ------------------------------------------------------------
# STEP 4: BOUNDARY CANDIDATE SUMMARY BY YEAR
# ------------------------------------------------------------
summary = boundaries.groupby("year").agg(
    total_boundary_candidates=("boundary_distance_m", "count"),
    land_to_water=("transition_type", lambda s: (s == "Land to Water").sum()),
    water_to_land=("transition_type", lambda s: (s == "Water to Land").sum()),
    min_candidate_distance_m=("boundary_distance_m", "min"),
    max_candidate_distance_m=("boundary_distance_m", "max")
).reset_index()

summary.to_csv(OUTPUT_SUMMARY, index=False)

boundaries.sort_values(
    ["year", "boundary_distance_m"]
).to_csv(OUTPUT_CANDIDATES, index=False)

# ------------------------------------------------------------
# STEP 5: GRAPH CANDIDATE DISTANCES BY YEAR
# ------------------------------------------------------------
plt.figure(figsize=(12, 6))

for year, group in boundaries.groupby("year"):
    plt.scatter(
        group["boundary_distance_m"],
        [int(year)] * len(group),
        label=str(int(year)),
        alpha=0.8
    )

plt.xlabel("Transect distance from starting point (metres)")
plt.ylabel("Year")
plt.title(
    "Chennai Transect: Water/Land Boundary Candidates (Available Years)"
)
plt.grid(True, alpha=0.3)
plt.legend(title="Year")
plt.tight_layout()
plt.savefig(OUTPUT_GRAPH, dpi=160)
plt.close()

# ------------------------------------------------------------
# STEP 6: PRINT RESULTS
# ------------------------------------------------------------
if water_summary is not None:
    print("\\n========== OBSERVATION SUMMARY ==========")
    print(water_summary.to_string(index=False))
else:
    print("\\n========== OBSERVATION SUMMARY ==========")
    print("Skipped: combined observation CSV is not available yet.")

print("\\n========== BOUNDARY CANDIDATE SUMMARY ==========")
print(summary.to_string(index=False))

print("\\nBoundary data years available:")
print(sorted(boundaries["year"].dropna().astype(int).unique().tolist()))

print("\\nSaved output files:")
print("1.", OUTPUT_SUMMARY)
print("2.", OUTPUT_CANDIDATES)
print("3.", OUTPUT_GRAPH)
if water_summary is not None:
    print("4.", OUTPUT_WATER_COUNTS)

print(
    "\\nCAUTION: These are MNDWI water/land transition candidates along "
    "the transect. Some may be river, lake, pond, or other inland water "
    "edges rather than the open-sea shoreline. Validate the sea-facing "
    "shoreline candidate before calculating erosion/accretion rates."
)

if observations_available:
    print("\\nInitial analysis completed successfully.")
else:
    print(
        "\\nBoundary-only initial analysis completed successfully. "
        "Full observation analysis requires the combined observation CSV."
    )

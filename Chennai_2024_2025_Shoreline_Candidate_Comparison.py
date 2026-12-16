# ============================================================
# AI-BASED COASTAL EROSION PREDICTION AND MONITORING SYSTEM
# CHENNAI COAST - 2024-2025 SHORELINE CANDIDATE COMPARISON
#
# IMPORTANT:
# This script compares candidate boundary positions from 2024 and 2025.
# It does NOT automatically identify the open-sea shoreline.
# A transect can cross river/pond/inland-water edges too.
# Validate the selected sea-facing candidate using a map/satellite image
# before reporting erosion or accretion as a real coastal result.
# ============================================================

import os
import pandas as pd
import matplotlib.pyplot as plt

# ------------------------------------------------------------
# STEP 1: FILE PATH
# ------------------------------------------------------------
BOUNDARIES_FILE = "Chennai_Coast_Boundary_Candidates_2024_2025_Combined.csv"

OUTPUT_YEAR_COUNTS = "Chennai_Boundary_Candidate_Counts_2024_2025.csv"
OUTPUT_COMPARISON = "Chennai_Boundary_Candidate_Distance_Comparison.csv"
OUTPUT_GRAPH = "Chennai_Boundary_Candidate_Distance_Comparison.png"

# ------------------------------------------------------------
# STEP 2: LOAD DATA
# ------------------------------------------------------------
if not os.path.exists(BOUNDARIES_FILE):
    raise FileNotFoundError(
        f"Missing file: {BOUNDARIES_FILE}. Place it beside this script."
    )

df = pd.read_csv(BOUNDARIES_FILE)

required_columns = {"year", "boundary_distance_m", "transition_type"}
missing_columns = required_columns - set(df.columns)
if missing_columns:
    raise ValueError(f"CSV missing required columns: {missing_columns}")

df["year"] = pd.to_numeric(df["year"], errors="coerce")
df["boundary_distance_m"] = pd.to_numeric(
    df["boundary_distance_m"], errors="coerce"
)
df["transition_type"] = df["transition_type"].astype(str).str.strip()

df = df.dropna(subset=["year", "boundary_distance_m", "transition_type"])
df["year"] = df["year"].astype(int)

available_years = sorted(df["year"].unique())
print("Available years:", available_years)

if 2024 not in available_years or 2025 not in available_years:
    raise ValueError(
        "This analysis requires boundary candidate records for both 2024 and 2025."
    )

# ------------------------------------------------------------
# STEP 3: SUMMARY COUNTS
# ------------------------------------------------------------
counts = df.groupby(["year", "transition_type"]).size().unstack(fill_value=0)
counts["total_candidates"] = df.groupby("year").size()
counts.reset_index().to_csv(OUTPUT_YEAR_COUNTS, index=False)

print("\\n========== CANDIDATE COUNTS ==========")
print(counts.to_string())

# ------------------------------------------------------------
# STEP 4: COMPARE DISTANCES BY TRANSITION TYPE
# ------------------------------------------------------------
comparison = df.groupby(["year", "transition_type"]).agg(
    candidate_count=("boundary_distance_m", "count"),
    min_distance_m=("boundary_distance_m", "min"),
    mean_distance_m=("boundary_distance_m", "mean"),
    median_distance_m=("boundary_distance_m", "median"),
    max_distance_m=("boundary_distance_m", "max")
).reset_index()

comparison.to_csv(OUTPUT_COMPARISON, index=False)

print("\\n========== DISTANCE COMPARISON ==========")
print(comparison.to_string(index=False))

# ------------------------------------------------------------
# STEP 5: PLOT ALL CANDIDATE DISTANCES BY YEAR
# ------------------------------------------------------------
plt.figure(figsize=(12, 6))

for year in [2024, 2025]:
    year_df = df[df["year"] == year]
    plt.scatter(
        year_df["boundary_distance_m"],
        [year] * len(year_df),
        label=str(year),
        alpha=0.65
    )

plt.xlabel("Boundary candidate distance along transect (m)")
plt.ylabel("Year")
plt.title("Chennai Transect: Boundary Candidate Distance Comparison (2024-2025)")
plt.yticks([2024, 2025])
plt.grid(True, alpha=0.3)
plt.legend(title="Year")
plt.tight_layout()
plt.savefig(OUTPUT_GRAPH, dpi=160)
plt.close()

# ------------------------------------------------------------
# STEP 6: MATCH NEAREST DISTANCES (EXPLORATORY ONLY)
# ------------------------------------------------------------
# This simple matching only pairs each 2024 candidate with the closest
# 2025 candidate in distance. It is NOT a geospatial shoreline match and
# may pair unrelated river/pond/sea edges. Treat as exploratory only.
d24 = df.loc[df["year"] == 2024, "boundary_distance_m"].sort_values().reset_index(drop=True)
d25 = df.loc[df["year"] == 2025, "boundary_distance_m"].sort_values().reset_index(drop=True)

if len(d24) and len(d25):
    n = min(len(d24), len(d25))
    exploratory = pd.DataFrame({
        "2024_candidate_distance_m": d24.iloc[:n],
        "2025_candidate_distance_m": d25.iloc[:n]
    })
    exploratory["distance_difference_2025_minus_2024_m"] = (
        exploratory["2025_candidate_distance_m"]
        - exploratory["2024_candidate_distance_m"]
    )
    exploratory.to_csv(
        "Chennai_Exploratory_Nearest_Distance_Pairs.csv", index=False
    )
    print(
        "\\nSaved exploratory nearest-distance pairs. "
        "These are NOT validated shoreline movement measurements."
    )

# ------------------------------------------------------------
# STEP 7: FINAL STATUS
# ------------------------------------------------------------
print("\\nSaved output files:")
print("1.", OUTPUT_YEAR_COUNTS)
print("2.", OUTPUT_COMPARISON)
print("3.", OUTPUT_GRAPH)
print("4. Chennai_Exploratory_Nearest_Distance_Pairs.csv")

print(
    "\\nCAUTION: The CSV contains boundary transition candidates. "
    "Do not report their differences as confirmed erosion/accretion until "
    "the open-sea shoreline is identified and the candidates are validated "
    "against satellite imagery or a coastline reference."
)
print("\\n2024-2025 exploratory boundary comparison completed.")

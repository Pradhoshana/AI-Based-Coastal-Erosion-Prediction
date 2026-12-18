import pandas as pd
from pathlib import Path

folder = Path("Tide_Data")
file = folder / "Chennai_Tide_Master_2024_Jan_Mar.csv"

df = pd.read_csv(file)
df["Parsed_Time"] = pd.to_datetime(df["Parsed_Time"])
df = df.sort_values("Parsed_Time").reset_index(drop=True)

indices = df.index[df["Level (m)"] == 20.0].tolist()
results = []

for i in indices:
    current = df.loc[i]

    for offset, label in [(-1, "Previous"), (0, "Level_20"), (1, "Next")]:
        j = i + offset

        if 0 <= j < len(df):
            row = df.loc[j]
            results.append({
                "Level20_Time": current["Parsed_Time"],
                "Position": label,
                "Record_Time": row["Parsed_Time"],
                "Minutes_From_Level20": (
                    row["Parsed_Time"] - current["Parsed_Time"]
                ).total_seconds() / 60,
                "Level_m": row["Level (m)"],
                "RMS_m": row["RMS (m)"],
                "Forecast30_m": row["Forecast30 (m)"],
                "Forecast300_m": row["Forecast300 (m)"],
                "Source_File": row["Source_File"]
            })

result = pd.DataFrame(results)
output = folder / "Tide_Level_20_Neighbour_Review.csv"
result.to_csv(output, index=False)

print("\nLEVEL 20 NEIGHBOUR REVIEW")
print("=" * 55)
print("Level 20 records:", len(indices))
print("Context records:", len(result))

print("\nPREVIOUS RECORD SUMMARY:")
print(
    result[result["Position"] == "Previous"]["Level_m"]
    .describe().to_string()
)

print("\nNEXT RECORD SUMMARY:")
print(
    result[result["Position"] == "Next"]["Level_m"]
    .describe().to_string()
)

print("\nFIRST 15 LEVEL 20 CONTEXT GROUPS:")
print(result.head(45).to_string(index=False))

print("\nSaved:", output)

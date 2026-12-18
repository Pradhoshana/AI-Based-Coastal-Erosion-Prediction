import pandas as pd
from pathlib import Path

folder = Path("Tide_Data")
source = folder / "Chennai_Tide_Master_2024_Jan_Mar.csv"

df = pd.read_csv(source)

df["Parsed_Time"] = pd.to_datetime(df["Parsed_Time"])
df = df.sort_values("Parsed_Time").reset_index(drop=True)

# Preserve every original observation.
df["Level_20_Flag"] = df["Level (m)"].eq(20.0)

df["Data_Quality_Note"] = "Not flagged"

df.loc[
    df["Level_20_Flag"],
    "Data_Quality_Note"
] = "Suspicious_Level_Sentinel_Candidate"

# Inspect records where either neighbour is not below 2m.
level20_indices = df.index[df["Level_20_Flag"]]

exceptions = []

for i in level20_indices:
    previous_level = df.loc[i - 1, "Level (m)"] if i > 0 else None
    next_level = df.loc[i + 1, "Level (m)"] if i < len(df) - 1 else None

    if (
        previous_level is None
        or next_level is None
        or previous_level >= 2
        or next_level >= 2
    ):
        exceptions.append({
            "Timestamp": df.loc[i, "Parsed_Time"],
            "Previous_Level": previous_level,
            "Level_20": df.loc[i, "Level (m)"],
            "Next_Level": next_level
        })

output = folder / "Chennai_Tide_Master_2024_Jan_Mar_Flagged.csv"
df.to_csv(output, index=False)

print("\nMASTER DATASET FLAGGING COMPLETED")
print("=" * 55)
print("Total records:", len(df))
print("Level 20 flagged:", int(df["Level_20_Flag"].sum()))
print("Remaining records:", int((~df["Level_20_Flag"]).sum()))
print("Original source file preserved:", source.exists())

print("\nEXCEPTION RECORDS:")
if exceptions:
    print(pd.DataFrame(exceptions).to_string(index=False))
else:
    print("No exceptions found.")

print("\nSaved:", output)

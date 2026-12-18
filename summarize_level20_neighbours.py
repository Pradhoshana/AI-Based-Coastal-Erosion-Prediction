import pandas as pd
from pathlib import Path

folder = Path("Tide_Data")
file = folder / "Chennai_Tide_Master_2024_Jan_Mar.csv"

df = pd.read_csv(file)
df["Parsed_Time"] = pd.to_datetime(df["Parsed_Time"])
df = df.sort_values("Parsed_Time").reset_index(drop=True)

results = []

for i in df.index[df["Level (m)"] == 20.0]:
    current = df.loc[i]

    prev = df.loc[i - 1] if i > 0 else None
    nxt = df.loc[i + 1] if i < len(df) - 1 else None

    prev_gap = (
        (current["Parsed_Time"] - prev["Parsed_Time"]).total_seconds() / 60
        if prev is not None else None
    )

    next_gap = (
        (nxt["Parsed_Time"] - current["Parsed_Time"]).total_seconds() / 60
        if nxt is not None else None
    )

    results.append({
        "Timestamp": current["Parsed_Time"],
        "Previous_Level": prev["Level (m)"] if prev is not None else None,
        "Previous_Gap_Min": prev_gap,
        "Level_20": current["Level (m)"],
        "Next_Level": nxt["Level (m)"] if nxt is not None else None,
        "Next_Gap_Min": next_gap,
        "RMS": current["RMS (m)"],
        "Source_File": current["Source_File"]
    })

result = pd.DataFrame(results)

result.to_csv(
    folder / "Tide_Level_20_Full_Neighbour_Audit.csv",
    index=False
)

print("\nLEVEL 20 NEIGHBOUR AUDIT")
print("=" * 60)
print("Total Level 20 records:", len(result))

print("\nNEIGHBOUR GAP SUMMARY:")
print(result[["Previous_Gap_Min", "Next_Gap_Min"]].describe())

print("\nLEVEL COMPARISON:")
print("Previous level below 2m:",
      (result["Previous_Level"] < 2).sum())
print("Next level below 2m:",
      (result["Next_Level"] < 2).sum())

print("\nFIRST 20 RECORDS:")
print(result.head(20).to_string(index=False))

print("\nSaved: Tide_Data/Tide_Level_20_Full_Neighbour_Audit.csv")

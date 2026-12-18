import pandas as pd
from pathlib import Path

folder = Path("Tide_Data")
source = folder / "Chennai_Tide_Master_2024_Jan_Mar_Flagged.csv"

df = pd.read_csv(source)
df["Parsed_Time"] = pd.to_datetime(df["Parsed_Time"])
df = df.sort_values("Parsed_Time").reset_index(drop=True)

print("\nRMS ANOMALY AUDIT")
print("=" * 60)

print("\nRMS THRESHOLD COUNTS:")
for threshold in [0.5, 1, 2, 5, 8]:
    print(f"RMS >= {threshold}: {(df['RMS (m)'] >= threshold).sum()}")

high = df[df["RMS (m)"] >= 1].copy()

print("\nTOTAL HIGH RMS RECORDS:", len(high))

print("\nDATE-WISE COUNT:")
print(
    high.groupby(high["Parsed_Time"].dt.date).size()
    .to_string()
)

print("\nSOURCE FILE COUNT:")
print(high["Source_File"].value_counts().to_string())

results = []

for i in high.index:
    current = df.loc[i]
    prev = df.loc[i - 1] if i > 0 else None
    nxt = df.loc[i + 1] if i < len(df) - 1 else None

    results.append({
        "Timestamp": current["Parsed_Time"],
        "Level": current["Level (m)"],
        "RMS": current["RMS (m)"],
        "Previous_RMS": prev["RMS (m)"] if prev is not None else None,
        "Next_RMS": nxt["RMS (m)"] if nxt is not None else None,
        "Previous_Level": prev["Level (m)"] if prev is not None else None,
        "Next_Level": nxt["Level (m)"] if nxt is not None else None,
        "Level_20_Flag": current["Level_20_Flag"],
        "Source_File": current["Source_File"]
    })

audit = pd.DataFrame(results)

output = folder / "Tide_High_RMS_Neighbour_Audit.csv"
audit.to_csv(output, index=False)

print("\nRMS SUMMARY:")
print(high["RMS (m)"].describe())

print("\nFIRST 25 HIGH RMS RECORDS:")
print(audit.head(25).to_string(index=False))

print("\nSaved:", output)

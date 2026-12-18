import pandas as pd
from pathlib import Path

folder = Path("Tide_Data")
file = folder / "Chennai_Tide_Master_2024_Jan_Mar.csv"

df = pd.read_csv(file)
df["Parsed_Time"] = pd.to_datetime(df["Parsed_Time"])
df = df.sort_values("Parsed_Time").reset_index(drop=True)

# Time gap report
df["Next_Time"] = df["Parsed_Time"].shift(-1)
df["Gap_Minutes"] = (
    df["Next_Time"] - df["Parsed_Time"]
).dt.total_seconds() / 60

gaps = df[df["Gap_Minutes"] > 5][
    ["Parsed_Time", "Next_Time", "Gap_Minutes"]
].copy()

gaps = gaps.sort_values("Gap_Minutes", ascending=False)

gaps.to_csv(folder / "Tide_Time_Gap_Report.csv", index=False)

# Unusual values: screening only, not automatic errors
high_level = df[df["Level (m)"] >= 5].copy()
high_rms = df[df["RMS (m)"] >= 1].copy()

high_level.to_csv(folder / "Tide_High_Level_Review.csv", index=False)
high_rms.to_csv(folder / "Tide_High_RMS_Review.csv", index=False)

print("\nTIME GAP DETAILS")
print("=" * 60)
print("Total gaps above 5 minutes:", len(gaps))
print("\nLargest 20 gaps:")
print(gaps.head(20).to_string(index=False))

print("\nUNUSUAL MEASUREMENT REVIEW")
print("=" * 60)
print("Records with Level >= 5 m:", len(high_level))
print("Records with RMS >= 1 m:", len(high_rms))

print("\nHighest Level records:")
print(
    df.nlargest(10, "Level (m)")[
        ["Parsed_Time", "Level (m)", "RMS (m)", "Source_File"]
    ].to_string(index=False)
)

print("\nHighest RMS records:")
print(
    df.nlargest(10, "RMS (m)")[
        ["Parsed_Time", "Level (m)", "RMS (m)", "Source_File"]
    ].to_string(index=False)
)

print("\nREPORTS SAVED IN Tide_Data")
print("1. Tide_Time_Gap_Report.csv")
print("2. Tide_High_Level_Review.csv")
print("3. Tide_High_RMS_Review.csv")

import pandas as pd
from pathlib import Path

file = Path("Tide_Data/Chennai_Tide_Master_2024_Jan_Mar_Flagged.csv")
df = pd.read_csv(file)
df["Parsed_Time"] = pd.to_datetime(df["Parsed_Time"])

start = pd.Timestamp("2024-02-12 21:45:00")
end = pd.Timestamp("2024-02-13 00:30:00")

period = df[
    (df["Parsed_Time"] >= start) &
    (df["Parsed_Time"] <= end)
].copy()

cols = [
    "Parsed_Time",
    "Level (m)",
    "RMS (m)",
    "Alert Level (m)",
    "Alert Value",
    "Forecast30 (m)",
    "Forecast300 (m)",
    "Level_20_Flag",
    "Source_File"
]

print("\nFEB 12-13 DETAILED RMS REVIEW")
print("=" * 100)
print("Records:", len(period))
print(period[cols].to_string(index=False))

output = Path("Tide_Data/Tide_Feb12_13_Detailed_Review.csv")
period[cols].to_csv(output, index=False)

print("\nSaved:", output)

import pandas as pd
from pathlib import Path

folder = Path("Tide_Data")
file = folder / "Chennai_Tide_Master_2024_Jan_Mar.csv"

df = pd.read_csv(file)
df["Parsed_Time"] = pd.to_datetime(df["Parsed_Time"])

# Extract records with Level = 20
level20 = df[df["Level (m)"] == 20.0].copy()

print("\nLEVEL 20 RECORD AUDIT")
print("=" * 65)
print("Total records:", len(level20))

print("\nDATE-WISE COUNT:")
print(level20.groupby(level20["Parsed_Time"].dt.date).size().to_string())

print("\nSOURCE FILE COUNT:")
print(level20["Source_File"].value_counts().to_string())

print("\nALL LEVEL 20 RECORDS:")
print(
    level20[
        ["Parsed_Time", "Level (m)", "RMS (m)",
         "Alert Level (m)", "Alert Value",
         "Forecast30 (m)", "Forecast300 (m)", "Source_File"]
    ].to_string(index=False)
)

level20.to_csv(
    folder / "Tide_Level_20_Investigation.csv",
    index=False
)

print("\nSaved: Tide_Data/Tide_Level_20_Investigation.csv")

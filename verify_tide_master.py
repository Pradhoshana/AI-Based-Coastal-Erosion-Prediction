import pandas as pd
from pathlib import Path

file = Path("Tide_Data/Chennai_Tide_Master_2024_Jan_Mar.csv")
df = pd.read_csv(file)

df["Parsed_Time"] = pd.to_datetime(df["Parsed_Time"])

columns = [
    "Level (m)",
    "RMS (m)",
    "Alert Level (m)",
    "Alert Value",
    "Forecast30 (m)",
    "Forecast300 (m)"
]

print("\nMASTER DATA QUALITY REPORT")
print("=" * 60)

print("Total records:", len(df))
print("Duplicate timestamps:", df["Parsed_Time"].duplicated().sum())

print("\nMISSING VALUES:")
print(df[columns].isna().sum())

print("\nMEASUREMENT SUMMARY:")
print(df[columns].describe().round(4).to_string())

print("\nTIME GAP ANALYSIS:")
gaps = df["Parsed_Time"].sort_values().diff().dropna()

print("Median interval:", gaps.median())
print("Maximum interval:", gaps.max())
print("Intervals above 5 minutes:", (gaps > pd.Timedelta(minutes=5)).sum())
print("Intervals above 15 minutes:", (gaps > pd.Timedelta(minutes=15)).sum())

print("\nMASTER DATA QUALITY CHECK COMPLETED")

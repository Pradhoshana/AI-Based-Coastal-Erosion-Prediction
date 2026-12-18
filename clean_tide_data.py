
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "Tide_Data"

INPUT_FILE = DATA_DIR / "March30_Full_Analysis.csv"

# Output files
CLEAN_FILE = DATA_DIR / "March30_Clean_Tide_Data.csv"
SUSPICIOUS_FILE = DATA_DIR / "March30_Suspicious_Tide_Data.csv"
SUMMARY_FILE = DATA_DIR / "March30_Cleaning_Summary.txt"

# Read dataset
df = pd.read_csv(INPUT_FILE)

# Required columns
required = [
    "Time(UTC)", "Level (m)", "RMS (m)",
    "Alert Level (m)", "Alert Value",
    "Forecast30 (m)", "Forecast300 (m)"
]

missing_columns = [col for col in required if col not in df.columns]

if missing_columns:
    raise ValueError(f"Missing columns: {missing_columns}")

# Convert numeric columns
numeric_cols = [
    "Level (m)", "RMS (m)", "Alert Level (m)",
    "Alert Value", "Forecast30 (m)", "Forecast300 (m)"
]

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Parse timestamps
df["Parsed_Time"] = pd.to_datetime(
    df["Time(UTC)"],
    format="mixed",
    dayfirst=True,
    errors="coerce"
)

# Calculate forecast differences
df["Forecast30_Difference"] = (
    df["Forecast30 (m)"] - df["Level (m)"]
).abs()

df["Forecast300_Difference"] = (
    df["Forecast300 (m)"] - df["Level (m)"]
).abs()

# Quality checks
df["Missing_Data_Flag"] = df[required].isna().any(axis=1)

df["Invalid_Timestamp_Flag"] = df["Parsed_Time"].isna()

df["High_RMS_Flag"] = df["RMS (m)"] > 0.1

df["Unusual_Forecast_Flag"] = (
    (df["Forecast30_Difference"] > 2) |
    (df["Forecast300_Difference"] > 2)
)

df["Level_Review_Flag"] = df["Level (m)"].abs() > 2

# Detect timestamp gaps
df = df.sort_values("Parsed_Time").reset_index(drop=True)

df["Time_Gap_Minutes"] = (
    df["Parsed_Time"].diff().dt.total_seconds() / 60
)

df["Timestamp_Gap_Flag"] = df["Time_Gap_Minutes"] > 1.5

# Combine all quality flags
flag_columns = [
    "Missing_Data_Flag",
    "Invalid_Timestamp_Flag",
    "High_RMS_Flag",
    "Unusual_Forecast_Flag",
    "Level_Review_Flag",
    "Timestamp_Gap_Flag"
]

df["Quality_Issue_Flag"] = df[flag_columns].any(axis=1)

# Separate records
clean_data = df[~df["Quality_Issue_Flag"]].copy()
suspicious_data = df[df["Quality_Issue_Flag"]].copy()

# Save results
clean_data.to_csv(CLEAN_FILE, index=False)
suspicious_data.to_csv(SUSPICIOUS_FILE, index=False)

# Summary
summary = f"""
MARCH 30 TIDE DATA - QUALITY FILTERING SUMMARY

Total Records: {len(df)}
Clean Records: {len(clean_data)}
Suspicious Records: {len(suspicious_data)}

Missing Data Records: {df['Missing_Data_Flag'].sum()}
Invalid Timestamps: {df['Invalid_Timestamp_Flag'].sum()}
High RMS Records: {df['High_RMS_Flag'].sum()}
Unusual Forecast Records: {df['Unusual_Forecast_Flag'].sum()}
Level Review Records: {df['Level_Review_Flag'].sum()}
Timestamp Gaps: {df['Timestamp_Gap_Flag'].sum()}

Note:
These are screening results, not confirmed sensor failures.
Thresholds require verification against reliable reference data.
"""

SUMMARY_FILE.write_text(summary, encoding="utf-8")

print(summary)
print("ALL FILES CREATED SUCCESSFULLY!")

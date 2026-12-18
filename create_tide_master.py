import pandas as pd
from pathlib import Path

folder = Path("Tide_Data")
files = sorted(folder.glob("Chennai_Tide_Data_*.csv"))

frames = []

measurement_columns = [
    "Level (m)",
    "RMS (m)",
    "Alert Level (m)",
    "Alert Value",
    "Forecast30 (m)",
    "Forecast300 (m)"
]

for file in files:
    df = pd.read_csv(file)

    if "Time(UTC)" not in df.columns or df.empty:
        continue

    df["Source_File"] = file.name

    df["Parsed_Time"] = pd.to_datetime(
        df["Time(UTC)"],
        dayfirst=True,
        errors="coerce"
    )

    df = df.dropna(subset=["Parsed_Time"])

    frames.append(df)

data = pd.concat(frames, ignore_index=True)

# Sort by timestamp and source filename
data = data.sort_values(
    ["Parsed_Time", "Source_File"]
)

# Keep one record per timestamp
master = data.drop_duplicates(
    subset=["Parsed_Time"],
    keep="first"
).copy()

# Preserve original timestamp and measurements
master = master[
    ["Time(UTC)", "Parsed_Time"] +
    measurement_columns +
    ["Source_File"]
]

master = master.sort_values("Parsed_Time")

output = folder / "Chennai_Tide_Master_2024_Jan_Mar.csv"

master.to_csv(output, index=False)

print("\nMASTER TIDE DATASET CREATED")
print("=" * 55)
print("Original source rows:", len(data))
print("Master unique records:", len(master))
print("Removed duplicate rows:", len(data) - len(master))
print("Missing timestamps:", master["Parsed_Time"].isna().sum())
print("First timestamp:", master["Parsed_Time"].min())
print("Last timestamp:", master["Parsed_Time"].max())
print("Output:", output)
print("\nMASTER DATASET CREATION COMPLETED")

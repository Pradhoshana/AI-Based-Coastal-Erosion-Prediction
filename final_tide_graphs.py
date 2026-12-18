from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "Tide_Data"

INPUT_FILE = DATA_DIR / "Chennai_Tide_Master_2024_Jan_Mar.csv"
OUTPUT_DIR = DATA_DIR / "Final_Tide_Graphs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load master dataset
df = pd.read_csv(INPUT_FILE)

required = [
    "Parsed_Time", "Level (m)", "RMS (m)",
    "Forecast30 (m)", "Forecast300 (m)"
]

missing = [c for c in required if c not in df.columns]
if missing:
    raise ValueError(f"Missing required columns: {missing}")

df["Parsed_Time"] = pd.to_datetime(df["Parsed_Time"], errors="coerce")

numeric_cols = [
    "Level (m)", "RMS (m)",
    "Forecast30 (m)", "Forecast300 (m)"
]

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(subset=["Parsed_Time"]).sort_values("Parsed_Time").reset_index(drop=True)

# Quality screening flags
df["Level20_Flag"] = df["Level (m)"].eq(20.0)
df["High_RMS_Flag"] = df["RMS (m)"].ge(1.0)

# Time gaps
time_gaps = df["Parsed_Time"].diff()
gap_mask = time_gaps > pd.Timedelta(minutes=5)

# Break lines across gaps > 5 minutes
level_line = df["Level (m)"].copy()
rms_line = df["RMS (m)"].copy()

level_line.loc[gap_mask] = np.nan
rms_line.loc[gap_mask] = np.nan

plt.rcParams.update({
    "figure.figsize": (15, 6),
    "axes.grid": True,
    "grid.alpha": 0.3,
    "font.size": 10
})

def save_plot(filename):
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / filename, dpi=300, bbox_inches="tight")
    plt.close()
    print("Saved:", filename)


# --------------------------------------------------
# GRAPH 1: FULL TIDE LEVEL
# --------------------------------------------------

plt.figure()

normal = ~df["Level20_Flag"]

plt.plot(
    df["Parsed_Time"],
    level_line.where(normal),
    linewidth=0.8,
    label="Tide Level (excluding Level 20 candidates)"
)

plt.scatter(
    df.loc[df["Level20_Flag"], "Parsed_Time"],
    df.loc[df["Level20_Flag"], "Level (m)"],
    color="red",
    s=24,
    label="Level = 20 suspicious candidates",
    zorder=3
)

plt.title("Chennai Tide Level Variation - January to March 2024")
plt.xlabel("Date")
plt.ylabel("Tide Level (m)")
plt.legend()
plt.gca().xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter("%d-%b"))
plt.xticks(rotation=45)

save_plot("01_Full_Tide_Level.png")


# --------------------------------------------------
# GRAPH 2: RMS VARIATION
# --------------------------------------------------

plt.figure()

plt.plot(
    df["Parsed_Time"],
    rms_line,
    linewidth=0.7,
    label="RMS"
)

high = df["High_RMS_Flag"]

plt.scatter(
    df.loc[high, "Parsed_Time"],
    df.loc[high, "RMS (m)"],
    color="red",
    s=12,
    label="High RMS candidates (>= 1)"
)

plt.axhline(
    1,
    linestyle="--",
    label="High RMS screening threshold"
)

plt.title("RMS Variation and High-RMS Screening - January to March 2024")
plt.xlabel("Date")
plt.ylabel("RMS (m)")
plt.legend()
plt.gca().xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter("%d-%b"))
plt.xticks(rotation=45)

save_plot("02_RMS_Variation.png")


# --------------------------------------------------
# GRAPH 3: ACTUAL VS FORECAST
# --------------------------------------------------

plt.figure()

plt.plot(
    df["Parsed_Time"],
    df["Level (m)"].where(normal),
    label="Actual Tide Level",
    linewidth=0.9
)

plt.plot(
    df["Parsed_Time"],
    df["Forecast30 (m)"],
    label="Forecast30",
    linewidth=0.8
)

plt.plot(
    df["Parsed_Time"],
    df["Forecast300 (m)"],
    label="Forecast300",
    linewidth=0.8
)

plt.title("Actual Tide Level vs Forecast - January to March 2024")
plt.xlabel("Date")
plt.ylabel("Tide Level (m)")
plt.legend()
plt.gca().xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter("%d-%b"))
plt.xticks(rotation=45)

save_plot("03_Actual_vs_Forecast.png")


# --------------------------------------------------
# GRAPH 4: LEVEL 20 RECORDS
# --------------------------------------------------

level20 = df[df["Level20_Flag"]].copy()

monthly_level20 = (
    level20.groupby(level20["Parsed_Time"].dt.to_period("M"))
    .size()
)

plt.figure(figsize=(10, 5))

if len(monthly_level20):
    monthly_level20.index = monthly_level20.index.astype(str)
    plt.bar(monthly_level20.index, monthly_level20.values)
else:
    plt.text(0.5, 0.5, "No Level 20 records found",
             ha="center", va="center")

plt.title("Suspicious Level = 20 Records by Month")
plt.xlabel("Month")
plt.ylabel("Number of Records")

save_plot("04_Level20_Records.png")


# --------------------------------------------------
# GRAPH 5: DAILY OBSERVATION COVERAGE
# --------------------------------------------------

daily = (
    df.set_index("Parsed_Time")
    .resample("D")
    .size()
)

plt.figure(figsize=(15, 5))

plt.bar(
    daily.index,
    daily.values,
    width=0.8
)

plt.title("Daily Tide Observation Coverage - January to March 2024")
plt.xlabel("Date")
plt.ylabel("Number of Observations per Day")
plt.gca().xaxis.set_major_locator(mdates.WeekdayLocator(interval=1))
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter("%d-%b"))
plt.xticks(rotation=45)

save_plot("05_Daily_Observation_Coverage.png")


# --------------------------------------------------
# GRAPH 6: DATA QUALITY SUMMARY
# --------------------------------------------------

total = len(df)
level20_count = int(df["Level20_Flag"].sum())
high_rms_count = int(df["High_RMS_Flag"].sum())
gaps_over_5 = int(gap_mask.sum())
gaps_over_15 = int((time_gaps > pd.Timedelta(minutes=15)).sum())

labels = [
    "Total records",
    "Level = 20",
    "RMS >= 1",
    "Gaps > 5 min",
    "Gaps > 15 min"
]

values = [
    total,
    level20_count,
    high_rms_count,
    gaps_over_5,
    gaps_over_15
]

plt.figure(figsize=(11, 6))

bars = plt.bar(labels, values)

plt.bar_label(bars, padding=3, fmt="%d")
plt.title("Chennai Tide Dataset - Data Quality Summary")
plt.ylabel("Count")
plt.xticks(rotation=15)

save_plot("06_Data_Quality_Summary.png")


# --------------------------------------------------
# FINAL SUMMARY
# --------------------------------------------------

print("\n" + "=" * 55)
print("FINAL TIDE GRAPH GENERATION COMPLETED")
print("=" * 55)

print("Total records:", total)
print("Level 20 candidates:", level20_count)
print("High RMS records (>=1):", high_rms_count)
print("Time gaps > 5 minutes:", gaps_over_5)
print("Time gaps > 15 minutes:", gaps_over_15)
print("Date range:", df["Parsed_Time"].min(), "to", df["Parsed_Time"].max())

print("\nOutput folder:", OUTPUT_DIR.resolve())
print("\nGenerated graph files:")

for file in sorted(OUTPUT_DIR.glob("*.png")):
    print(file.name, "-", file.stat().st_size, "bytes")

print("\nOriginal master dataset was not modified.")

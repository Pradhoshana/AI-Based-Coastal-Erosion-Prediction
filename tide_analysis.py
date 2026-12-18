
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "Tide_Data"

CLEAN_FILE = DATA_DIR / "March30_Clean_Tide_Data.csv"
SUSPICIOUS_FILE = DATA_DIR / "March30_Suspicious_Tide_Data.csv"

OUTPUT_DIR = DATA_DIR / "Tide_Graphs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# 2. CHECK INPUT FILES
# ==========================================

if not CLEAN_FILE.exists():
    raise FileNotFoundError(f"Clean dataset not found: {CLEAN_FILE}")

if not SUSPICIOUS_FILE.exists():
    raise FileNotFoundError(f"Suspicious dataset not found: {SUSPICIOUS_FILE}")

# ==========================================
# 3. LOAD DATA
# ==========================================

clean = pd.read_csv(CLEAN_FILE)
suspicious = pd.read_csv(SUSPICIOUS_FILE)

# ==========================================
# 4. DATE CONVERSION
# ==========================================

clean["Parsed_Time"] = pd.to_datetime(
    clean["Parsed_Time"],
    format="mixed",
    dayfirst=True,
    errors="coerce"
)

suspicious["Parsed_Time"] = pd.to_datetime(
    suspicious["Parsed_Time"],
    format="mixed",
    dayfirst=True,
    errors="coerce"
)

# Remove invalid timestamps from plotting
clean = clean.dropna(subset=["Parsed_Time"]).copy()
suspicious = suspicious.dropna(subset=["Parsed_Time"]).copy()

# Sort by time
clean = clean.sort_values("Parsed_Time").reset_index(drop=True)
suspicious = suspicious.sort_values("Parsed_Time").reset_index(drop=True)

# ==========================================
# 5. CHECK REQUIRED COLUMNS
# ==========================================

required_columns = [
    "Level (m)",
    "RMS (m)",
    "Forecast30 (m)",
    "Forecast300 (m)"
]

for column in required_columns:
    if column not in clean.columns:
        raise ValueError(f"Missing column in clean dataset: {column}")

# Convert numeric values
for column in required_columns:
    clean[column] = pd.to_numeric(
        clean[column], errors="coerce"
    )

# ==========================================
# 6. INSERT BREAKS AT TIMESTAMP GAPS
# ==========================================

def add_time_gap_breaks(data, columns, gap_minutes=1.5):

    data = data.copy()
    data = data.sort_values("Parsed_Time").reset_index(drop=True)

    time_difference = (
        data["Parsed_Time"].diff().dt.total_seconds() / 60
    )

    gap_positions = time_difference[
        time_difference > gap_minutes
    ].index.tolist()

    for position in reversed(gap_positions):
        blank_row = {column: float("nan") for column in columns}
        blank_row["Parsed_Time"] = (
            data.loc[position, "Parsed_Time"]
        )
        data = pd.concat(
            [
                data.iloc[:position],
                pd.DataFrame([blank_row]),
                data.iloc[position:]
            ],
            ignore_index=True
        )

    return data


# ==========================================
# 7. GRAPH 1 - DATA QUALITY
# ==========================================

plt.figure(figsize=(9, 6))

labels = ["Clean Records", "Suspicious Records"]
values = [len(clean), len(suspicious)]

bars = plt.bar(labels, values)

plt.title("Tide Data Quality Analysis - March 30, 2024")
plt.ylabel("Number of Records")
plt.grid(axis="y", alpha=0.3)

for bar, value in zip(bars, values):
    plt.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height(),
        str(value),
        ha="center",
        va="bottom"
    )

plt.tight_layout()
plt.savefig(OUTPUT_DIR / "01_Data_Quality.png", dpi=300)
plt.close()


# ==========================================
# 8. GRAPH 2 - CLEAN TIDE LEVEL
# ==========================================

plot_data = add_time_gap_breaks(
    clean,
    ["Level (m)"]
)

plt.figure(figsize=(14, 6))

plt.plot(
    plot_data["Parsed_Time"],
    plot_data["Level (m)"],
    label="Clean Tide Level",
    linewidth=1
)

plt.title("Clean Tide Level Variation - March 30, 2024")
plt.xlabel("Time")
plt.ylabel("Tide Level (m)")
plt.legend()
plt.grid(True, alpha=0.3)
plt.xticks(rotation=45)

plt.tight_layout()
plt.savefig(OUTPUT_DIR / "02_Clean_Tide_Level.png", dpi=300)
plt.close()


# ==========================================
# 9. GRAPH 3 - RMS VARIATION
# ==========================================

plot_data = add_time_gap_breaks(
    clean,
    ["RMS (m)"]
)

plt.figure(figsize=(14, 6))

plt.plot(
    plot_data["Parsed_Time"],
    plot_data["RMS (m)"],
    label="RMS",
    linewidth=1
)

plt.axhline(
    y=0.1,
    linestyle="--",
    label="High RMS Screening Threshold"
)

plt.title("RMS Variation - Clean Tide Data")
plt.xlabel("Time")
plt.ylabel("RMS (m)")
plt.legend()
plt.grid(True, alpha=0.3)
plt.xticks(rotation=45)

plt.tight_layout()
plt.savefig(OUTPUT_DIR / "03_Clean_RMS.png", dpi=300)
plt.close()


# ==========================================
# 10. GRAPH 4 - ACTUAL VS FORECAST
# ==========================================

plot_data = add_time_gap_breaks(
    clean,
    ["Level (m)", "Forecast30 (m)", "Forecast300 (m)"]
)

plt.figure(figsize=(14, 6))

plt.plot(
    plot_data["Parsed_Time"],
    plot_data["Level (m)"],
    label="Actual Level",
    linewidth=1.5
)

plt.plot(
    plot_data["Parsed_Time"],
    plot_data["Forecast30 (m)"],
    label="Forecast30",
    linewidth=1
)

plt.plot(
    plot_data["Parsed_Time"],
    plot_data["Forecast300 (m)"],
    label="Forecast300",
    linewidth=1
)

plt.title("Actual Tide Level vs Forecast")
plt.xlabel("Time")
plt.ylabel("Tide Level (m)")
plt.legend()
plt.grid(True, alpha=0.3)
plt.xticks(rotation=45)

plt.tight_layout()
plt.savefig(OUTPUT_DIR / "04_Actual_vs_Forecast.png", dpi=300)
plt.close()


# ==========================================
# 11. GRAPH 5 - SUSPICIOUS RMS
# ==========================================

plt.figure(figsize=(14, 6))

plt.plot(
    suspicious["Parsed_Time"],
    suspicious["RMS (m)"],
    color="red",
    marker=".",
    linestyle="none",
    label="Suspicious RMS Records"
)

plt.axhline(
    y=0.1,
    color="black",
    linestyle="--",
    label="High RMS Screening Threshold"
)

plt.title("Suspicious RMS Records")
plt.xlabel("Time")
plt.ylabel("RMS (m)")
plt.legend()
plt.grid(True, alpha=0.3)
plt.xticks(rotation=45)

plt.tight_layout()
plt.savefig(OUTPUT_DIR / "05_Suspicious_RMS.png", dpi=300)
plt.close()
# ==========================================
# 12. GRAPH 6 - SUSPICIOUS FORECAST DIFFERENCE
# ==========================================

plt.figure(figsize=(14, 6))

if "Forecast30_Difference" in suspicious.columns:
    plt.scatter(
        suspicious["Parsed_Time"],
        suspicious["Forecast30_Difference"],
        label="Forecast30 Difference",
        s=15
    )

if "Forecast300_Difference" in suspicious.columns:
    plt.scatter(
        suspicious["Parsed_Time"],
        suspicious["Forecast300_Difference"],
        label="Forecast300 Difference",
        s=15
    )

plt.axhline(
    y=2,
    linestyle="--",
    label="Forecast Difference Threshold"
)

plt.title("Suspicious Forecast Differences")
plt.xlabel("Time")
plt.ylabel("Absolute Difference (m)")
plt.legend()
plt.grid(True, alpha=0.3)
plt.xticks(rotation=45)

plt.tight_layout()
plt.savefig(OUTPUT_DIR / "06_Suspicious_Forecast.png", dpi=300)
plt.close()


# ==========================================
# 13. FINAL SUMMARY
# ==========================================

print("\n" + "=" * 50)
print("TIDE DATA VISUALIZATION COMPLETED")
print("=" * 50)

print("Total Clean Records:", len(clean))
print("Total Suspicious Records:", len(suspicious))

print("\nGenerated Graphs:")

for file in sorted(OUTPUT_DIR.glob("*.png")):
    print("-", file.name)

print("\nOutput Folder:")
print(OUTPUT_DIR)

print("\nALL GRAPHS GENERATED SUCCESSFULLY!")

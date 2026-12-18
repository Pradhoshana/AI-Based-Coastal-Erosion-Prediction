
import pandas as pd
import matplotlib.pyplot as plt
import os

# ==========================================
# 1. CSV FILE PATH
# ==========================================

file_path = r"C:\main27\tamilnadu-full-coastline\Tide_Data\Chennai_Tide_Data_2024-03-30.csv"

output_folder = os.path.dirname(file_path)

if not os.path.exists(file_path):
    print("ERROR: CSV file not found!")
    raise SystemExit

# ==========================================
# 2. READ CSV
# ==========================================

df = pd.read_csv(file_path)

print("\n========== TIDE DATA ANALYSIS ==========")
print("Total Records:", len(df))
print("Columns:", df.columns.tolist())

# Convert numeric columns safely
numeric_columns = [
    "Level (m)",
    "RMS (m)",
    "Alert Level (m)",
    "Alert Value",
    "Forecast30 (m)",
    "Forecast300 (m)"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Convert date and time
df["Parsed_Time"] = pd.to_datetime(
    df["Time(UTC)"],
    dayfirst=True,
    errors="coerce"
)

df = df.sort_values("Parsed_Time").reset_index(drop=True)

# ==========================================
# 3. BASIC DATA CHECK
# ==========================================

print("\n========== DATA QUALITY ==========")

print("\nMissing Values:")
print(df.isnull().sum())

print("\nData Summary:")
print(df[numeric_columns].describe())

invalid_dates = df[df["Parsed_Time"].isna()]

# ==========================================
# 4. RMS ANOMALY CHECK
# ==========================================

high_rms = df[df["RMS (m)"] > 0.1].copy()

print("\n========== RMS ANOMALY ==========")
print("High RMS Records:", len(high_rms))

# ==========================================
# 5. FORECAST ANOMALY CHECK
# ==========================================

high_forecast = df[
    (df["Forecast30 (m)"] > 2) |
    (df["Forecast300 (m)"] > 2) |
    (df["Forecast30 (m)"] < -2) |
    (df["Forecast300 (m)"] < -2)
].copy()

print("\n========== FORECAST ANOMALY ==========")
print("Unusual Forecast Records:", len(high_forecast))

# ==========================================
# 6. LEVEL SCREENING
# ==========================================

# Values outside this range are flagged for review,
# not automatically confirmed as errors.

level_review = df[
    (df["Level (m)"] > 2) |
    (df["Level (m)"] < -2)
].copy()

print("\n========== LEVEL REVIEW ==========")
print("Level Records Outside +/-2m:", len(level_review))

# ==========================================
# 7. COMBINED ANOMALY REPORT
# ==========================================

df["High_RMS"] = df["RMS (m)"] > 0.1

df["Unusual_Forecast"] = (
    (df["Forecast30 (m)"] > 2) |
    (df["Forecast300 (m)"] > 2) |
    (df["Forecast30 (m)"] < -2) |
    (df["Forecast300 (m)"] < -2)
)

df["Level_Review"] = (
    (df["Level (m)"] > 2) |
    (df["Level (m)"] < -2)
)

combined = df[
    df["High_RMS"] |
    df["Unusual_Forecast"] |
    df["Level_Review"]
].copy()

# ==========================================
# 8. TIMESTAMP GAP CHECK
# ==========================================

df["Time_Gap_Minutes"] = (
    df["Parsed_Time"].diff().dt.total_seconds() / 60
)

# Expected interval is approximately 1 minute.
timestamp_gaps = df[
    df["Time_Gap_Minutes"] > 1.5
].copy()

print("\n========== TIMESTAMP GAPS ==========")
print("Number of Gaps:", len(timestamp_gaps))

# ==========================================
# 9. ANOMALY PERIOD IDENTIFICATION
# ==========================================

def get_periods(data, condition, label):

    selected = data[condition].copy()

    if selected.empty:
        return pd.DataFrame(
            columns=["Anomaly_Type", "Start_Time",
                     "End_Time", "Records"]
        )

    selected["_group"] = (
        selected.index.to_series().diff().ne(1).cumsum()
    )

    periods = []

    for _, group in selected.groupby("_group"):

        periods.append({
            "Anomaly_Type": label,
            "Start_Time": group["Time(UTC)"].iloc[0],
            "End_Time": group["Time(UTC)"].iloc[-1],
            "Records": len(group)
        })

    return pd.DataFrame(periods)


rms_periods = get_periods(
    df, df["High_RMS"], "High RMS"
)

forecast_periods = get_periods(
    df, df["Unusual_Forecast"], "Unusual Forecast"
)

level_periods = get_periods(
    df, df["Level_Review"], "Level Review"
)

period_report = pd.concat(
    [rms_periods, forecast_periods, level_periods],
    ignore_index=True
)

# ==========================================
# 10. FORECAST DIFFERENCE
# ==========================================

df["Forecast30_Difference"] = (
    df["Forecast30 (m)"] - df["Level (m)"]
)

df["Forecast300_Difference"] = (
    df["Forecast300 (m)"] - df["Level (m)"]
)

# ==========================================
# 11. SAVE ALL REPORTS
# ==========================================

high_rms.to_csv(
    os.path.join(output_folder, "March30_High_RMS.csv"),
    index=False
)

high_forecast.to_csv(
    os.path.join(output_folder, "March30_Unusual_Forecast.csv"),
    index=False
)

combined.to_csv(
    os.path.join(output_folder, "March30_Combined_Anomalies.csv"),
    index=False
)

timestamp_gaps.to_csv(
    os.path.join(output_folder, "March30_Timestamp_Gaps.csv"),
    index=False
)

period_report.to_csv(
    os.path.join(output_folder, "March30_Anomaly_Periods.csv"),
    index=False
)

df.to_csv(
    os.path.join(output_folder, "March30_Full_Analysis.csv"),
    index=False
)

# ==========================================
# 12. SUMMARY REPORT
# ==========================================

summary = f"""
CHENNAI TIDE DATA - MARCH 30, 2024
=================================

Total Records: {len(df)}

Missing Values: {df.isnull().sum().sum()}

Invalid Timestamps: {len(invalid_dates)}

High RMS Records (>0.1 m): {len(high_rms)}

Unusual Forecast Records (+/-2 m): {len(high_forecast)}

Level Review Records (+/-2 m): {len(level_review)}

Combined Anomaly Records: {len(combined)}

Timestamp Gaps (>1.5 minutes): {len(timestamp_gaps)}

Maximum RMS: {df['RMS (m)'].max()}

Maximum Level: {df['Level (m)'].max()}

Minimum Level: {df['Level (m)'].min()}

Maximum Forecast30: {df['Forecast30 (m)'].max()}

Minimum Forecast30: {df['Forecast30 (m)'].min()}

Maximum Forecast300: {df['Forecast300 (m)'].max()}

Minimum Forecast300: {df['Forecast300 (m)'].min()}
"""

summary_path = os.path.join(
    output_folder, "March30_Analysis_Summary.txt"
)

with open(summary_path, "w", encoding="utf-8") as file:
    file.write(summary)

print(summary)

# ==========================================
# 13. GRAPH 1 - LEVEL VS FORECAST
# ==========================================

plt.figure(figsize=(15, 6))

plt.plot(
    df["Parsed_Time"],
    df["Level (m)"],
    label="Actual Level",
    linewidth=1.5
)

plt.plot(
    df["Parsed_Time"],
    df["Forecast30 (m)"],
    label="Forecast30",
    linestyle="--"
)

plt.plot(
    df["Parsed_Time"],
    df["Forecast300 (m)"],
    label="Forecast300",
    linestyle=":"
)

plt.xlabel("Time (UTC)")
plt.ylabel("Water Level (m)")
plt.title("Chennai Tide Level vs Forecast - March 30, 2024")
plt.legend()
plt.grid(True)
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(
    os.path.join(output_folder, "March30_Level_Forecast.png")
)

plt.show()

# ==========================================
# 14. GRAPH 2 - RMS
# ==========================================

plt.figure(figsize=(15, 5))

plt.plot(
    df["Parsed_Time"],
    df["RMS (m)"],
    label="RMS",
    linewidth=1
)

plt.axhline(
    y=0.1,
    linestyle="--",
    label="RMS Review Threshold"
)

plt.xlabel("Time (UTC)")
plt.ylabel("RMS (m)")
plt.title("Chennai Tide RMS Analysis - March 30, 2024")
plt.legend()
plt.grid(True)
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(
    os.path.join(output_folder, "March30_RMS_Analysis.png")
)

plt.show()

# ==========================================
# 15. FINAL RESULT
# ==========================================

print("\n========== OUTPUT FILES SAVED ==========")

print("March30_High_RMS.csv")
print("March30_Unusual_Forecast.csv")
print("March30_Combined_Anomalies.csv")
print("March30_Timestamp_Gaps.csv")
print("March30_Anomaly_Periods.csv")
print("March30_Full_Analysis.csv")
print("March30_Analysis_Summary.txt")
print("March30_Level_Forecast.png")
print("March30_RMS_Analysis.png")

print("\nANALYSIS COMPLETED SUCCESSFULLY!")

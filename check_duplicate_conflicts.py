import pandas as pd
from pathlib import Path

folder = Path("Tide_Data")
files = sorted(folder.glob("Chennai_Tide_Data_*.csv"))

columns = [
    "Level (m)", "RMS (m)", "Alert Level (m)",
    "Alert Value", "Forecast30 (m)", "Forecast300 (m)"
]

all_data = []

for file in files:
    df = pd.read_csv(file)

    if "Time(UTC)" not in df.columns or df.empty:
        continue

    df["Source_File"] = file.name
    df["Parsed_Time"] = pd.to_datetime(
        df["Time(UTC)"], dayfirst=True, errors="coerce"
    )
    df = df.dropna(subset=["Parsed_Time"])

    if not df.empty:
        all_data.append(df)

if not all_data:
    print("No tide records found.")
    raise SystemExit

data = pd.concat(all_data, ignore_index=True)
duplicates = data[data.duplicated("Parsed_Time", keep=False)]

conflicts = []

for timestamp, group in duplicates.groupby("Parsed_Time"):
    different = [
        col for col in columns
        if col in group.columns and group[col].nunique(dropna=False) > 1
    ]

    if different:
        conflicts.append((timestamp, different, group))

print("\nDUPLICATE TIMESTAMP AUDIT")
print("=" * 60)
print("Duplicate timestamp groups:", duplicates["Parsed_Time"].nunique())
print("Conflicting timestamp groups:", len(conflicts))

for timestamp, different, group in conflicts:
    print("\nTimestamp:", timestamp)
    print("Different columns:", ", ".join(different))
    print(group[["Source_File", "Time(UTC)"] + different].to_string(index=False))

if not conflicts:
    print("\nNo conflicting tide values found.")

print("\nDUPLICATE AUDIT COMPLETED")

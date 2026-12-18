
import pandas as pd
from pathlib import Path

folder = Path("Tide_Data")

# Original source files only; exclude March30 processed outputs.
files = sorted(folder.glob("Chennai_Tide_Data_*.csv"))

all_data = []

for file in files:
    df = pd.read_csv(file)

    if "Time(UTC)" not in df.columns or df.empty:
        continue

    df["Parsed_Time"] = pd.to_datetime(
        df["Time(UTC)"],
        dayfirst=True,
        errors="coerce"
    )

    df = df.dropna(subset=["Parsed_Time"])

    if df.empty:
        continue

    df["Source_File"] = file.name
    all_data.append(df)

if not all_data:
    print("No original tide records found.")
else:
    combined = pd.concat(all_data, ignore_index=True)

    print("\nORIGINAL SOURCE DATA SUMMARY")
    print("=" * 60)
    print("Source files with data:", combined["Source_File"].nunique())
    print("Total source rows:", len(combined))
    print("Invalid timestamps:", combined["Parsed_Time"].isna().sum())

    duplicate_count = combined.duplicated(
        subset=["Parsed_Time"],
        keep="first"
    ).sum()

    unique_data = combined.drop_duplicates(
        subset=["Parsed_Time"],
        keep="first"
    ).sort_values("Parsed_Time")

    print("Duplicate timestamps:", duplicate_count)
    print("Unique timestamps:", len(unique_data))

    print("\nDATE COVERAGE:")
    print("First:", unique_data["Parsed_Time"].min())
    print("Last:", unique_data["Parsed_Time"].max())

    print("\nRECORDS PER YEAR-MONTH:")
    print(
        unique_data.groupby(
            unique_data["Parsed_Time"].dt.to_period("M")
        ).size().to_string()
    )

print("\nUNIQUE RECORD CHECK COMPLETED")

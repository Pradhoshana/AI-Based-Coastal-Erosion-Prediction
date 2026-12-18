import pandas as pd
from pathlib import Path

folder = Path("Tide_Data")

master = pd.read_csv(
    folder / "Chennai_Tide_Master_2024_Jan_Mar_Flagged.csv"
)

master["Parsed_Time"] = pd.to_datetime(master["Parsed_Time"])
master = master[master["Parsed_Time"].dt.month == 1].copy()

columns = [
    "Level (m)",
    "RMS (m)",
    "Alert Level (m)",
    "Alert Value",
    "Forecast30 (m)",
    "Forecast300 (m)"
]

source_files = [
    f for f in folder.glob("Chennai_Tide_Data_*.csv")
    if "Master" not in f.name and "Flagged" not in f.name
]

all_source = []

for file in source_files:
    try:
        df = pd.read_csv(file)

        if "Time(UTC)" not in df.columns:
            continue

        df["Parsed_Time"] = pd.to_datetime(
            df["Time(UTC)"],
            dayfirst=True,
            errors="coerce"
        )

        df = df[
            df["Parsed_Time"].notna()
            & (df["Parsed_Time"].dt.month == 1)
        ]

        if len(df):
            all_source.append(df[["Parsed_Time"] + columns])

    except Exception as e:
        print("Skipped:", file.name, "|", e)

source = pd.concat(all_source, ignore_index=True)
source = source.drop_duplicates("Parsed_Time")

comparison = source.merge(
    master[["Parsed_Time"] + columns],
    on="Parsed_Time",
    how="outer",
    suffixes=("_Source", "_Master"),
    indicator=True
)

mismatch = pd.Series(False, index=comparison.index)

for col in columns:
    a = comparison[f"{col}_Source"]
    b = comparison[f"{col}_Master"]

    mismatch |= (
        a.notna() & b.notna()
        & ((a - b).abs() > 0.000001)
    )

print("\nJANUARY SOURCE-MASTER AUDIT")
print("=" * 60)
print("Unique source timestamps:", len(source))
print("Master timestamps:", len(master))
print("\nMATCH STATUS:")
print(comparison["_merge"].value_counts().to_string())
print("\nMeasurement mismatch rows:", int(mismatch.sum()))

output = folder / "January_Source_Master_Verification.csv"
comparison.to_csv(output, index=False)

print("\nSaved:", output)

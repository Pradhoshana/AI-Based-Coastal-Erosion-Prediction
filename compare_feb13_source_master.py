import pandas as pd
from pathlib import Path

folder = Path("Tide_Data")

source_file = folder / "Chennai_Tide_Data_February_01_15_2024.csv"
master_file = folder / "Chennai_Tide_Master_2024_Jan_Mar_Flagged.csv"

source = pd.read_csv(source_file)
master = pd.read_csv(master_file)

source["Parsed_Time"] = pd.to_datetime(
    source["Time(UTC)"],
    dayfirst=True,
    errors="coerce"
)

master["Parsed_Time"] = pd.to_datetime(master["Parsed_Time"])

start = pd.Timestamp("2024-02-13 00:00:00")
end = pd.Timestamp("2024-02-14 00:00:00")

source_day = source[
    (source["Parsed_Time"] >= start) &
    (source["Parsed_Time"] < end)
].copy()

master_day = master[
    (master["Parsed_Time"] >= start) &
    (master["Parsed_Time"] < end)
].copy()

columns = [
    "Level (m)",
    "RMS (m)",
    "Alert Level (m)",
    "Alert Value",
    "Forecast30 (m)",
    "Forecast300 (m)"
]

comparison = source_day[
    ["Parsed_Time"] + columns
].merge(
    master_day[["Parsed_Time"] + columns],
    on="Parsed_Time",
    how="outer",
    suffixes=("_Source", "_Master"),
    indicator=True
)

print("\nFEBRUARY 13 SOURCE VS MASTER")
print("=" * 60)

print("Original source records:", len(source_day))
print("Master records:", len(master_day))

print("\nMATCH STATUS:")
print(comparison["_merge"].value_counts().to_string())

mismatch = pd.Series(False, index=comparison.index)

for col in columns:
    a = comparison[f"{col}_Source"]
    b = comparison[f"{col}_Master"]

    mismatch |= (
        a.notna() & b.notna() &
        ((a - b).abs() > 0.000001)
    )

print("\nVALUE MISMATCHES:", int(mismatch.sum()))

print("\nMISMATCH DETAILS:")
print(comparison[mismatch].to_string(index=False))

output = folder / "Feb13_Source_Master_Comparison.csv"
comparison.to_csv(output, index=False)

print("\nSaved:", output)

import pandas as pd
from pathlib import Path

folder = Path("Tide_Data")
files = sorted(folder.glob("Chennai_Tide_Data_*.csv"))

frames = []

for file in files:
    df = pd.read_csv(file)

    if "Time(UTC)" not in df.columns or df.empty:
        continue

    df["Source_File"] = file.name
    df["Parsed_Time"] = pd.to_datetime(
        df["Time(UTC)"], dayfirst=True, errors="coerce"
    )

    df = df.dropna(subset=["Parsed_Time"])
    frames.append(df[["Parsed_Time", "Source_File"]])

data = pd.concat(frames, ignore_index=True)

overlap = (
    data.groupby("Parsed_Time")
    .agg(
        File_Count=("Source_File", "nunique"),
        Source_Files=("Source_File", lambda x: " | ".join(sorted(set(x))))
    )
    .reset_index()
)

overlap = overlap[overlap["File_Count"] > 1]

print("\nSOURCE FILE OVERLAP AUDIT")
print("=" * 65)
print("Overlapping timestamps:", len(overlap))
print("\nOVERLAP BY NUMBER OF FILES:")
print(overlap["File_Count"].value_counts().sort_index())
print("\nSAMPLE OVERLAPPING RECORDS:")
print(overlap.head(30).to_string(index=False))

overlap.to_csv(
    folder / "Source_File_Overlap_Audit.csv",
    index=False
)

print("\nReport saved: Tide_Data/Source_File_Overlap_Audit.csv")
